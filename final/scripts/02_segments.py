import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from config import SQL
from shadetwin.db import run_sql, scalar

run_sql(SQL / '01_segments.sql')
for surface in ['pedestrian', 'road']:
    n = scalar(f"SELECT count(*) FROM segments WHERE surface = '{surface}'")
    area = scalar(f"SELECT round(sum(ST_Area(geom))::numeric) FROM segments WHERE surface = '{surface}'")
    print(f'{surface:10s}: {n} segments, {area} m²')
