import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd
from sqlalchemy import create_engine
from config import DB, SQL, PROC
from shadetwin.db import run_sql

run_sql(SQL / '02_indicators.sql')
run_sql(SQL / '03_web.sql')

# top = pd.read_sql('SELECT seg_id, surface, s15, sh, cc, pi, ps, rank, area_m2 FROM sidewalk_shade '
#                  'ORDER BY rank LIMIT 20', create_engine(DB))
top = pd.read_sql('SELECT seg_id, surface, s15, sh, cc, pi, ps, rank, area_m2 FROM sidewalk_shade '
                  'WHERE rank IS NOT NULL ORDER BY rank LIMIT 20', create_engine(DB))
top.to_csv(PROC / 'top20.csv', index=False)
print(top.to_string(index=False))