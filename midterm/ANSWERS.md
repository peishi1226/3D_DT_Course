# Midterm Assignment – Answer Sheet

**Student name:** Pei Shi Tan
**Date:** 16 December 2026

**Working title:** *ShadeTwin Enschede – a digital twin of sidewalk shade for heat-resilient street planning*
**Version:** code-based (Python, PostgreSQL/PostGIS, pygeoapi, pg2b3dm, CesiumJS)

## Preparation: existing Digital Twins

### Example 1: 3DBAG

**Link for access:** https://3dbag.nl

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Open 3D models of all Dutch buildings, generated automatically from BAG footprints and AHN point clouds. |
| What questions can it answer? | How tall is a building, what is its roof shape and volume, and where can I download it. |
| What is positive? | Open (CC BY 4.0), national, several LoDs (1.2, 1.3, 2.2), quality-checked, offered as files and services. |
| What would you have done differently? | It is a 3D *model*, not a *twin*: no dynamic data and no user question. It lags behind demolition and new construction, and has no trees or street space, which matter for shade. |
| Who are the target audience and stakeholders? | GIS professionals, researchers, municipalities, consultants, developers. |
| How are outcomes measured? | Data-quality indicators (validity, completeness, height accuracy) in the 3DBAG quality dashboard. |

![LoD Reference](figures/LoD.jpg)

_Reference: Biljecki et al., 2016._

### Example 2: Klimaateffectatlas – heat maps

**Link for access:** https://www.klimaateffectatlas.nl

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Help municipalities run climate stress tests, including heat stress. |
| What questions can it answer? | Where felt temperature (PET) is high on a hot afternoon, how much of each walking/cycling path is shaded, how far the nearest cool place is. |
| What is positive? | National coverage and a standard method (PET, 12:00–18:00, hot day), so municipalities can compare. |
| What would you have done differently? | It is 2D and static, the national shade map tends to over-estimate shade (the atlas itself advises local analysis), and it cannot test "what if we plant a tree here?". |
| Who are the target audience and stakeholders? | Municipal climate-adaptation officers, water boards, provinces, consultants. |
| How are outcomes measured? | Stress-test indicators (PET classes, % shade, distance to coolness) used in municipal risk dialogues. |

**Lesson:** 3DBAG gives open 3D buildings, the atlas a tested indicator framework. My twin combines both at street level, keeps buildings current with the newest AHN, and adds trees, sensors and planting scenarios.

## 1. Decision Making

### 1.1 Your study case

**Study case:** Enschede city centre: a rectangular area of interest (AOI) of around **0.9 km²** from the station square to Oldenzaalsestraat and Van Heekplein / Boulevard 1945. Calculations use the AOI plus a 150 m buffer, so buildings and trees just outside can cast shadow inside.

**Why this area?** It is Enschede's busiest pedestrian area (shops, market, station), so heat affects many people, including elderly visitors and people waiting for buses, wandering around and spending leisure time. It mixes narrow, shaded streets with trees or buildings and large paved squares without shade. All data is open and current (AHN6, March 2025), and 0.9 km² can be processed at 0.5 m on a laptop.

![Study Area Boundary](figures/study_area.png)

**What is your Digital Twin goal?**

Provide insights to the municipality of Enschede decide **where to add street trees or shade structures first** in the centre, by showing how much shade each piece of walkable street gets on hot afternoons, which **places** stand out, how this relates to measured temperatures, and how a proposed tree would change it.

**What questions can your Digital Twin answer?**

- Which sidewalks and pedestrian streets get the **least shade between 12:00 and 18:00** on a hot summer day?
- Which of these lie on **busy pedestrian routes**, and which **places (hotspots)** do they form?
- Is a candidate fall onto **pavement or carriageway**, i.e. can a tree simply be planted there?
- **What if** we plant a tree at location X: how many shade-hours do nearby segments gain?
- Do **measured street temperatures** agree with where the model sees hot, unshaded places?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy (low / medium / high) | Domain knowledge of the theme (low / medium / high) |
| --- | --- | --- | --- | --- | --- |
| **Climate adaptation team, Gemeente Enschede (primary user)** | Policy officers preparing the heat plan and planting programme | A defensible list of places to green first | Street-level indicators, ranking and hotspots, scenarios, export, an open API | Medium: use viewers and GIS layers, do not run analyses | High: know heat stress and the national method |
| Green maintenance (Stadsbeheer) | Plant and maintain trees | Feasible proposals | Candidates with existing trees, street layout, pavement or carriageway | Medium: work with maps and asset registers | High (trees) |
| City-centre entrepreneurs | Shop and terrace owners | A comfortable centre, no lost terrace space | A simple 3D view of missing shade and plans | Low: need a picture, not data | Low–medium |
| Residents and visitors | People walking in the centre | Shaded routes and places to rest | A simple map | Low | Low |

