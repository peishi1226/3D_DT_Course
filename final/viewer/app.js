const API = 'http://localhost:5000';
// Check the exact template in PDOK's luchtfoto WMTS capabilities if no imagery appears
const PDOK = 'https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_orthoHR/EPSG:3857/{z}/{x}/{y}.jpeg';
const items = (c, q = '&limit=10000') => `${API}/collections/${c}/items?f=json${q}`;

const viewer = new Cesium.Viewer('cesiumContainer', {
  terrainProvider: new Cesium.EllipsoidTerrainProvider(),   // flat ground = 0, heights relative
  baseLayer: new Cesium.ImageryLayer(new Cesium.UrlTemplateImageryProvider({
    url: PDOK, maximumLevel: 19, credit: 'Luchtfoto: PDOK (CC BY 4.0)' })),
  baseLayerPicker: false, geocoder: false, shadows: true,
});
viewer.scene.globe.enableLighting = true;
viewer.shadowMap.maximumDistance = 3000;
window.viewer = viewer;   // usable in the browser console, e.g. viewer.flyTo(viewer.entities)

// F5 - time slider: 21 July 12:00-18:00 CEST = 10:00-16:00 UTC
const start = Cesium.JulianDate.fromIso8601('2026-07-21T10:00:00Z');
const stop  = Cesium.JulianDate.fromIso8601('2026-07-21T16:00:00Z');
Object.assign(viewer.clock, { startTime: start, stopTime: stop,
  currentTime: Cesium.JulianDate.fromIso8601('2026-07-21T13:00:00Z'),   // 15:00 CEST
  clockRange: Cesium.ClockRange.CLAMPED, multiplier: 600, shouldAnimate: false });
viewer.timeline.zoomTo(start, stop);

// F2 + F3 - segments coloured by shade-hours, pop-up with indicators
const shColour = sh => Cesium.Color.fromCssColorString(
  sh < 1 ? '#d7191c' : sh < 2 ? '#fdae61' : sh < 4 ? '#ffffbf' : sh < 5 ? '#abd9e9' : '#2c7bb6');
const segs = await Cesium.GeoJsonDataSource.load(items('sidewalk_shade'), { clampToGround: true });
for (const e of segs.entities.values) {
  const p = e.properties.getValue(Cesium.JulianDate.now());
  e.polygon.material = shColour(p.sh).withAlpha(0.85);
  e.polygon.outline = false;
  e.name = `Segment ${e.id}` + (p.rank ? ` - rank ${p.rank}` : '');
  e.description = `<table class="cesium-infoBox-defaultTable">
    <tr><th>Surface</th><td>${p.surface}</td></tr>
    <tr><th>Shade at 15:00</th><td>${p.s15} %</td></tr>
    <tr><th>Shade-hours 12-18</th><td>${p.sh} h</td></tr>
    <tr><th>Canopy cover (10 m)</th><td>${p.cc} %</td></tr>
    <tr><th>Pedestrian importance</th><td>${p.pi}</td></tr>
    <tr><th>Priority score</th><td>${p.ps}${p.rank ? ` (rank ${p.rank})` : ''}</td></tr>
    <tr><th>Hotspot</th><td>${p.hotspot_id ?? '-'}</td></tr></table>`;
}
await viewer.dataSources.add(segs);

// 3D buildings from the 3D Tiles tileset (Step 9, stage B)
const tiles = await Cesium.Cesium3DTileset.fromUrl('tiles/buildings/tileset.json');
tiles.shadows = Cesium.ShadowMode.ENABLED;
tiles.style = new Cesium.Cesium3DTileStyle({ color: "color('whitesmoke')" });
viewer.scene.primitives.add(tiles);

// Tree crowns
const trees = await Cesium.GeoJsonDataSource.load(items('trees'));
for (const e of trees.entities.values) {
  const h = e.properties.h.getValue();
  Object.assign(e.polygon, { height: 0.4 * h, extrudedHeight: h,     // crown from ~40 % of height
    material: Cesium.Color.FORESTGREEN.withAlpha(0.9), outline: false, shadows: Cesium.ShadowMode.ENABLED });
}
await viewer.dataSources.add(trees);

