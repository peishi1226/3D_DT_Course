# Data sources

Study area: Enschede city centre, 0.75 km² (`data/processed/aoi_study.geojson`),
processed with a 150 m buffer for shadow casting.

| Dataset | Source | Version / date | Licence | Downloaded | Notes |
|---|---|---|---|---|---|
| BGT wegdeel, begroeidterreindeel | PDOK OGC API – Features (api.pdok.nl/lv/bgt/ogc/v1) | current | CC0 | 2026-12-14 | scripted in 01_download.py |
| 3DBAG, layers lod13_2d + pand | 3dbag.nl | <version, e.g. v2025.xx.xx> | CC BY 4.0 | 2026-12-14 | tiles: <tile IDs>; not in Git |
| AHN DSM / DTM 0.5 m | ahn.nl | AHN4; sheets 257000_470000, 257000_471000, 258000_470000, 258000_471000; flown 22 Dec 2021 (leaf-off) | CC0 | 2026-12-14 | not in Git (size); flight date read from GpsTime in the point cloud with PDAL |
| OpenStreetMap (pedestrian streets, bus stops, station) | Overpass API via osmnx | snapshot of download date | ODbL | 2026-12-14 | scripted in 01_download.py |
| KNMI hourly data, Twenthe (290) | knmi.nl, uurgegevens 2021–2030 | up to <last date in the file> | CC BY 4.0 | 2026-12-14 | `data/raw/uurgeg_290_2021-2030.txt`; converted in Step 11 |
| RIVM Samen Meten | OGC SensorThings API (api-samenmeten.rivm.nl/v1.0) | live | open | queried live | |

## Columns used

- 3DBAG roof height: `b3_h_70p` (layer lod13_2d, absolute, m NAP)
- 3DBAG ground height: `b3_h_maaiveld` (layer pand, joined on `identificatie`, m NAP)
- BGT sidewalk values (`functie`): `voetpad`, `voetgangersgebied`, `voetpad op trap`

## How to reproduce

1. Download the 3DBAG tiles and AHN sheets listed above into `data/raw/3dbag/` and `data/raw/ahn/dsm|dtm/`.
2. Download the KNMI file into `data/raw/`.
3. Run `.\run_all.ps1` from `final/`.

## Attribution

3DBAG © 3D geoinformation group TU Delft (CC BY 4.0); BGT and AHN via PDOK (CC0);
© OpenStreetMap contributors (ODbL); KNMI (CC BY 4.0); RIVM Samen Meten.