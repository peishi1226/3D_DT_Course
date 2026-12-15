import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
from rasterstats import zonal_stats
from sqlalchemy import create_engine
from config import DB, RAW, PROC, ROOF_COL, GROUND_COL
from scipy.ndimage import binary_opening

engine = create_engine(DB)

with rasterio.open(RAW / 'dsm_05m.tif') as src:
    dsm = src.read(1).astype('float32'); dsm[dsm == src.nodata] = np.nan
    prof, T = src.profile, src.transform
with rasterio.open(PROC / 'dtm_filled.tif') as src:
    dtm = src.read(1)
with rasterio.open(PROC / 'trees_mask.tif') as src:
    trees = src.read(1) == 1
with rasterio.open(PROC / 'ahn_buildings.tif') as src:
    ahn_bld = src.read(1) == 1

# ---------- 1. 3DBAG parts, checked against AHN6 ----------
bld = gpd.read_postgis(f'SELECT geometry, "{ROOF_COL}" AS h, "{GROUND_COL}" AS g '
                       f'FROM bld_lod13 WHERE "{ROOF_COL}" IS NOT NULL', engine, geom_col='geometry')
inner = bld.geometry.buffer(-1.0)                         # avoid edge pixels
inner = inner.where(~inner.is_empty, bld.geometry)        # very small parts: use the full footprint
zs = zonal_stats(inner, dsm, affine=T, stats=['median'], nodata=np.nan)
bld['h_ahn'] = [z['median'] for z in zs]

changed = (bld.h - bld.h_ahn).abs() > 5
demolished = changed & ((bld.h_ahn - bld.g) < 2.5)        # AHN6 sees (almost) ground there
bld['h_used'] = np.where(changed, bld.h_ahn, bld.h)
bld.loc[demolished, 'h_used'] = np.nan
bld['status'] = np.select([demolished, changed], ['demolished', 'height from AHN6'], '3DBAG')
print(bld.status.value_counts().to_string())

roof = rasterize(((geom, h) for geom, h in zip(bld.geometry, bld.h_used) if np.isfinite(h)),
                 out_shape=dtm.shape, transform=T, fill=np.nan, dtype='float32')

# ---------- 2. AHN6 buildings missing from 3DBAG (new buildings) ----------
new = ahn_bld & ~np.isfinite(roof) & ((dsm - dtm) > 2.5)
print(f'new buildings from AHN6 (not in 3DBAG): {new.sum() * 0.25:.0f} m²')

# ---------- 3. Model DSM ----------
no_trees = np.where(np.isfinite(roof), roof, dtm)
no_trees = np.where(new, dsm, no_trees)
# ---------- 3b. Pixel-level change correction ----------
# where LoD model and AHN6 differ by > 5 m over an area at least ~3 m wide
# (not just a thin strip along a wall), use the 2025 surface
big = (np.abs(no_trees - dsm) > 5) & np.isfinite(dsm) & ~trees
big = binary_opening(big, iterations=3)
no_trees = np.where(big, dsm, no_trees)
print(f'pixel-level correction: {big.sum() * 0.25:.0f} m² replaced by the AHN6 surface')
model = np.where(trees & np.isfinite(dsm), np.maximum(dsm, no_trees), no_trees)

out = prof | {'dtype': 'float32', 'nodata': -9999}
for name, arr in [('model_dsm.tif', model), ('model_dsm_notrees.tif', no_trees)]:
    with rasterio.open(PROC / name, 'w', **out) as dst:
        dst.write(arr.astype('float32'), 1)

# keep the corrected heights for the viewer (Step 7, 03_web.sql)
bld.to_postgis('bld_model', engine, if_exists='replace')

diff = model - np.where(np.isfinite(dsm), dsm, model)
print(f'model - AHN DSM: median {np.nanmedian(diff):.2f} m, '
      f'95% within ±{np.nanpercentile(np.abs(diff), 95):.1f} m')