**Summary of the user requirements: what are the expected outcomes and measurements?**

The climate team wants to **see, per piece of walkable street, how unshaded it is on a hot afternoon and how important it is for pedestrians**. They expect a **ranked list grouped into named hotspots**, showing whether each is pavement or carriageway so green maintenance can judge feasibility; a **3D view with moving sun and shadows** to convince colleagues, councillors and entrepreneurs; a quick way to **test a planting proposal**; a **comparison with measured temperatures** to trust the model; and results **reusable in their own GIS** through an open standard.

**How will you measure these outcomes?**

Indicators are derived backwards from the question (Cárdenas-León et al., 2026a). The reference day is **21 July** (hottest weeks, sun near its maximum, so shadows near their shortest); the window **12:00–18:00 CEST** follows the national heat-map method.

| Indicator name | Description | Unit of measurement | Frequency |
| --- | --- | --- | --- |
| Shaded surface at 15:00 (S15) | Share of a segment shaded at 15:00 on 21 July, from a 3D shadow analysis on a 0.5 m model of terrain, buildings and trees | % of segment area | With each new AHN/3DBAG release, and per scenario |
| Shade-hours (SH) | Hours of shade per segment, 12:00–18:00, every 30 min | hours (0–6) | As S15 |
| Canopy cover (CC) | Tree-crown share of a 10 m ring around the segment | % of ring area | With each new AHN |
| Pedestrian importance (PI) | 1.0 near an OSM pedestrian street (10 m) or a stop/station (150 m), else 0.5; carriageway 1.0 only if car-free | weight | When the street plan changes |
| Priority score (PS) | PI × (6 − SH) / 6, ranked; slivers < 25 m² not ranked | 0–1, rank | Each recomputation |
| Hotspot area | Candidate segments (PS ≥ 0.9) merged into named places | m² | Each recomputation |
| Temperature anomaly (ΔT) | Citizen sensor minus KNMI Twenthe, 12:00–18:00 on hot days | °C | Hourly (live); summer analysis yearly |
| Scenario gain (ΔSH) | Extra shade-hours near a proposed tree | hours | On demand |

**Functionalities (traceable to the needs above).**

