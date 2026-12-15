# Exercises – Answer Sheet

### LIST OF EXERCISES

**Student name:** Pei Shi Tan
**Date:** _16 December 2026_

The exercises count for 5% of the final grade (results 2% + reflection 3%). Completing the other track as well gives a bonus of +2%.

## How to fill in this sheet

1. Choose **one** track and tick it below.
2. For each exercise in your track, give:
   - **Result:** one or two screenshots, an output file or a link that shows the exercise works.
   - **Reflection:** about half a page that answers the three questions.
3. Put your screenshots and output files in [`figures/track-a/`](figures/track-a/) or [`figures/track-b/`](figures/track-b/) and link or embed them with relative paths, e.g. `![Exercise 1](figures/track-a/ex1_result.png)`.
4. For the bonus, also fill in the section of the other track. Delete the section of a track you did not do.

## Chosen track

- [ ] **Track A – no programming:** the 5 initial exercises
- [ ] **Track B – advanced (programming needed):** cross-domain digital twin and sensor data integration
- [x] **Bonus:** I completed both tracks

---

## Track A – no programming

### Exercise A1: _Visualizing existing data from AHN and 3DBAG_

**Result**

<img src="figures/track-a/a1_result1.png" alt="Description" width="50%">

![Exercise A1 result](figures/track-a/a1_result2.png)

_Optional: link to an output file or online result._

**Reflection**

- **What did you do?**
  _Introduction to different data source like AHN and 3DBAG and new software, like TerreSculptor and Blender. After getting the AHN GeoTiff file (which contains original elevation of a larger area, 5x6.25km) of the AOI, I imported it to TerreSculptor to adjust the dimensions and crop to the AOI - the campus. After that, I downloaded the building data for area of campus from 3DBAG in .OBJ format. This file is then imported to Blender software for combination (as there are 2 OBJ files to cover the campus area). Now, I have a post-processing terrain and building data for the AOI._
- **What did you struggle with, and how did you solve it?**
  _The tutorial is very clear and easy to follow. However, I find abit difficult to understand the rationale of some values changed suggested in the tutorial especially for those in Step 4. I asked ChatGPT to explain further. For example, TerreSculptor seems like acts differently on the coordinate axes from what I usually known, which it treats Y-axis as vertical dimension instead of Z-axis. Furthermore, this tutorial able to guide me to explore the data deeply, instead of just guiding me on what to click. From here, I could understand more the importance to take note on the pixel size (0.5x0.5m), pixel dimensions (10,000 x 12,500) and map sheet size (5.6.25km) and how to adjust in TerreSculptor. However, I still do not sure why the terrain needs to further scaled to 2m.._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _Although I will not use TerreSculptor or Blender in my final digital twin, this exercise helped me understand the relationship between terrain resolution, spatial extent, elevation and 3D building geometry. This knowledge is directly relevant to integrating AHN and 3DBAG for shadow simulation in my final project._

### Exercise A2: _Making a 2D building plot in QGIS and exporting it to Blender_

**Result**

![Exercise A2 result](figures/track-a/a2_result1.png)
![Exercise A2 result](figures/track-a/a2_result2.png)

_Optional: link to an output file or online result._

**Reflection**

- **What did you do?**
  _Another software-QGIS is used here. As I already have one on my laptop, no installation is needed here. On QGIS, I imported OSM as basemap and created a new building one a location in the campus as per instructed in the tutorial. A polygon is created and assigned with RD New coordinate system. With the reference to Carré building, another polygon as water were added in the middle of the previous polygon (building) by using the Buffer tool. The Building layer was the cut out by overlay with new water polygon (buffered layer) using Difference tool. Using Editing tool on Water layer to connect it to the nearby water network. Both Water and Building layers are then exported to shapefiles to be imported in Blender. As the Water layer has 2 polygons that might have unconnected vertices, merge in Blender is needed using "By Distance" option. As the building and water layers still within the same mesh and water should no be part of the building, the water surface was removed from the building mesh and only preserving the edges. Now, the building layer only has edges, hence, I connected the outer and inner ring to form 6 faces. Finally, I used Knife project tool to cut the Building polygon to build new edges where water could pass through the building. OSM basemap screenshot that exported from QGIS had been imported to Blender and aligned with the building and water layers accordingly. ._
- **What did you struggle with, and how did you solve it?**
  _The only part I struggled abit is just the Knife Project part, as I am confused on what is expected later. But, I think, as long as there are edges on the Building layers that connected the water layer from inside the building to outside, it should be the correct one._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _I will not directly reuse the Blender workflow, but this exercise improved my understanding of polygon topology, geometry editing and spatial alignment when transferring data between GIS and 3D environments. These concepts are useful for preparing valid building and pedestrian geometries in my digital twin._

### Exercise A3: _Creating a 3D building in Blender_

**Result**

![Exercise A3 result](figures/track-a/a3_result1.png)

