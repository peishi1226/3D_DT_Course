import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import requests, pandas as pd, geopandas as gpd, rasterio, shapely, osmnx as ox
from rasterio.merge import merge
from sqlalchemy import create_engine
from config import AOI, AOI_BUF, BBOX, CRS, DB, RAW, RES

engine = create_engine(DB)

# ---------- 1. AOI ----------
AOI[['geometry']].to_postgis('aoi', engine, if_exists='replace')
print('AOI loaded')

# ---------- 2. BGT via OGC API – Features ----------
BASE = 'https://api.pdok.nl/lv/bgt/ogc/v1'
RD = 'http://www.opengis.net/def/crs/EPSG/0/28992'

def get_collection(name, bbox):
    url = f'{BASE}/collections/{name}/items'
    params = {'bbox': ','.join(map(str, bbox)), 'bbox-crs': RD, 'crs': RD,
              'limit': 1000, 'f': 'json'}
    feats = []
    while url:
        r = requests.get(url, params=params, timeout=120)
        r.raise_for_status()
        js = r.json()
        feats += js['features']
        url = next((l['href'] for l in js.get('links', []) if l['rel'] == 'next'), None)
        params = None                     # the 'next' link already carries the query
    return gpd.GeoDataFrame.from_features(feats, crs=CRS)

for name in ['wegdeel', 'begroeidterreindeel']:
    gdf = get_collection(name, BBOX)
    gdf.to_postgis(f'bgt_{name}', engine, if_exists='replace')
    print(f'BGT {name}: {len(gdf)} features')
    if name == 'wegdeel' and 'functie' in gdf.columns:
        print(gdf['functie'].value_counts())

# ---------- 3. OpenStreetMap: pedestrian streets, stops, station ----------
aoi_wgs = gpd.GeoSeries([AOI_BUF], crs=CRS).to_crs(4326).iloc[0]
tags = {'highway': ['pedestrian', 'bus_stop'], 'railway': 'station', 'public_transport': 'platform'}
osm = ox.features_from_polygon(aoi_wgs, tags).to_crs(CRS).reset_index()

def has(col, val):
    return osm[col].eq(val) if col in osm.columns else pd.Series(False, index=osm.index)

osm[has('highway', 'pedestrian')][['geometry']].to_postgis('osm_pedestrian', engine, if_exists='replace')
stops = osm[has('highway', 'bus_stop') | has('railway', 'station') | has('public_transport', 'platform')]
stops[['geometry']].to_postgis('osm_stops', engine, if_exists='replace')
print(f"OSM: {has('highway', 'pedestrian').sum()} pedestrian features, {len(stops)} stops/stations")

# ---------- 4. 3DBAG LoD1.3 footprints (one polygon per building part) ----------
files = sorted((RAW / '3dbag').glob('*.gpkg'))
if not files:
    sys.exit('No 3DBAG GeoPackages in data/raw/3dbag – download them first (Step 2a).')
parts = [gpd.read_file(f, layer='lod13_2d') for f in files]
bld = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry='geometry', crs=parts[0].crs)
# ground height is stored per building in the 'pand' layer – join it to the building parts
pand = pd.concat([gpd.read_file(f, layer='pand', ignore_geometry=True) for f in files])
pand = pand[['identificatie', 'b3_h_maaiveld']].drop_duplicates('identificatie')
bld = bld.merge(pand, on='identificatie', how='left')
if bld.crs.to_epsg() == 7415:                 # RD + NAP: same horizontal grid as 28992
    bld = bld.set_crs(CRS, allow_override=True)
else:
    bld = bld.to_crs(CRS)
bld['geometry'] = shapely.force_2d(bld.geometry.values)
bld = bld[bld.intersects(AOI_BUF)]
bld = bld[~bld.geometry.to_wkb().duplicated()]   # buildings on tile borders appear twice
print('3DBAG columns:', [c for c in bld.columns if c.startswith('b3_h')])
print(bld[['b3_h_70p', 'b3_h_maaiveld']].describe().round(1))
bld.to_postgis('bld_lod13', engine, if_exists='replace')
print(f'3DBAG: {len(bld)} building parts')

# ---------- 5. AHN: mosaic + cut DSM and DTM to the same grid ----------
def mosaic(folder, out_name):
    tifs = sorted(p for p in (RAW / 'ahn' / folder).iterdir()
                  if p.suffix.lower() in ('.tif', '.tiff'))  # rasters only, not QGIS .aux.xml files
    if not tifs:
        sys.exit(f'No GeoTIFFs in data/raw/ahn/{folder} – download them first (Step 2a).')
    srcs = [rasterio.open(t) for t in tifs]
    arr, transform = merge(srcs, bounds=BBOX, res=RES, nodata=-9999)
    prof = srcs[0].profile | {'driver': 'GTiff', 'height': arr.shape[1], 'width': arr.shape[2],
                              'transform': transform, 'nodata': -9999, 'count': 1,
                              'dtype': 'float32', 'compress': 'deflate'}
    with rasterio.open(RAW / out_name, 'w', **prof) as dst:
        dst.write(arr.astype('float32'))
    for s in srcs:
        s.close()
    print(f'AHN {folder}: {arr.shape[2]} x {arr.shape[1]} px -> {out_name}')

mosaic('dsm', 'dsm_05m.tif')
mosaic('dtm', 'dtm_05m.tif')
print('Step 2 done.')
