import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import requests, pandas as pd
from sqlalchemy import create_engine, text
from config import DB, SQL, PROC
from shadetwin.db import run_sql

# Manual name corrections, checked against OpenStreetMap (study area, eps = 25).
# The reverse geocoder returns the street nearest to one point inside the hotspot,
# which on long or L-shaped hotspots can be a side street or junction.
NAME_FIX = {2: 'Beltstraat / Koningsplein',
            3: 'Boulevard 1945 (at Van Heekplein)',
            5: 'Oldenzaalsestraat (at De Klomp)',
            8: 'Oldenzaalsestraat (at Wilhelminastraat)',
            10: 'H.J. van Heekplein (south-east)'}

run_sql(SQL / '04_hotspots.sql')
engine = create_engine(DB)

# Name each hotspot after the nearest street (PDOK Locatieserver, reverse geocoding)
pts = pd.read_sql('SELECT hotspot_id, ST_Y(ST_PointOnSurface(geom)) AS lat, '
                  'ST_X(ST_PointOnSurface(geom)) AS lon FROM hotspots', engine)
URL = 'https://api.pdok.nl/bzk/locatieserver/search/v3_1/reverse'
with engine.begin() as conn:
    for r in pts.itertuples():
        name = None
        try:
            js = requests.get(URL, params={'lat': r.lat, 'lon': r.lon, 'type': 'weg', 'rows': 1},
                              timeout=30).json()
            doc = js['response']['docs'][0]
            name = doc.get('straatnaam') or doc.get('weergavenaam')
        except Exception as e:
            print(f'hotspot {r.hotspot_id}: no name found ({e})')
        name = NAME_FIX.get(r.hotspot_id, name)
        conn.execute(text('UPDATE hotspots SET name = :n WHERE hotspot_id = :h'),
                     {'n': name or f'Hotspot {r.hotspot_id}', 'h': r.hotspot_id})

out = pd.read_sql('SELECT hotspot_id, name, n_cells, area_m2, sh_mean, s15_mean, road_pct '
                  'FROM hotspots ORDER BY hotspot_id', engine)
out.to_csv(PROC / 'hotspots.csv', index=False)
print(out.to_string(index=False))
print(f'\n{len(out)} hotspots, {out.area_m2.sum():.0f} m² in total')
big = out[out.area_m2 >= 100]                       # only these are reported
print(f'{len(big)} hotspots of at least 100 m², {big.area_m2.sum():.0f} m² '
      f'({big.area_m2.sum() / out.area_m2.sum() * 100:.1f}% of the candidate area)')
