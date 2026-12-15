# Midterm Assignment – Answer Sheet

**Student name:** Pei Shi Tan
**Date:** 16 December 2026

**Working title:** *ShadeTwin Enschede – a digital twin of sidewalk shade for heat-resilient street planning*
**Version:** code-based (Python, PostgreSQL/PostGIS, pygeoapi, pg2b3dm, CesiumJS)

## Preparation: existing Digital Twins

| Question | [3DBAG](https://3dbag.nl) | [Klimaateffectatlas](https://www.klimaateffectatlas.nl) |
| --- | --- | --- |
| Goal | Open 3D building models derived from BAG and AHN | Support municipal heat-stress screening |
| Questions | Building height, roof shape and volume | Felt temperature, shade and distance to cool places |
| Strength | National coverage, multiple LoDs and quality checks | Comparable national indicators |
| Improvement | Add dynamic observations and simulations to the static model | Enable local 3D exploration and intervention scenarios |
| Users | GIS professionals, researchers and municipalities | Climate-adaptation officers, water boards and consultants |
| Measurements | Completeness, validity and height accuracy | PET classes, shade percentage and distance to coolness |

**Lesson:** Combine open 3D geometry with street-level shade indicators, environmental observations and simplified intervention scenarios.

## 1. Decision Making

### 1.1 Your study case

**Study case:** Enschede city centre, approximately **0.9 km²**, from the station square to Oldenzaalsestraat and Van Heekplein / Boulevard 1945. A provisional 150 m buffer includes surrounding shadow-casting objects. Its adequacy will be tested against maximum obstacle height and minimum solar elevation.

**Why this area?** The centre contains shops, public transport, pedestrian streets and paved squares, with contrasting shade conditions. Its limited extent supports processing at 0.5 m resolution on a laptop.

![Study Area Boundary](figures/study_area.png)

**What is your Digital Twin goal?**

Support the municipality of Enschede in prioritising locations for shade-enhancing interventions along pedestrian routes. The prototype integrates 3D geometry, LiDAR-derived vegetation, pedestrian infrastructure and environmental observations. It supports preliminary planning, not definitive planting feasibility or thermal-comfort assessment.

**What questions can your Digital Twin answer?**

- Which walking surfaces receive the least shade between 12:00 and 18:00 on a representative summer day?
- Which shade-deficient segments have high potential pedestrian importance, and where do they cluster?
- What surface types occur at candidate locations for further feasibility investigation?
- How would a proposed tree change nearby shade-hours under a simplified crown scenario?
- How do available local air-temperature observations vary relative to KNMI and surrounding modelled shade?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy (low / medium / high) | Domain knowledge of the theme (low / medium / high) |
| --- | --- | --- | --- | --- | --- |
| **Climate adaptation team, Gemeente Enschede (primary user)** | Policy officers preparing the heat plan and planting programme | A defensible list of places to green first | Street-level indicators, ranking and hotspots, scenarios, export, an open API | Medium: use viewers and GIS layers, do not run analyses | High: know heat stress and the national method |
| Green maintenance (Stadsbeheer) | Plant and maintain trees | Feasible proposals | Candidates with existing trees, street layout, pavement or carriageway | Medium: work with maps and asset registers | High (trees) |
| City-centre entrepreneurs | Shop and terrace owners | A comfortable centre, no lost terrace space | A simple 3D view of missing shade and plans | Low: need a picture, not data | Low–medium |
| Residents and visitors | People walking in the centre | Shaded routes and places to rest | A simple map | Low | Low |

**Summary of user requirements:** Street-level shade indicators, ranked candidates grouped into named hotspots, surface-type screening, interactive 3D exploration, optional planting scenarios, temperature context and reusable GIS outputs. These are proposed requirements, not confirmed stakeholder consultation results.

**How will you measure these outcomes?**

Indicators follow backward chaining (Cárdenas-León et al., 2026a). **21 July, 12:00–18:00 CEST** represents a standardised summer direct-sunlight scenario, not necessarily the hottest day. Additional summer dates will test sensitivity.

| Indicator | Definition | Unit | Update |
| --- | --- | --- | --- |
| Shaded surface (S15) | Shaded fraction of segment at 15:00 × 100 | % | Geometry/scenario change |
| Shade-hours (SH) | Area-weighted equivalent shade-hours over six hours | h (0–6) | As S15 |
| Canopy cover (CC) | Crown area within the external 10 m buffer ring divided by ring area | % | New canopy data |
| Pedestrian importance (PI) | Proxy: 1.0 within 10 m of pedestrian streets or 150 m of stops/station; 0.5 otherwise. Only confirmed pedestrian-accessible carriageways enter the analysis. | weight | Network change |
| Priority score (PS) | PI × (6 − SH) / 6 | 0–1 | Recompute |
| Hotspot area | Adjacent or nearby candidate polygons grouped into named places | m² | Recompute |
| Temperature anomaly (ΔT) | Quality-screened local air temperature minus simultaneous KNMI Twenthe temperature | °C | Hourly, if available |
| Scenario gain (ΔSH) | Scenario SH minus baseline SH | h | On demand |

For each time step, S(t) = shaded area / segment area. SH is the trapezoidal integral of S(t) using 13 observations at 30-minute intervals (12 intervals). A segment shaded over half its area throughout the afternoon has SH = 3 h; this is not individual pedestrian exposure duration.

PI is a heuristic, not observed footfall. The provisional PS threshold of 0.9 selects only high-PI segments with SH ≤ 0.6 h. Display shade deficit separately, including low-PI locations, and test alternative weights and thresholds. Polygons below 25 m² remain visible but are provisionally excluded from ranking; assess sensitivity to this rule.

**Functionalities (traceable to the needs above).**

| # | Functionality | Need / indicator | Priority |
| --- | --- | --- | --- |
| F1 | Compute shade per segment, 12:00–18:00 | S15, SH | Must |
| F2 | 3D buildings and trees, segments coloured by shade-hours | Convincing evidence | Must |
| F3 | Click a segment → indicators, surface class, rank, hotspot | Defensible list, initial screening | Must |
| F4 | Top-20 table and hotspot list, CSV/GeoJSON download | Planting programme input | Must |
| F5 | Time slider moving sun and shadows | Explain *why* a street is unshaded | Should |
| F6 | Sensor temperature layer and chart | Environmental context | Should |
| F7 | Place a tree → ΔSH for nearby segments | Test a proposal | Could |
| F8 | Results through OGC API – Features; 3D Tiles for visualisation | Reuse | Must |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose in the Digital Twin | Available? (yes / no / partly) | Open source or proprietary | Source and link | How you will collect or access it |
| --- | --- | --- | --- | --- | --- |
| BGT wegdeel (road segment), begroeid terreindeel (vegetated land area) | Analysis units; green areas | Yes | Open, CC0; share: yes | https://api.pdok.nl/lv/bgt/ogc/v1 | OGC API – Features, bbox query; current versions only |
| 3DBAG (`lod13_2d`) | Footprints, LoD1.3 heights | Yes | Open, CC BY 4.0; share: subset with attribution | https://3dbag.nl | GeoPackage tiles, clipped by script |
| AHN6 DSM, DTM 0.5 m, classified point cloud | Terrain, canopy and building height checks | Available according to initial data inventory; verify tile acquisition dates | Open, CC0; share: derived layers, raw data linked | https://www.ahn.nl | GeoTIFF and LAZ tiles, rasterio and PDAL |
| OpenStreetMap | Pedestrian importance | Yes | ODbL; attribution and applicable share-alike requirements | https://www.openstreetmap.org | Overpass API via osmnx |
| RIVM Samen Meten sensors | Street temperature | Partly: few sensors in the centre | Terms to verify; publish permitted summaries only | https://api-samenmeten.rivm.nl/v1.0 | OGC SensorThings API, harvested hourly by script |
| KNMI hourly data, Twenthe | Reference temperature, hot days | Yes | Open, CC BY 4.0; share: yes | https://www.knmi.nl/nederland-nu/klimatologie/uurgegevens | Download, converted by script |
| PDOK aerial photo | Base map, checks | Yes | Open, CC BY 4.0; share: not needed | PDOK WMTS | Streamed |
| PDOK Locatieserver | Hotspot street names | Yes | Terms to verify; use returned names | https://api.pdok.nl/bzk/locatieserver/search/v3_1 | Reverse geocoding |
| Klimaateffectatlas shade map | Validation | Yes | Access and redistribution terms to verify; link only | https://www.klimaateffectatlas.nl | WMS in QGIS |
| Municipal tree register | Exact trees | Unclear: not found as open data | Unknown | Gemeente Enschede | Request; **fallback: AHN6 trees** |

Licence labels are provisional until checked against the exact product metadata. Record acquisition dates, releases, licences and attribution before publishing; link restricted or uncertain data rather than redistribute it.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

BGT defines walking surfaces, 3DBAG and AHN describe shadow-casting geometry, OSM provides a pedestrian-importance proxy, and solar geometry determines shadows. PostGIS links indicators to segments. Sensors and KNMI provide complementary environmental context.

### 3.2 How can you process the data?

1. Download, clip to buffered AOI, align rasters at 0.5 m and reproject to RD New (EPSG:28992). Store vectors in PostGIS. Check buffer adequacy using shadow length H/tan(α), where H is obstacle height and α solar elevation (flat-terrain approximation).
2. Select pedestrian-accessible BGT surfaces. Target approximately 25 m sections; test centreline-based splitting, with original BGT polygons as fallback. Retain surface class and stable IDs.
3. Compare equivalent 3DBAG and AHN building-part elevations in a common vertical datum, using classified building points where available. Flag differences exceeding a provisional 5 m threshold; inspect imagery and dates before correction. Missing or demolished footprints require separate checks.
4. Extract potential crowns using nDSM (DSM − DTM) > 2.5 m, building masking and morphological closing. Screen non-tree objects against imagery. Leaf-off data may underestimate crown extent; opaque crowns may overestimate shading. This is approximate geometric shade, not canopy radiative transfer.
5. Combine terrain, corrected building elevations and canopy heights in a common DSM. Use pvlib solar positions and ground-level ray casting under unobstructed direct sunlight; compute building-only and building-plus-tree shade where feasible. Account for grid orientation relative to solar azimuth.
6. Calculate S15, SH, CC, PI and PS. Cluster candidates using DBSCAN with documented distance and minimum-size settings; calculate union area and label using nearby street names.
7. Publish indicators and 3D geometry. Schedule sensor harvesting where suitable air-temperature streams exist. A tree scenario uses an assumed crown diameter, height and opacity, recalculating ΔSH without implying actual planting suitability.
8. Evaluate the model using the checks below.

**Evaluation plan:**

| Check | Method |
| --- | --- |
| Algorithm verification | Compare with UMEP using identical DSM, dates and times; report pixel agreement and shadow IoU. |
| Geometry sensitivity | Compare LoD1.3 and AHN DSM results; report S15/SH differences and ranking stability. |
| Canopy and shade plausibility | Inspect crowns against aerial imagery; compare with Klimaateffectatlas only where definitions and times are compatible. |
| Parameter sensitivity | Test date, buffer, PI weights, hotspot threshold and crown assumptions. |
| Environmental context | Compare quality-screened, time-matched sensor observations with KNMI; explore associations with shade. |

UMEP and the atlas are comparison models, not independent ground truth. Air temperature cannot directly validate shadow geometry or thermal comfort. Without suitable observed shadows, report verification and sensitivity rather than claim real-world accuracy.

### 3.3 Flowchart

```mermaid
flowchart TD
    subgraph IN[Input data]
      A1[BGT walkable surfaces<br/>PDOK OGC API]
      A2[3DBAG LoD1.3<br/>GeoPackage]
      A3[AHN6 DSM / DTM<br/>+ point cloud]
      A4[OSM pedestrian streets,<br/>stops, station]
      A5[Samen Meten sensors<br/>SensorThings API]
      A6[KNMI Twenthe]
    end
    A1 --> B1[Clip to AOI + 150 m, EPSG:28992,<br/>load into PostGIS]
    A2 --> B1
    A3 --> B1
    A4 --> B1
    B1 --> C1[Select and segment<br/>walkable surfaces]
    B1 --> C2[Trees from AHN6: nDSM > 2.5 m,<br/>building mask, crown closing]
    B1 --> C3[LoD1.3 geometry,<br/>AHN consistency checks]
    C2 --> D1[Model DSM 0.5 m]
    C3 --> D1
    D1 --> E1[Shadow casting<br/>21 July, 12:00–18:00, every 30 min]
    E1 --> F1[Per segment:<br/>S15, SH, CC]
    C1 --> F1
    F1 --> G1[PI, priority score, rank]
    G1 --> G2[Hotspots<br/>clustering + street names]
    G2 --> H1[(PostGIS results)]
    A5 --> S1[Hourly harvest<br/>+ quality control]
    S1 --> H1
    C3 --> T1[3D Tiles<br/>pg2b3dm]
    H1 --> I1[pygeoapi<br/>OGC API – Features]
    I1 --> J1[CesiumJS web viewer]
    T1 --> J1
    J1 --> K1{Verification and sensitivity:<br/>UMEP, LoD, canopy, atlas}
    A6 --> S2[Temperature context]
    S1 --> S2
    S2 --> H1
    K1 -->|large differences| E1
```

### 3.4 Methods and tools

| Step | Tool | Rationale |
| --- | --- | --- |
| Storage | PostgreSQL/PostGIS, Docker | Spatial SQL and concurrent service access; GeoPackage is a simpler alternative. |
| ETL | Python, requests, geopandas, osmnx | Scripted, reproducible acquisition and processing. |
| Geometry | rasterio, PDAL, SciPy, rasterstats | Height checks, raster alignment and approximate canopy extraction. |
| Shadows | pvlib, NumPy; UMEP comparison | 2.5D analysis (Ratti & Richens, 2004); simpler than full 3D ray tracing, but cannot resolve overhangs or crown transmission. |
| Indicators | NumPy, PostGIS, DBSCAN | Spatial aggregation and candidate clustering. |
| Feature service | pygeoapi | OGC API – Features; document supported filters and formats. GeoServer WFS is an alternative. |
| 3D geometry | pg2b3dm and HTTP hosting | Generate and serve building tiles; verify output version. |
| Sensors | Scheduled Python harvesting | Quality control, caching and consistent timestamps. |
| Interface | CesiumJS, Chart.js | Open-source 3D viewer and charts. |

### 3.5 Architecture design

```mermaid
flowchart LR
    subgraph S[Data sources – services CONSUMED]
      P1[PDOK BGT<br/>OGC API – Features]
      P2[PDOK aerial photo<br/>WMTS]
      P3[3DBAG<br/>GeoPackage download]
      P4[AHN6 DSM, DTM, LAZ<br/>download]
      P5[RIVM Samen Meten<br/>OGC SensorThings API]
      P6[OSM Overpass API]
      P7[PDOK Locatieserver]
      P8[KNMI hourly data]
      P9[Klimaateffectatlas comparison]
    end
    subgraph PR[Processing – Python scripts]
      PY1[ETL]
      PY2[Trees + model DSM]
      PY3[Shadows, indicators,<br/>hotspots]
      PY4[Scheduled sensor harvest<br/>and KNMI comparison]
      PY5[Optional tree scenario]
      QA[Verification and sensitivity]
    end
    subgraph ST[Storage]
      DB[(PostgreSQL / PostGIS)]
      FS[Shadow time series, rasters,<br/>3D Tiles files]
    end
    subgraph SV[Services PROVIDED]
      OA[pygeoapi – OGC API – Features<br/>sidewalk_shade, hotspots,<br/>buildings, trees, sensors]
      TT[3D Tiles generation<br/>pg2b3dm]
    end
    subgraph UI[User interface]
      CE[CesiumJS web app<br/>pop-ups, time slider, ranking,<br/>hotspots, sensor chart]
    end
    P1 --> PY1
    P3 --> PY1
    P6 --> PY1
    P4 --> PY2
    P7 --> PY3
    P5 --> PY4
    P8 --> PY4
    P9 --> QA
    PY3 --> QA
    FS --> QA
    DB --> PY2
    FS --> PY3
    PY3 --> FS
    CE -. optional scenario request .-> PY5
    FS --> PY5
    PY5 --> DB
    PY1 --> DB
    PY2 --> DB
    PY2 --> FS
    DB --> PY3 --> DB
    PY4 --> DB
    DB --> OA
    DB --> TT
    TT --> FS
    OA --> CE
    FS --> HTTP[HTTP file hosting]
    HTTP --> CE
    P2 --> CE
    OA -. GeoJSON / CSV / OpenAPI .-> EXT[Other systems:<br/>municipal GIS, dashboards, AI agents]
```

**Consumed:** PDOK BGT, aerial imagery and Locatieserver; 3DBAG and AHN downloads; OSM Overpass; RIVM SensorThings and KNMI. Klimaateffectatlas supports comparison.

**Provided:** OGC API – Features via pygeoapi (`sidewalk_shade`, `hotspots`, `buildings`, `trees`, and `sensors` if available), plus an HTTP-served building tileset. Publish example queries, GeoJSON outputs and supported formats. CSV export can be implemented in the viewer. Optional scenario processing is a stretch goal.

**Why this architecture?** Python separates analysis from service delivery; PostGIS supports querying and reuse. An ArcGIS Online web scene could simplify hosting and visualisation and also supports automation, but this architecture offers greater control over custom processing and open-standard interfaces. Test a clean rebuild and document dependencies, hosting and coordinate transformations.

### 3.6 3D representation – which LoD does the user need?

LoD1.3 captures building-part height differences absent from LoD1.2 while simplifying roofs relative to LoD2.2 (Biljecki et al., 2016). It is a reasonable starting point for ground shade, but roof shape may influence narrow streets. Compare with AHN DSM shadows and assess indicator differences and ranking stability before accepting the simplification.

Use consistent building geometry and approximate crown outlines/heights for analysis and visualisation. Display precomputed shadow layers for the analytical time slider where feasible; distinguish illustrative Cesium shadows from calculated results. LoD2.2 is optional for recognisability; detailed facades are outside scope.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.svg)