// Hotspots (Step 7c): groups of candidate cells
const hot = await Cesium.GeoJsonDataSource.load(items('hotspots'), { clampToGround: true });
for (const e of hot.entities.values) {
  const p = e.properties.getValue(Cesium.JulianDate.now());
  e.polygon.material = Cesium.Color.RED.withAlpha(0.15);
  e.polygon.outline = false;
  e.name = `Hotspot ${p.hotspot_id}: ${p.name}`;
  e.description = `${p.area_m2} m² in ${p.n_cells} cells, mean shade ${p.sh_mean} h (12-18), ${p.road_pct}% road`;
}
await viewer.dataSources.add(hot);
viewer.flyTo(segs);

// F4 - top-20 table + CSV download (ranked segments only)
document.getElementById('csv').href = `${API}/collections/sidewalk_shade/items?f=csv&limit=20&sortby=rank`;
const top = await (await fetch(items('sidewalk_shade', '&limit=20&sortby=rank'))).json();
const table = document.getElementById('rank');
table.innerHTML = '<tr><th>#</th><th>Segment</th><th>Shade-h</th><th>PS</th></tr>';
for (const f of top.features) {
  const row = table.insertRow();
  row.innerHTML = `<td>${f.properties.rank}</td><td>${f.id}</td><td>${f.properties.sh}</td><td>${f.properties.ps}</td>`;
  row.onclick = () => {
    const ent = segs.entities.values.find(e => String(e.id) === String(f.id));
    viewer.selectedEntity = ent; viewer.flyTo(ent);
  };
}

// Hotspot list, largest first (only hotspots of at least 100 m²)
const hs = await (await fetch(items('hotspots', '&sortby=hotspot_id'))).json();
const htable = document.createElement('table');
htable.innerHTML = '<tr><th>#</th><th>Hotspot</th><th>m²</th><th>Shade-h</th></tr>';
for (const f of hs.features.filter(f => f.properties.area_m2 >= 100)) {
  const row = htable.insertRow();
  row.innerHTML = `<td>${f.properties.hotspot_id}</td><td style="text-align:left">${f.properties.name.replace(', Enschede', '')}</td>` +
                  `<td>${f.properties.area_m2}</td><td>${f.properties.sh_mean}</td>`;
  row.style.cursor = 'pointer';
  row.onclick = () => {
    const ent = hot.entities.values.find(e => String(e.id) === String(f.id));
    viewer.selectedEntity = ent; viewer.flyTo(ent);
  };
}
const h3 = document.createElement('h3'); h3.textContent = 'Hotspots (≥ 100 m²)';
table.after(h3, htable);

// F6 - street temperature sensors
// (harvested from RIVM Samen Meten by scripts/09_sensors.py and served by our own pygeoapi,
//  because the RIVM API does not allow direct browser access - CORS)
const sens = await (await fetch(items('sensors'))).json();
const chart = new Chart(document.getElementById('tchart'),
  { type: 'line', data: { labels: [], datasets: [{ label: '°C', data: [] }] } });
for (const f of sens.features) {
  const p = f.properties;
  const [lon, lat] = f.geometry.coordinates;
  const live = p.status === 'live';
  const ent = viewer.entities.add({
    name: `Sensor ${p.name}`,
    position: Cesium.Cartesian3.fromDegrees(lon, lat, 3),
    point: { pixelSize: 10, color: live ? Cesium.Color.ORANGE : Cesium.Color.GRAY,
             disableDepthTestDistance: Number.POSITIVE_INFINITY },
    label: { text: live ? `${Number(p.latest).toFixed(1)} °C` : 'inactive',
             font: '13px sans-serif', pixelOffset: new Cesium.Cartesian2(0, -18),
             disableDepthTestDistance: Number.POSITIVE_INFINITY },
    description: `${live ? 'Latest' : 'Last reading'}: ${p.latest} °C at ${p.latest_time}`,
  });
  ent.obs = JSON.parse(p.obs);
}
viewer.selectedEntityChanged.addEventListener(e => {
  if (!e || !e.obs) return;
  chart.data.labels = e.obs.map(o => o[0].slice(5, 16).replace('T', ' '));
  chart.data.datasets[0].data = e.obs.map(o => o[1]);
  chart.update();
});