# Midterm Assignment – Answer Sheet

**Student name:** _your name_
**Date:** 16 December 2026

**Working title:** *ShadeTwin Enschede – a digital twin of sidewalk shade for heat-resilient street planning*
**Version:** code-based (Python, PostGIS, pygeoapi, CesiumJS)

## Preparation: existing Digital Twins

### Example 1: 3DBAG viewer

**Link for access:** https://3dbag.nl

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Open, up-to-date 3D models of all Dutch buildings, generated automatically from BAG footprints and AHN point clouds. |
| What questions can it answer? | How tall is a building, what is its roof shape and volume, and where can I download it. |
| What is positive? | Open (CC BY 4.0), national, several LoDs (1.2, 1.3, 2.2) per building, quality-checked, offered as files and web services. |
| What would you have done differently? | It is a 3D *model*, not a *twin*: no dynamic data, no user question, and no trees or street space – which matter for shade. |
| Who are the target audience and stakeholders? | GIS professionals, researchers, municipalities, consultants, developers. |
| How are outcomes measured? | Data-quality indicators (validity, completeness, height accuracy) in the 3DBAG quality dashboard. |

### Example 2: Klimaateffectatlas – heat maps

**Link for access:** https://www.klimaateffectatlas.nl

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Help municipalities run climate stress tests, including heat stress. |
| What questions can it answer? | Where felt temperature (PET) is high on a hot afternoon, what share of each walking/cycling path is shaded, how far the nearest cool place is. |
| What is positive? | National coverage and a standard method (PET, 12:00–18:00, hot day), so municipalities can compare; clear story maps. |
| What would you have done differently? | It is 2D and static, the national shade map tends to over-estimate shade (the atlas itself advises local analysis), and it cannot test "what if we plant a tree here?". |
| Who are the target audience and stakeholders? | Municipal climate-adaptation officers, water boards, provinces, consultants. |
| How are outcomes measured? | Stress-test indicators (PET classes, % shade, distance to coolness) used in municipal risk dialogues. |

**Lesson:** 3DBAG gives open 3D buildings, the atlas gives a tested indicator framework. My twin combines both at street level, adds trees and live sensors, and lets the user test planting scenarios.

## 1. Decision Making

### 1.1 Your study case

**Study case:** Enschede city centre inside the inner ring road (Oude Markt, Van Heekplein, Langestraat, Stationsplein), about 1 km².

**Why this area?** It is Enschede's busiest pedestrian area (shops, market, station), so heat affects many people, including elderly visitors and people waiting for buses. It mixes narrow, naturally shaded historic streets with large paved squares with almost no shade, which makes the analysis meaningful. All data is open, and 1 km² can be processed at 0.5 m resolution on a laptop within nine weeks.

**What is your Digital Twin goal?**

Help the municipality of Enschede decide **where to add street trees or shade structures first** in the centre, by showing how much shade each sidewalk gets on hot afternoons, how this relates to measured temperatures, and how a proposed tree would change it.

**What questions can your Digital Twin answer?**

- Which sidewalk segments get the **least shade between 12:00 and 18:00** on a hot summer day?
- Which of these lie on **busy pedestrian routes** and should be prioritised?
- **What if** we plant a tree at location X – how many shade-hours does the segment gain?
- Do **measured street temperatures** agree with where the model sees hot, unshaded places?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy | Domain knowledge |
| --- | --- | --- | --- | --- | --- |
| **Climate adaptation team, Gemeente Enschede (primary user)** | Policy officers preparing the heat plan and tree-planting programme | A defensible, ranked list of streets to green first | Street-level shade indicators, ranking, scenarios, export | Medium – use viewers, not analysts | High |
| Green maintenance (Stadsbeheer) | Plant and maintain trees | Proposals that are physically feasible | Proposed locations shown with existing trees and street layout | Medium | High (trees) |
| City-centre entrepreneurs | Shop and terrace owners | A comfortable centre that attracts visitors, no lost terrace space | Simple 3D view of planned changes | Low | Low–medium |
| Residents and visitors | People walking in the centre on hot days | Shaded routes and places to rest | Simple, understandable map | Low | Low |

**Summary of the user requirements: what are the expected outcomes and measurements?**

The climate team wants to **see, per sidewalk segment, how unshaded it is on a typical hot afternoon and how important it is for pedestrians**. They expect a **ranked priority list** for the planting programme, a **3D view** that convinces colleagues, councillors and entrepreneurs, a quick way to **test a proposal**, and a **comparison with measured temperatures** so they can trust the model.

**How will you measure these outcomes?**

Indicators are derived backwards from the question (Cárdenas-León et al., 2026a): question → decision → indicator → data. The 12:00–18:00 window follows the national heat-map method.