(1) 3D view, segments red (0–1 shade-hours) to blue (5–6), hotspots outlined; (2) pop-up with indicators, surface class, rank and hotspot; (3) time slider 12:00–18:00; (4) top-20 table and hotspot list with download; (5) sensor points (live / inactive) and temperature chart; (6) "Plant a tree" tool.

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The officer explores the 3D centre, selects hotspots, inspects shade-hours, canopy, PI and surface classes, and exports candidates or queries the API. A time slider explains changing shade; sensor charts and tree scenarios are optional extensions.

**Expected outcomes:** Ranked shade-deficit locations for further municipal investigation, a shareable 3D view, documented model limitations and reusable geospatial services. The prototype combines periodic geometry updates, dynamic solar simulation and environmental observations where available. Actual planting requires checks on utilities, rooting space, accessibility, ownership and maintenance.

## 5. Work plan, risks and fallback

**Status.** A first version of the pipeline, API, 3D Tiles and viewer already runs: early tests were needed to decide on the AOI, the AHN version and the corrections above. The remaining weeks prioritise verification, a reliable feature service and demonstration; scenarios are optional.

| Week | Dates | Tasks | Deliverable |
| --- | --- | --- | --- |
| 1 | 17–21 Dec | LoD sensitivity; reference-day robustness; shadows vs UMEP | Validation numbers (part 1) |
| 2 | 22 Dec–4 Jan (holiday, lighter) | Canopy checks; priority sensitivity; sensor/atlas comparison if suitable | Validation table |
| 3 | 5–11 Jan | Complete core features; optional F7 scenario tool | Scenario tool or precomputed scenarios |
| 4 | 12–18 Jan | Viewer polish; README with API examples; clean rebuild test | Tag `v0.9` |
| 5 | 19–22 Jan | Demo video; slides; presentation 22 Jan | Video, slides |
| 6 | 23–29 Jan | Final answer sheet, AI section | Tag `v1.0`, submission |

