import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # must come first

import json
import numpy as np, rasterio, geopandas as gpd, pdal
from rasterio.fill import fillnodata
from rasterio.features import rasterize, shapes, sieve
from rasterstats import zonal_stats
from scipy.ndimage import binary_dilation
from shapely.geometry import shape
from sqlalchemy import create_engine
from config import DB, RAW, PROC, CRS, BBOX
from scipy.ndimage import binary_dilation, binary_closing

engine = create_engine(DB)

# ---------- 1. Read DSM and DTM ----------
with rasterio.open(RAW / 'dsm_05m.tif') as src:
    dsm = src.read(1).astype('float32'); dsm[dsm == src.nodata] = np.nan
    prof, T = src.profile, src.transform
with rasterio.open(RAW / 'dtm_05m.tif') as src:
    dtm = src.read(1).astype('float32'); valid = dtm != src.nodata

# The AHN DTM has holes under buildings – fill them so the ground is continuous
dtm = fillnodata(dtm, mask=valid.astype('uint8'), max_search_distance=200)
with rasterio.open(PROC / 'dtm_filled.tif', 'w', **(prof | {'dtype': 'float32', 'nodata': -9999})) as dst:
    dst.write(dtm, 1)

H, W = dsm.shape

# ---------- 2. Building mask A: 3DBAG footprints, 1 m wider (facades, gutters) ----------
bld = gpd.read_postgis('SELECT geometry FROM bld_lod13', engine, geom_col='geometry')
mask_3dbag = rasterize(((g, 1) for g in bld.buffer(1.0)), out_shape=(H, W),
                       transform=T, fill=0, dtype='uint8') == 1

# ---------- 3. Building mask B: AHN point cloud, class 6 = building (same flight as the DSM) ----------
xmin, ymin, xmax, ymax = BBOX
mask_ahn = np.zeros((H, W), bool)

def burn(a):
    '''Mark the raster cells that contain building points; returns how many points fell inside.'''
    col = ((a['X'] - T.c) / T.a).astype(int)
    row = ((a['Y'] - T.f) / T.e).astype(int)
    ok = (row >= 0) & (row < H) & (col >= 0) & (col < W)
    mask_ahn[row[ok], col[ok]] = True
    return int(ok.sum())

laz_files = sorted((RAW / 'ahn' / 'laz').glob('*.laz'))
if not laz_files:
    print('WARNING: no .laz files in data/raw/ahn/laz – only the 3DBAG building mask is used.')
for f in laz_files:
    pipe = pdal.Pipeline(json.dumps([
        {'type': 'readers.las', 'filename': str(f)},                                # reads LAZ and COPC
        {'type': 'filters.range', 'limits': 'Classification[6:6]'},                 # buildings only
        {'type': 'filters.crop', 'bounds': f'([{xmin},{xmax}],[{ymin},{ymax}])'},   # our area only
    ]))
    n = 0
    try:                                    # newer python-pdal: stream in chunks (low memory)
        for a in pipe.iterator(chunk_size=1_000_000):
            n += burn(a)
    except AttributeError:                  # older python-pdal: read everything at once
        pipe.execute()
        for a in pipe.arrays:
            n += burn(a)
    print(f'{f.name}: {n:,} building points')

mask_ahn = binary_dilation(mask_ahn, iterations=2)     # close small gaps, add a 1 m margin
bmask = mask_3dbag | mask_ahn
with rasterio.open(PROC / 'ahn_buildings.tif', 'w', **(prof | {'dtype': 'uint8', 'nodata': 0})) as dst:
    dst.write(mask_ahn.astype('uint8'), 1)
print(f'building mask: 3DBAG {mask_3dbag.mean() * 100:.1f}% of pixels, '
      f'AHN {mask_ahn.mean() * 100:.1f}%, combined {bmask.mean() * 100:.1f}%')

# ---------- 4. Trees: high, not a building ----------
ndsm = dsm - dtm
trees = (ndsm > 2.5) & ~bmask & np.isfinite(ndsm)
trees = binary_closing(trees, iterations=3) & ~bmask      # join leafless branch hits into crowns (~1.5 m)
trees = sieve(trees.astype('uint8'), size=16, connectivity=8)   # drop blobs < 4 m² (poles, signs)

with rasterio.open(PROC / 'trees_mask.tif', 'w', **(prof | {'dtype': 'uint8', 'nodata': 0})) as dst:
    dst.write(trees, 1)

# ---------- 5. Crown polygons with height ----------
polys = [shape(g) for g, v in shapes(trees, mask=trees == 1, transform=T)]
crowns = gpd.GeoDataFrame(geometry=polys, crs=CRS)
zs = zonal_stats(crowns, np.where(trees == 1, ndsm, np.nan), affine=T,
                 stats=['max', 'percentile_90'], nodata=np.nan)
crowns['h_max'] = [z['max'] for z in zs]
crowns['h_p90'] = [z['percentile_90'] for z in zs]
crowns['area_m2'] = crowns.area.round(1)
crowns.to_postgis('trees', engine, if_exists='replace')

print(f'{len(crowns)} crown polygons, {crowns.area.sum():.0f} m² canopy, '
      f'median height {crowns.h_p90.median():.1f} m')