| Indicator name | Description | Unit of measurement | Frequency |
| --- | --- | --- | --- |
| Shaded sidewalk at 15:00 (S15) | Share of segment area in shade at 15:00 on the reference hot day (21 July), 3D shadow analysis | % of area | Yearly (new 3DBAG/AHN) and per scenario |
| Shade-hours (SH) | Hours of shade per segment, 12:00–18:00, sampled every 30 min | hours (0–6) | As S15 |
| Canopy cover (CC) | Tree canopy share in a 10 m buffer around the segment (AHN) | % of buffer | Yearly |
| Pedestrian importance (PI) | 1.0 = pedestrian zone or route to station/bus stop, 0.5 = other | weight | Once; revised if street plan changes |
| Priority score (PS) | PI × (6 − SH)/6; top 20 = planting candidates | 0–1 and rank | Each recomputation |
| Street temperature (T) | Air temperature from citizen sensors vs KNMI Twenthe | °C | Hourly (live) |
| Scenario gain (ΔSH) | Extra shade-hours after adding a proposed tree | hours | On demand |

**Functionalities (traceable to the needs above).**

| # | Functionality | Need / indicator | Priority |
| --- | --- | --- | --- |
| F1 | Compute shade per sidewalk segment, 12:00–18:00 | S15, SH | Must |
| F2 | 3D buildings + trees, segments coloured by shade-hours | Convincing evidence | Must |
| F3 | Click segment → pop-up with indicators and rank | Defensible list | Must |
| F4 | Top-20 ranking table, download CSV/GeoJSON | Planting programme input | Must |
| F5 | Time slider moving sun and shadows | Explain *why* a street is unshaded | Should |
| F6 | Live sensor temperature layer and chart | Trust in the model | Should |
| F7 | Place a tree → ΔSH for nearby segments | Test a proposal | Could |
| F8 | Results as open OGC API for other systems and AI agents | Reuse by other teams | Must |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose | Available? | Licence | Source | Access | Share on GitHub? |
| --- | --- | --- | --- | --- | --- | --- |
| 3DBAG buildings (LoD1.3, LoD2.2) | Shadow obstacles; 3D context | Yes | Open, CC BY 4.0 | https://3dbag.nl | CityJSON/GeoPackage tiles or 3DBAG API | Yes (AOI subset, attribution) |
| AHN point cloud, DSM/DTM 0.5 m | Trees, ground height | Yes | Open (public domain/CC0) | https://www.ahn.nl | Download tiles | Derived tree layer only (size); link raw data |
| BGT wegdeel ("voetpad", "voetgangersgebied"), begroeid terreindeel | Sidewalk segments; green areas | Yes | Open, CC0 1.0 | https://api.pdok.nl/lv/bgt/ogc/v1 | OGC API – Features (bbox) | Yes |
| PDOK aerial photo (8 cm RGB) | Tree check; basemap | Yes | Open, CC BY 4.0 | PDOK WMTS | Streamed | Not needed |
| OpenStreetMap (bus stops, station, pedestrian streets) | Pedestrian importance | Yes | Open, ODbL | openstreetmap.org | Overpass API | Yes (ODbL attribution) |
| RIVM Samen Meten citizen sensors | Measured temperature | Partly (sensor density) | Open | https://api-samenmeten.rivm.nl/v1.0 | OGC SensorThings API, live | Queried live; summaries yes |
| KNMI hourly data, station Twenthe | Reference temperature; choose hot day | Yes | Open (CC BY 4.0) | dataplatform.knmi.nl | Download | Yes (attribution) |
| Klimaateffectatlas shade/PET map | Validation | Yes | Open service (check terms) | klimaateffectatlas.nl | WMS, comparison only | No |
| Municipal tree register Enschede | Exact trees | Unclear – not found as open data | Unknown | Gemeente Enschede | Request; **fallback: AHN trees** | Only if allowed |

**IP note.** All core data is open, so code and derived results can be public. Large raw AHN tiles are linked in `final/data/README.md` instead of uploaded. Any restricted data will be described, not uploaded.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

**BGT sidewalks** are the analysis units – every indicator is attached to a segment. **3DBAG buildings + AHN trees** form the obstacle model; keeping trees as a separate layer makes it possible to insert a *new* tree for scenarios. **Sun position + obstacle model** give shadow rasters, which are overlaid with segments. **OSM** gives pedestrian importance, combined with shade into the priority score. **Sensors** are joined to the nearest segment to compare measured temperature with modelled shade.

### 3.2 How can you process the data?