| # | Functionality | Need / indicator | Priority |
| --- | --- | --- | --- |
| F1 | Compute shade per segment, 12:00–18:00 | S15, SH | Must |
| F2 | 3D buildings and trees, segments coloured by shade-hours | Convincing evidence | Must |
| F3 | Click a segment → indicators, surface class, rank, hotspot | Defensible list, feasibility | Must |
| F4 | Top-20 table and hotspot list, CSV/GeoJSON download | Planting programme input | Must |
| F5 | Time slider moving sun and shadows | Explain *why* a street is unshaded | Should |
| F6 | Sensor temperature layer and chart | Trust in the model | Should |
| F7 | Place a tree → ΔSH for nearby segments | Test a proposal | Could |
| F8 | Results as OGC API and 3D Tiles for other systems and AI agents | Reuse | Must |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose in the Digital Twin | Available? (yes / no / partly) | Open source or proprietary | Source and link | How you will collect or access it |
| --- | --- | --- | --- | --- | --- |
| BGT wegdeel (`voetpad`, `voetgangersgebied`, `voetpad op trap`, `rijbaan lokale weg`), begroeid terreindeel | Analysis units; green areas | Yes | Open, CC0; share: yes | https://api.pdok.nl/lv/bgt/ogc/v1 | OGC API – Features, bbox query; current versions only |
| 3DBAG (`lod13_2d`, `pand`) | Footprints, LoD1.3 heights | Yes | Open, CC BY 4.0; share: subset with attribution | https://3dbag.nl | GeoPackage tiles, clipped by script |
| AHN6 DSM, DTM 0.5 m, classified point cloud | Ground, trees, building class, updating 3DBAG | Yes (flown March 2025; AHN5 does not cover Enschede) | Open, CC0; share: derived layers, raw data linked | https://www.ahn.nl | GeoTIFF and LAZ tiles, rasterio and PDAL |
| OpenStreetMap | Pedestrian importance | Yes | Open, ODbL; share: with attribution | https://www.openstreetmap.org | Overpass API via osmnx |
| RIVM Samen Meten sensors | Street temperature | Partly: few sensors in the centre | Open; share: summaries | https://api-samenmeten.rivm.nl/v1.0 | OGC SensorThings API, harvested hourly by script |
| KNMI hourly data, Twenthe | Reference temperature, hot days | Yes | Open, CC BY 4.0; share: yes | https://www.knmi.nl/nederland-nu/klimatologie/uurgegevens | Download, converted by script |
| PDOK aerial photo | Base map, checks | Yes | Open, CC BY 4.0; share: not needed | PDOK WMTS | Streamed |
| PDOK Locatieserver | Hotspot street names | Yes | Open; share: names | https://api.pdok.nl/bzk/locatieserver/search/v3_1 | Reverse geocoding |
| Klimaateffectatlas shade map | Validation | Yes | Open service; share: no | https://www.klimaateffectatlas.nl | WMS in QGIS |
| Municipal tree register | Exact trees | Unclear: not found as open data | Unknown | Gemeente Enschede | Request; **fallback: AHN6 trees** |

**Intellectual property.** All core data is open, so code and derived results can be public. Large raw AHN tiles are listed with version and download date in `final/data/README.md` instead of uploaded.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

**BGT surfaces** are the analysis units; each keeps its class (pavement or carriageway). **3DBAG, the AHN6 DTM and AHN6 trees** form the obstacle model. Because 3DBAG lags behind reality, its heights are compared with the **AHN6 DSM**: where they differ by more than 5 m, AHN6 is used. The **AHN6 building class** keeps rooftops out of the tree layer. Trees stay a separate layer, so a *new* tree can be inserted for scenarios. **Sun position + obstacle model** give shadow rasters, summarised per segment. **OSM** gives pedestrian importance, combined with shade into the priority score; candidates are grouped into **hotspots** named via the **PDOK Locatieserver**. **Sensors** are compared with the modelled shade around them and with **KNMI** on hot days.

### 3.2 How can you process the data?

1. Download by script, clip to the AOI + 150 m, reproject to RD New, load into PostGIS.
2. Cut the walkable BGT surfaces into 25 m segments.
3. Extract trees (nDSM > 2.5 m outside buildings); join leafless crowns (AHN is flown leaf-off) and treat them as opaque.
4. Build the 0.5 m model DSM: DTM + corrected LoD1.3 roofs + trees.
5. Cast shadows for 21 July, 12:00–18:00, every 30 min (pvlib sun position, ground-level ray casting).
6. Compute the indicators per segment, rank, and form hotspots.
7. Publish (pygeoapi, 3D Tiles) and harvest sensors hourly.
8. Validate against UMEP, real roof shapes, the aerial photo, sensors, the Klimaateffectatlas, and other reference days.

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
    B1 --> C1[Cut surfaces into<br/>25 m segments, keep class]
    B1 --> C2[Trees from AHN6: nDSM > 2.5 m,<br/>building mask, crown closing]
    B1 --> C3[LoD1.3 roofs,<br/>corrected with AHN6]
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
    J1 --> K1{Validation: UMEP, LoD, trees,<br/>sensors vs KNMI, Klimaateffectatlas}
    A6 --> K1
    K1 -->|large differences| E1
