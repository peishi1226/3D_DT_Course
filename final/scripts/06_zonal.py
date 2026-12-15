import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np, rasterio, geopandas as gpd, pandas as pd
from rasterio.features import rasterize
from sqlalchemy import create_engine
from config import DB, PROC

engine = create_engine(DB)
seg = gpd.read_postgis('SELECT seg_id, geom FROM segments', engine, geom_col='geom')

with rasterio.open(PROC / 'shadows_20260721.tif') as src:
    stack, T, prof = src.read(), src.transform, src.profile     # (13, H, W)

lab = rasterize(zip(seg.geom, seg.seg_id), out_shape=stack.shape[1:], transform=T,
                fill=0, dtype='int32')
with rasterio.open(PROC / 'seg_labels.tif', 'w',
                   **(prof | {'count': 1, 'dtype': 'int32', 'nodata': 0})) as dst:
    dst.write(lab, 1)

flat = lab.ravel()
n = int(seg.seg_id.max()) + 1
count = np.bincount(flat, minlength=n)
frac = np.array([np.bincount(flat, weights=b.ravel(), minlength=n) / np.maximum(count, 1)
                 for b in stack])                            # (13, n): shaded share per time step

ids = seg.seg_id.to_numpy()
stats = pd.DataFrame({
    'seg_id': ids,
    's15': 100 * frac[6, ids],                               # band 7 = 15:00
    'sh': np.trapezoid(frac[:, ids], dx=0.5, axis=0),        # shade-hours, 0–6
    'n_px': count[ids],
})
stats = stats[stats.n_px > 0]
stats.to_sql('shade_stats', engine, if_exists='replace', index=False)
print(stats[['s15', 'sh']].describe().round(2))
