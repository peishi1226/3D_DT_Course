import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
from sqlalchemy import create_engine
from config import DB, RAW, PROC, AOI

with rasterio.open(RAW / 'dsm_05m.tif') as src:
    dsm = src.read(1).astype('float32'); dsm[dsm == src.nodata] = np.nan
    prof, T = src.profile, src.transform
with rasterio.open(PROC / 'model_dsm.tif') as src:
    model = src.read(1)

diff = model - dsm
bld = gpd.read_postgis('SELECT geometry FROM bld_lod13', create_engine(DB), geom_col='geometry')
inner = rasterize(((g, 1) for g in bld.buffer(-1.5) if not g.is_empty), out_shape=dsm.shape,
                  transform=T, fill=0, dtype='uint8') == 1          # roofs, 1.5 m away from edges
d = diff[inner & np.isfinite(diff)]
print(f'roof interiors: median {np.median(d):.2f} m, '
      f'50% within ±{np.percentile(np.abs(d), 50):.1f} m, 90% within ±{np.percentile(np.abs(d), 90):.1f} m, '
      f'{(np.abs(d) > 5).mean() * 100:.1f}% of roof pixels off by more than 5 m')

with rasterio.open(PROC / 'check_model_minus_dsm.tif', 'w', **(prof | {'dtype': 'float32', 'nodata': -9999})) as dst:
    dst.write(np.where(np.isfinite(diff), diff, -9999).astype('float32'), 1)


aoi = rasterize(((g, 1) for g in AOI.geometry), out_shape=dsm.shape,
                transform=T, fill=0, dtype='uint8') == 1
d2 = diff[inner & aoi & np.isfinite(diff)]
print(f'inside AOI only: median {np.median(d2):.2f} m, '
      f'50% within ±{np.percentile(np.abs(d2), 50):.1f} m, 90% within ±{np.percentile(np.abs(d2), 90):.1f} m, '
      f'{(np.abs(d2) > 5).mean() * 100:.1f}% of roof pixels off by more than 5 m')