_Optional: link to an output file or online result._

**Reflection**

- **What did you do?**
  _I tried several modelling tools in Blender as per Tutorial, including Subdivide, Loop cuts, Inset, extrude and bevel. I also followed the tutorial on how to create new material and assigned it to the faces. After that, I applied what I learnt onto the new building that I built from the last section. First, I add height to the original 2D new building to transform it to a 3D buildings with 4 floors for 4m each. By following the tutorial, I also extrude certain parts of the model to create some parts of building that are higher than others. I removed bottom floor  that need water to pass through using Extrude tool with "Dissolve Orthogonal Edges" option enabled. Then, I delted some unecesssary faces and merged the double vertices. Then, I created and assgined the materials, includes wall, frame, glass, steel. Then, I added the entrance with new cube meshes._
- **What did you struggle with, and how did you solve it?**
  _I abit struggled with the created the "windows" and the entrance. For the windows part, I did not know how to left the left and right space for the big windows as if I subdivided, the space will be divided into same size. I asked ChatGPT and it suggested to use knife tool to cut by myself. Futhermore, I am having difficulty to build the entrance and put the elemnts together, it always having offset regardless from XYZ direction. I am not sure whether tehre are better way, but I tried to adjusted them for a long time and just make them look attached to each others.._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _This exercise helped me understand the effort required to create detailed 3D building models. For my digital twin, building footprints and heights are more important than façade details because the main objective is ground-level shade analysis. Therefore, I will use existing LoD1.3 building data rather than manually constructing detailed models in Blender._

### Exercise A4: _**Creating a 3D road network from OSM data**_

**Result**

![Exercise A4 result](figures/track-a/a4_result1.png)
![Exercise A4 result](figures/track-a/a4_result2.png)

_Optional: link to an output file or online result._

**Reflection**

- **What did you do?**
  _In this exercise, I created a 3D road network from OSM data. First, I drew a polygon boundary to cover the campus area. After installing the QuickOSM plugin, using it to extract the OSM data to vector files within the polygon boundary. As we only interest on road network, field calculator was applied to extract only "bicycle_parking" and "parking" from the landuse (polygon) layer from OSM extracted. As the converted OSM lines extracted all the lines that "intersect" the polygon boundary, so some lines extended out of the polygon, hence, clipping was done so the line could clip within the boundary. Then, removed some fields to export to shapefile so it could accomodate with the new format. After that, applied buffer to different road networks and exported to new shapefile to be imported to Blender. In Blender, using extrude to convert the 2D road netowrk to 3D. Then, applied Smart UV Project and Recalculate Outside and export to FBX file for next step. ._
- **What did you struggle with, and how did you solve it?**
  _The exported OSM road network line layer has very messy attributes. It is hard to screen them and to define what to preserve and to aggregate them to useful information. I used ChatGPT to help me on this. As only 14 attribuets provided with the width values, the rest of the road assigned with buffer distance half of the total road width. Then, the result was then further classified to 6 different class for 3D modelling._

### Road Network Classification and Buffer Distances
| Road type | Features | Road width (m) | Buffer distance (m) |
|---|---:|---:|---:|
| Primary | 21 | 3.25–13.00 | 1.625–6.50 |
| Primary link | 1 | 3.50 | 1.75 |
| Tertiary | 7 | 6.50 | 3.25 |
| Residential | 43 | 3.50–6.00 | 1.75–3.00 |
| Unclassified | 63 | 3.50–5.00 | 1.75–2.50 |
| Living street | 3 | 4.50 | 2.25 |
| Service | 174 | 2.50–5.00 | 1.25–2.50 |
| Busway | 5 | 3.50–6.50 | 1.75–3.25 |
| Cycleway | 70 | 1.50–3.00 | 0.75–1.50 |
| Footway | 161 | 1.80–3.00 | 0.90–1.50 |
| Pedestrian | 35 | 3.00 | 1.50 |
| Path | 243 | 1.00–1.50 | 0.50–0.75 |
| Track | 30 | 3.00 | 1.50 |
| Steps | 27 | 2.00 | 1.00 |
| **Total** | **883** | — | — |	

### Road Network Classification for 3D Modelling
| Suggested layer | Highway values | Features |
|---|---|---:|
| MotorRoad | `primary`, `primary_link`, `tertiary`, `residential`, `unclassified`, `living_street`, `busway` | 143 |
| ServiceRoad | `service` | 174 |
| Cycleway | `cycleway` | 70 |
| Walkway | `footway`, `pedestrian`, `path` | 439 |
| Track | `track` | 30 |
| Stairs | `steps` | 27 |
| **Total** | | **883** |


- **How useful is it for your own digital twin? Will you use it in your final?**
  _This exercise is relevant to my digital twin because it introduced me to OSM road classification and the limitations of incomplete road attributes. Although I will use BGT polygons instead of buffered OSM lines for shade calculations, OSM pedestrian streets and transport stops will support my pedestrian-importance indicator. The exercise also highlighted the uncertainty introduced by assumed road widths.._

