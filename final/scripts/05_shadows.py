import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np, pandas as pd, pvlib, rasterio
from pyproj import Proj
from config import PROC, RES, DAY, LAT, LON
from shadetwin.shadow import ground_shadow

times = pd.date_range(f'{DAY} 12:00', f'{DAY} 18:00', freq='30min', tz='Europe/Amsterdam')
sun = pvlib.solarposition.get_solarposition(times, latitude=LAT, longitude=LON)

# Grid convergence: RD grid north is ~1° off true north in Enschede
CONV = Proj('EPSG:28992').get_factors(LON, LAT).meridian_convergence
print(f'meridian convergence: {CONV:.2f}°')
sun['azimuth_grid'] = sun['azimuth'] - CONV          # verify the sign once (see Check)
sun[['azimuth_grid', 'apparent_elevation']].rename(columns={'azimuth_grid': 'azimuth'}) \
    .to_json(PROC / 'sun_20260721.json', orient='records')

with rasterio.open(PROC / 'model_dsm.tif') as src:
    model, prof = src.read(1), src.profile
    model[model == src.nodata] = np.nan
with rasterio.open(PROC / 'dtm_filled.tif') as src:
    ground = src.read(1)
    ground[ground == src.nodata] = np.nan
with rasterio.open(PROC / 'trees_mask.tif') as src:
    canopy = src.read(1) == 1

bands = []
for t, az, el in zip(times, sun['azimuth_grid'], sun['apparent_elevation']):
    t0 = time.time()
    bands.append(ground_shadow(model, ground, RES, az, el, canopy).astype('uint8'))
    print(f'{t:%H:%M}  azimuth {az:6.1f}°  elevation {el:5.1f}°  '
          f'shaded {bands[-1].mean() * 100:5.1f}%  ({time.time() - t0:.0f} s)')

with rasterio.open(PROC / 'shadows_20260721.tif', 'w',
                   **(prof | {'count': len(bands), 'dtype': 'uint8', 'nodata': 255})) as dst:
    dst.write(np.stack(bands))
    for i, t in enumerate(times, 1):
        dst.set_band_description(i, t.strftime('%H:%M'))
print('Step 6 done.')