1. Clip to AOI, reproject to RD New (EPSG:28992), load into PostGIS.
2. Select BGT sidewalks; split into ~25 m segments.
3. Trees: nDSM = DSM − DTM, minus building footprints, height > 2.5 m → canopy polygons with height.
4. Model DSM (0.5 m) = DTM + LoD1.3 building heights + tree canopies.
5. Shadows for 21 July, 12:00–18:00 every 30 min: sun position with pvlib, ray-casting on the DSM (UMEP as cross-check).
6. Zonal statistics per segment → S15, SH, CC; join PI; compute PS and rank.
7. Publish with pygeoapi; convert buildings/trees to 3D Tiles; the viewer reads live SensorThings data.
8. Validate against sensor temperatures and the Klimaateffectatlas shade map.

### 3.3 Flowchart

```mermaid
flowchart TD
    subgraph IN[Input data]
      A1[BGT sidewalks<br/>PDOK OGC API]
      A2[3DBAG buildings<br/>CityJSON]
      A3[AHN point cloud / DSM / DTM]
      A4[OSM bus stops,<br/>pedestrian streets]
      A5[Samen Meten sensors<br/>SensorThings API]
    end
    A1 --> B1[Clip to AOI, EPSG:28992,<br/>load into PostGIS]
    A2 --> B1
    A3 --> B1
    A4 --> B1
    B1 --> C1[Split sidewalks<br/>into 25 m segments]
    B1 --> C2[Extract trees from AHN<br/>nDSM > 2.5 m]
    B1 --> C3[Rasterise LoD1.3 buildings]
    C2 --> D1[Model DSM 0.5 m]
    C3 --> D1
    D1 --> E1[Shadow casting<br/>21 July, 12:00–18:00, every 30 min]
    E1 --> F1[Zonal stats per segment:<br/>S15, SH, CC]
    C1 --> F1
    F1 --> G1[Priority score + rank]
    G1 --> H1[(PostGIS results)]
    H1 --> I1[pygeoapi<br/>OGC API – Features]
    A2 --> I2[3D Tiles<br/>buildings + trees]
    C2 --> I2
    I1 --> J1[CesiumJS web viewer]
    I2 --> J1
    A5 --> J1
    J1 --> K1{Validation:<br/>sensor T and<br/>Klimaateffectatlas}
    K1 -->|large differences| E1
```

### 3.4 Methods and tools

| Step | Method | Tool | Why this choice? |
| --- | --- | --- | --- |
| Storage | Spatial database | PostgreSQL/PostGIS | All layers in one place, spatial SQL, directly readable by pygeoapi. Alternative GeoPackage: simpler, but cannot back a service. |
| Download | OGC API bbox queries | Python (requests, OWSLib, cjio) | Reproducible scripts instead of manual downloads. |
| Trees | nDSM threshold | PDAL, rasterio, numpy | No open tree register for Enschede. |
| Shadows | Sun position + DSM ray-casting | pvlib, numpy (UMEP cross-check) | 2.5D is enough for shade on the ground and fast at 0.5 m. Alternative: full 3D ray-tracing (Blender) – handles overhangs but far slower, not needed here. |
| Indicators | Zonal stats, SQL | PostGIS | Results stay linked to segments and can be served. |
| Provided service | OGC API – Features | pygeoapi | Open OGC standard, JSON + OpenAPI, easy for dashboards and AI agents. Alternative GeoServer WFS: mature but heavier and XML-based. |
| 3D streaming | 3D Tiles | py3dtiles / pg2b3dm | Efficient browser streaming, open standard. |
| Interface | Web 3D globe | CesiumJS | Open source; 3D Tiles, GeoJSON, sun lighting and shadows. Alternative ArcGIS Online: quicker, but proprietary. |

### 3.5 Architecture design

```mermaid
flowchart LR
    subgraph S[Data sources – services CONSUMED]
      P1[PDOK BGT<br/>OGC API – Features]
      P2[PDOK aerial photo<br/>WMTS]
      P3[3DBAG<br/>CityJSON / API]
      P4[AHN tiles<br/>download]
      P5[RIVM Samen Meten<br/>OGC SensorThings API]
      P6[OSM Overpass API]
    end
    subgraph ST[Storage]
      DB[(PostgreSQL / PostGIS)]
      FS[Static files<br/>3D Tiles, rasters]
    end
    subgraph PR[Processing – Python]
      PY1[ETL scripts]
      PY2[Tree extraction]
      PY3[Shadow + indicators]
    end
    subgraph SV[Services PROVIDED]
      OA[pygeoapi<br/>OGC API – Features<br/>/collections/sidewalk_shade]
      TT[3D Tiles tileset<br/>buildings + trees]
    end
    subgraph UI[User interface]
      CE[CesiumJS web app<br/>pop-ups, time slider,<br/>ranking, sensor chart]
    end
    P1 --> PY1
    P3 --> PY1
    P4 --> PY2
    P6 --> PY1
    PY1 --> DB
    PY2 --> DB
    DB --> PY3 --> DB
    PY2 --> FS
    P3 --> FS
    DB --> OA
    FS --> TT
    OA --> CE
    TT --> CE
    P2 --> CE
    P5 --> CE
    OA -. JSON / OpenAPI .-> EXT[Other systems:<br/>dashboards, QGIS, AI agents]
```