```

### 3.4 Methods and tools

| Step | Method | Tool | Why this choice? |
| --- | --- | --- | --- |
| Storage | Spatial database | PostgreSQL/PostGIS (Docker) | Spatial SQL, directly served by pygeoapi. Alternative GeoPackage: simpler, but cannot back a service. |
| Download | Scripted API queries and downloads | Python (requests, geopandas, osmnx) | Reproducible: one command rebuilds the twin. |
| Trees | nDSM threshold, point-cloud building class, morphological closing | rasterio, PDAL, SciPy | No open tree register; AHN6 is current. |
| Building update | Compare LoD1.3 with the AHN6 DSM | rasterio, rasterstats | Shadows must match today's buildings. |
| Shadows | Ray casting on a 0.5 m DSM (Ratti & Richens, 2004) | pvlib, NumPy; UMEP as cross-check | 2.5D suffices for ground shade and takes seconds. Alternative: 3D ray tracing (Blender) handles overhangs but is far slower. |
| Indicators, hotspots | Zonal statistics, DBSCAN clustering | NumPy, PostGIS | Results stay linked to segments; hotspots are places planners recognise. |
| Provided service | OGC API – Features | pygeoapi (Docker) | Open standard, GeoJSON/CSV + OpenAPI. Alternative GeoServer WFS: heavier, XML-based. |
| 3D streaming | OGC 3D Tiles 1.1 | pg2b3dm (Docker) | Efficient streaming, built straight from PostGIS. |
| Sensors | Server-side harvest | Python, pygeoapi | The SensorThings API allows no browser access (CORS) and no spatial filter. |
| Interface | Web 3D globe | CesiumJS, Chart.js | Open source; 3D Tiles, sun shadows. Alternative ArcGIS Online: quicker, but proprietary. |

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
    end
    subgraph PR[Processing – Python scripts]
      PY1[ETL]
      PY2[Trees + model DSM]
      PY3[Shadows, indicators,<br/>hotspots]
      PY4[Sensor harvest<br/>hourly]
    end
    subgraph ST[Storage]
      DB[(PostgreSQL / PostGIS)]
      FS[Rasters, 3D Tiles files]
    end
    subgraph SV[Services PROVIDED]
      OA[pygeoapi – OGC API – Features<br/>sidewalk_shade, hotspots,<br/>buildings, trees, sensors]
      TT[OGC 3D Tiles 1.1<br/>buildings – pg2b3dm]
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
    PY1 --> DB
    PY2 --> DB
    PY2 --> FS
    DB --> PY3 --> DB
    PY4 --> DB
    DB --> OA
    DB --> TT
    TT --> FS
    OA --> CE
    FS --> CE
    P2 --> CE
    OA -. GeoJSON / CSV / OpenAPI .-> EXT[Other systems:<br/>municipal GIS, dashboards, AI agents]
```

**Consumed:** PDOK BGT (OGC API – Features), aerial photo (WMTS) and Locatieserver; 3DBAG and AHN6 downloads; RIVM Samen Meten (OGC SensorThings API); OSM Overpass.
**Provided:** (1) **OGC API – Features** (pygeoapi) with five collections: `sidewalk_shade` (all indicators, filterable, also CSV), `hotspots`, `buildings`, `trees`, `sensors`; (2) an **OGC 3D Tiles** tileset of the buildings.

**Why this architecture?** Heavy processing runs once in Python; serving is light (database, standard APIs, static page). Results are an open API, not locked in a viewer, so a municipal GIS, dashboard or AI agent can reuse them. **Alternative:** one ArcGIS Online web scene – faster and serverless, but not reproducible as code, dependent on one vendor, and live SensorThings data needs extra tools. For a municipal decision, reproducibility and open reuse matter more.

### 3.6 3D representation – which LoD does the user need?

The question is about **shade on the ground**, which depends mainly on **building height and footprint**; roof shape changes shadow length only slightly. Therefore:

- **LoD1.3** (3DBAG, several heights per building) for the analysis: it captures height differences between building parts, which LoD1.2 misses, at much lower cost than LoD2.2. Outdated heights are corrected with AHN6: **currency matters more than detail**.
- **Check:** shadows on the AHN6 DSM (real roof shapes) are compared with the LoD1.3 shadows for all segments. If S15 changes by only a few percentage points and the candidates stay the same, LoD1.3 is confirmed (Biljecki et al., 2016).
- **Viewer:** the same buildings as 3D Tiles; LoD2.2 is an optional extra for recognisability.
- **Trees as simple crowns** (outline + height): enough for shade.

