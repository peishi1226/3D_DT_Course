'''Settings shared by every script. Change things here, not in the scripts.'''
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent          # the final\ folder
RAW = ROOT / 'data' / 'raw'
PROC = ROOT / 'data' / 'processed'
SQL = ROOT / 'sql'

DB = 'postgresql://postgres:shadetwin@localhost:5433/shadetwin'   # 5433 if you changed the port
CRS = 28992              # RD New
RES = 0.5                # m, raster cell size
BUFFER = 150             # m, buildings outside the AOI still cast shadow inside it

DAY = '2026-07-21'       # reference hot day
LAT, LON = 52.219, 6.894 # Enschede centre, for the sun position

# 3DBAG height columns – confirm the names in Step 2 and change them here if needed
ROOF_COL = 'b3_h_dak_70p'
GROUND_COL = 'b3_h_maaiveld'

_aoi_file = PROC / 'aoi.geojson'
if _aoi_file.exists():
    import geopandas as gpd
    AOI = gpd.read_file(_aoi_file).to_crs(CRS)
    AOI_BUF = AOI.buffer(BUFFER).union_all()
    _x0, _y0, _x1, _y1 = AOI_BUF.bounds
    # snap to whole metres so every raster lands on the same clean 0.5 m grid
    BBOX = (math.floor(_x0), math.floor(_y0), math.ceil(_x1), math.ceil(_y1))