| Risk | Fallback |
| --- | --- |
| Shadow algorithm wrong in some situations | Compare with UMEP; if needed, use UMEP shadow rasters in the same pipeline. |
| Few or inactive sensors in the centre (already observed) | Use suitable nearby sensors and KNMI as context; omit local comparison if unavailable. |
| Leaf-off AHN under-represents crowns | Compare imagery and building-only shade; report crown uncertainty. |
| 3DBAG outdated or invalid footprints | Flag uncertain heights and footprints; inspect imagery and repair invalid geometries. |
| pygeoapi or 3D Tiles fail | Keep at least one working feature service; use local Docker and extruded GeoJSON if tiles fail. |
| Scenario tool not finished | Use precomputed scenarios or omit the optional feature. |

## References

- Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems*, 59, 25–37.
- Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026a). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems*, 131, 102512. https://doi.org/10.1016/j.compenvurbsys.2026.102512
- Lindberg, F., Grimmond, C. S. B., Gabey, A., et al. (2018). Urban Multi-scale Environmental Predictor (UMEP): An integrated tool for city-based climate services. *Environmental Modelling & Software*, 99, 70–87.
- Ratti, C., & Richens, P. (2004). Raster analysis of urban form. *Environment and Planning B: Planning and Design*, 31(2), 297–309.
- Klimaatadaptatie Nederland / Klimaateffectatlas: Gevoelstemperatuurkaart; Schaduw op wandel- en fietspaden. https://www.klimaateffectatlas.nl
- Data and services: 3DBAG https://3dbag.nl · AHN https://www.ahn.nl · PDOK BGT OGC API https://api.pdok.nl/lv/bgt/ogc/v1 · RIVM Samen Meten API https://api-samenmeten.rivm.nl/v1.0 · KNMI hourly data https://www.knmi.nl/nederland-nu/klimatologie/uurgegevens