LoD3 facades would cost much time without changing the answer.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.svg)

(1) 3D view, segments red (0–1 shade-hours) to blue (5–6), hotspots outlined; (2) pop-up with indicators, surface class, rank and hotspot; (3) time slider 12:00–18:00; (4) top-20 table and hotspot list with download; (5) sensor points (live / inactive) and temperature chart; (6) "Plant a tree" tool.

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The policy officer opens the web link and sees the centre in 3D, with unshaded places in red. They drag the time slider to show *why* a street is unshaded at 15:00, open the hotspot list and click a hotspot to fly there, then click segments for shade, canopy, pedestrian importance and surface class. They check the sensors, place a tree to see the gain, and download the candidates or connect their GIS to the API.

**What are the expected outcomes?**

- **Candidate segments grouped into named hotspots** on important pedestrian routes, marked as pavement or carriageway – direct input for the planting programme.
- A **shareable 3D view** that explains choices to council and entrepreneurs.
- A **validated model** and an **open API and 3D Tiles**, reusable for other neighbourhoods.

## 5. Work plan, risks and fallback

**Status.** A first version of the pipeline, API, 3D Tiles and viewer already runs: early tests were needed to decide on the AOI, the AHN version and the corrections above. The remaining weeks focus on validation, the scenario tool and the presentation.

| Week | Dates | Tasks | Deliverable |
| --- | --- | --- | --- |
| 1 | 17–21 Dec | Validation: LoD1.3 vs real roofs; reference-day robustness; shadows vs UMEP | Validation numbers (part 1) |
| 2 | 22 Dec–4 Jan (holiday, lighter) | Tree check on the aerial photo; sensors on summer hot days; Klimaateffectatlas comparison | Validation table |
| 3 | 5–11 Jan | Scenario tool F7 (OGC API – Processes, "plant a tree") | Scenario tool or precomputed scenarios |
| 4 | 12–18 Jan | Viewer polish; README with API examples; clean rebuild test | Tag `v0.9` |
| 5 | 19–22 Jan | Demo video; slides; presentation 22 Jan | Video, slides |
| 6 | 23–29 Jan | Final answer sheet, AI section | Tag `v1.0`, submission |

| Risk | Fallback |
| --- | --- |
| Shadow algorithm wrong in some situations | Compare with UMEP; if needed, use UMEP shadow rasters in the same pipeline. |
| Few or inactive sensors in the centre (already observed) | Use sensors around the centre and KNMI; present sensors as a plausibility check. |
| Leaf-off AHN under-represents crowns | Crown closing, opaque crowns, aerial-photo check; report as a limitation. |
| 3DBAG outdated or invalid footprints | Correct heights with AHN6; repair geometries before building 3D Tiles. |
| pygeoapi or 3D Tiles fail | Run locally in Docker; fall back to extruded GeoJSON in the viewer. |
| Scenario tool not finished | Show 2–3 precomputed scenarios. |

## References

- Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems*, 59, 25–37.
- Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026a). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems*, 131, 102512. https://doi.org/10.1016/j.compenvurbsys.2026.102512
- Lindberg, F., Grimmond, C. S. B., Gabey, A., et al. (2018). Urban Multi-scale Environmental Predictor (UMEP): An integrated tool for city-based climate services. *Environmental Modelling & Software*, 99, 70–87.
- Ratti, C., & Richens, P. (2004). Raster analysis of urban form. *Environment and Planning B: Planning and Design*, 31(2), 297–309.
- Klimaatadaptatie Nederland / Klimaateffectatlas: Gevoelstemperatuurkaart; Schaduw op wandel- en fietspaden. https://www.klimaateffectatlas.nl
- Data and services: 3DBAG https://3dbag.nl · AHN https://www.ahn.nl · PDOK BGT OGC API https://api.pdok.nl/lv/bgt/ogc/v1 · RIVM Samen Meten API https://api-samenmeten.rivm.nl/v1.0 · KNMI hourly data https://www.knmi.nl/nederland-nu/klimatologie/uurgegevens