### Exercise A5: _Using Twinmotion to Visualise Data_

**Result**

![Exercise A5 result](figures/track-a/a5_result1.png)

_Optional: link to an output file or online result._

**Reflection**

- **What did you do?**
  _I downloaded and installed Twinmotion. Imported landscape, road network model, existing buildings and new building into Twinmotion. Tried to fix the position and scale of each of the elements. Applied some materials to road, existing buildings and also the glass of windows for the new buildings. Added some objects like trees, humans, bicycle sign around the new buildings. Set the scene to be added to the video and exported it out._
- **What did you struggle with, and how did you solve it?**
  _I think my computer CPU/GPU is limited, the software crashed several times while working on it. I tried to close most of the software that running and only have the Twinmotion opened and it is abit smoother, and I could not set high resolution while working on it.._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _Twinmotion demonstrated how realistic visualisation can improve communication with non-technical users. However, the exercise also highlighted hardware and performance limitations. For my digital twin, I prefer CesiumJS because it supports interactive web-based exploration, geospatial services and analytical indicators rather than focusing primarily on photorealistic rendering._

---

## Track B – advanced

### Exercise B1: Cross-domain digital twin

**Result**

![Exercise B1 result](figures/track-b/08b/08_3D_view.png)
![Exercise B1 result](figures/track-b/08b/08_Layout.png)

_Optional: [midterm/figures/track-b/08b](https://github.com/peishi1226/3D_DT_Course/tree/da8e268ee0c144953db28470d2ed67310e140488/midterm/figures/track-b/08b)._

**Reflection**

- **What did you do?**
  _I built a small digital twin of Twekkelerveld (Enschede) from open data only, using Python scripts and QGIS. I defined the neighbourhood from the CBS register, joined BAG buildings with 3D BAG heights on pand_id (87.5% matched), estimated building gas and electricity demand and rooftop PV generation potential, derived an 8.5% tree canopy from AHN laser data, and computed distances to bus stops and charging points from OpenStreetMap. Finally, I combined everything into one building table with a provenance class for every column, an opportunity score, a print layout and a 3D view. As an extra, I compared straight-line and network walking distances to bus stops with OSMnx.._
- **What did you struggle with, and how did you solve it?**
  _My first walking-distance run gave detours of up to 20×. Checking the OSM map showed that OSMnx's "walk" network leaves out shared foot/cycle paths. With all paths included, the worst detour dropped to about 6× and the buildings outside 400 m fell from 214 to 50. This taught me that a network distance is only as good as the OSM tagging behind it.._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _This exercise is highly relevant to my digital twin because both projects integrate multiple open datasets to derive spatial indicators for decision-making. I will reuse the scripted data-processing approach, integration of AHN and 3DBAG, OSM analysis and indicator aggregation. The exercise also highlighted the importance of documenting data provenance, assumptions and uncertainty, particularly when combining measured and modelled information into a priority score._

### Exercise B2: Sensor data integration

**Result**

![Exercise B2 result](figures/track-b/09_result.png)
![Exercise B2 result](figures/track-b/09_resultb.png)

_Optional: link to your code, an output file or an online result._

**Reflection**

- **What did you do?**
  _I built a small sensor-driven digital twin of a measurement location in Enschede. First I set up a project folder with an isolated Python virtual environment (.venv) and installed FastAPI, Uvicorn and HTTPX. Then I explored the RIVM Samen Meten API, which follows the OGC SensorThings model. I learned how a Thing (the measurement box SMC_19460, ID 12324) relates to its Datastreams (temperature, ID 55965) and its Observations (individual timestamped readings). I used query parameters such as $expand, $top and $orderby to get the latest reading. I built a FastAPI backend that fetches the newest observation and serves it through an /api/twin endpoint, plus a web dashboard with a Leaflet map that refreshes the data. Finally, I connected the same app to a different sensor (OHN_tw-5004, Thing 12337, Datastream 56014) by changing only config.json.._
- **What did you struggle with, and how did you solve it?**
  _Although the instructions were clear, I needed additional time to understand the relationships between Things, Datastreams and Observations, as well as how API query parameters retrieve specific measurements. Exploring the API responses and changing the configuration to connect another sensor helped me understand how the backend and dashboard interact._
- **How useful is it for your own digital twin? Will you use it in your final?**
  _Very useful. I will use it in my final. ShadeTwin Enschede has a live temperature layer that compares measured street temperatures with modelled shade. It uses the same RIVM SensorThings API from this exercise. I'll reuse the approach of choosing sensors through a config file and flagging readings that are out of date. One limitation: these are outdoor air-temperature sensors, so the comparison is a plausibility check, not a strict validation of shade on the sidewalk._