**Consumed:** PDOK BGT (OGC API – Features), PDOK aerial photo (WMTS), 3DBAG, RIVM Samen Meten (OGC SensorThings API), OSM Overpass.
**Provided:** (1) **OGC API – Features** (pygeoapi), collection `sidewalk_shade` with all indicators per segment, filterable by bbox and attributes; (2) a **3D Tiles** tileset of buildings and trees.

**Why this architecture?** Heavy processing runs once in Python; serving is light (database + standard APIs + browser). Results are published as an open API rather than locked in a viewer, so the municipality's GIS, a dashboard or an AI agent can reuse them. **Alternative:** one ArcGIS Online web scene with uploaded layers – faster and serverless, but the analysis would not be reproducible as code, results would depend on one vendor, and live SensorThings data needs extra tools. For a municipal decision, reproducibility and open reuse matter more, so I accept the extra setup work.

### 3.6 3D representation – which LoD does the user need?

The question is about **shade on the ground**, which depends mainly on **building height and footprint**; roof shape changes shadow length only slightly. Therefore:

- **LoD1.3** (3DBAG, several heights per building) for the analysis: it captures height differences between building parts, which LoD1.2 misses, at much lower cost than LoD2.2.
- **LoD2.2** optionally in the viewer, because people recognise their street better with roofs. I will test on one street whether LoD2.2 changes S15 by more than a few percent; if not, LoD1.3 is confirmed (Biljecki et al., 2016).
- **Trees as simple crowns** (canopy + height): in summer they give most street shade; detailed tree models add nothing here.

LoD3 facades would cost much time without changing the answer.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.svg)

(1) 3D view with segments coloured red (0–1 shade-hours) to blue (5–6); (2) pop-up with indicators; (3) time slider 12:00–18:00; (4) top-20 ranking with download; (5) live temperature chart; (6) "Plant a tree" scenario tool.

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The policy officer opens the web link and sees the centre in 3D, with unshaded squares in red. They drag the time slider to show colleagues *why* a street is unshaded at 15:00, open the ranking, click top segments for details and compare with live temperatures on a hot day. To test a proposal they place a tree and see the gain in shade-hours. They download the top-20 list or connect their own GIS to the OGC API.

**What are the expected outcomes?**

- A **ranked list of 20 sidewalk segments** with the largest shade deficit on important routes – direct input for the planting programme.
- A **shareable 3D view** that explains choices to council and entrepreneurs.
- A **check of the model against measured temperatures**.
- An **open, standard API** so the analysis can be reused for other neighbourhoods.

## 5. Work plan, risks and fallback

| Week | Dates | Tasks | Deliverable |
| --- | --- | --- | --- |
| 1 | 17–21 Dec | PostGIS + repo set-up; download scripts; clip to AOI | `01_download.py`, data README |
| 2 | 22 Dec–4 Jan (holiday, lighter) | Sidewalk segments; tree extraction; check on aerial photo | Tree and segment layers |
| 3 | 5–11 Jan | Model DSM; shadows; S15, SH, CC; LoD1.3 vs LoD2.2 test | Shade results |
| 4 | 12–18 Jan | pygeoapi; 3D Tiles; CesiumJS viewer; sensor layer | Prototype, tag `v0.9` |
| 5 | 19–22 Jan | Validation; demo video; presentation 22 Jan | Video, slides |
| 6 | 23–29 Jan | Scenario tool if time; final documentation; AI section | Tag `v1.0`, submission |

| Risk | Fallback |
| --- | --- |
| Own shadow algorithm too slow or buggy | Produce shadow rasters with UMEP in QGIS; keep the rest of the pipeline. |
| Few temperature sensors in the AOI | Use KNMI Twenthe plus sensors just outside the AOI; report as limitation. |
| Noisy tree extraction | Combine with BGT green areas and manual check on the aerial photo. |
| pygeoapi deployment fails | Run it locally in Docker and document the endpoint and example requests. |
| Scenario tool (F7) not finished | Show 2–3 precomputed scenarios. |

## References

- Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems*, 59, 25–37.
- Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026a). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems*, 131, 102512. https://doi.org/10.1016/j.compenvurbsys.2026.102512
- Klimaatadaptatie Nederland / Klimaateffectatlas: Gevoelstemperatuurkaart; Schaduw op wandel- en fietspaden. https://www.klimaateffectatlas.nl
- 3DBAG: https://3dbag.nl · PDOK BGT OGC API: https://api.pdok.nl/lv/bgt/ogc/v1 · RIVM Samen Meten API: https://api-samenmeten.rivm.nl/v1.0
