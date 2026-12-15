import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import json, re
from datetime import datetime, timezone, timedelta
import requests, geopandas as gpd
from shapely.geometry import Point
from sqlalchemy import create_engine
from config import DB, AOI

STA = 'https://api-samenmeten.rivm.nl/v1.0'
M = 0.01                                                    # ~1 km margin around the AOI
x0, y0, x1, y1 = AOI.to_crs(4326).total_bounds
box = (x0 - M, y0 - M, x1 + M, y1 + M)

def get_all(url, params):
    '''Follow @iot.nextLink pages; returns all items (empty list if none).'''
    out = []
    while url:
        js = requests.get(url, params=params, timeout=120).json()
        out += js.get('value') or []
        url, params = js.get('@iot.nextLink'), None
    return out

def prop_name(ds):
    '''Name of what a datastream measures; fetched separately if the server did not expand it.'''
    op = ds.get('ObservedProperty')
    if op:
        return op.get('name', '')
    try:
        js = requests.get(f"{STA}/Datastreams({ds['@iot.id']})/ObservedProperty", timeout=60).json()
        return js.get('name', '')
    except Exception:
        return ''

def inside(lon, lat):
    return box[0] <= lon <= box[2] and box[1] <= lat <= box[3]

# 1. All sensors in the municipality of Enschede (the API does not support spatial filters)
things = get_all(f'{STA}/Things', {'$filter': "properties/codegemeente eq '153'",
                                   '$expand': 'Locations,Datastreams', '$top': 200})
print(f'{len(things)} sensors in Enschede')

# 2. Keep sensors inside the box, with a temperature datastream that has plausible data
rows = []
for th in things:
    locs = th.get('Locations') or []
    if not locs:
        continue
    lon, lat = locs[0]['location']['coordinates'][:2]
    if not inside(lon, lat):
        continue
    for ds in th.get('Datastreams') or []:
        prop = prop_name(ds)
        text = f"{prop} {ds.get('name', '')} {ds.get('description', '')}"
        if not re.search('temp', text, re.I):
            continue
        obs = requests.get(f"{STA}/Datastreams({ds['@iot.id']})/Observations", timeout=60, params={
            '$orderby': 'phenomenonTime desc', '$top': 48,
            '$select': 'phenomenonTime,result'}).json().get('value') or []
        series = [[o['phenomenonTime'], o['result']] for o in reversed(obs)
                  if isinstance(o.get('result'), (int, float)) and -30 <= o['result'] <= 50]   # plausible values only
        if not series:
            continue
        t_last = datetime.fromisoformat(series[-1][0].replace('Z', '+00:00'))
        live = datetime.now(timezone.utc) - t_last < timedelta(days=3)
        rows.append({'id': len(rows) + 1, 'name': th['name'], 'property': prop,
                     'datastream_id': ds['@iot.id'],
                     'latest': series[-1][1], 'latest_time': series[-1][0],
                     'status': 'live' if live else 'inactive',
                     'obs': json.dumps(series), 'geometry': Point(lon, lat)})

print(f'{len(rows)} temperature sensors with plausible data inside the AOI + {M} degrees')
if not rows:
    sys.exit('No temperature sensors in the box - try a larger margin M (e.g. 0.03).')

# 3. Store in PostGIS (served by pygeoapi as the 'sensors' collection)
gdf = gpd.GeoDataFrame(rows, geometry='geometry', crs=4326)
gdf.to_postgis('sensors', create_engine(DB), if_exists='replace', index=False)
print(gdf[['name', 'status', 'latest', 'latest_time']].to_string(index=False))