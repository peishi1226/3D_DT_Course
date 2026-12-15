-- CC: canopy cover in a 10 m buffer around the segment (%)
ALTER TABLE segments ADD COLUMN IF NOT EXISTS cc real;
UPDATE segments s SET cc = 100 * COALESCE((
    SELECT ST_Area(ST_Intersection(ST_Union(t.geometry), ST_Buffer(s.geom, 10)))
    FROM trees t WHERE ST_DWithin(t.geometry, s.geom, 10)), 0)
  / ST_Area(ST_Buffer(s.geom, 10));

-- PI (pedestrian importance)
--   pedestrian surfaces: 1.0 within 10 m of an OSM pedestrian street or within 150 m of a stop/station, else 0.5
--   road surfaces:       1.0 only where they overlap an OSM pedestrian street (car-free streets recorded as road), else 0.5
ALTER TABLE segments ADD COLUMN IF NOT EXISTS pi real;
UPDATE segments s SET pi = CASE
  WHEN s.surface = 'pedestrian' AND (
         EXISTS (SELECT 1 FROM osm_pedestrian p WHERE ST_DWithin(p.geometry, s.geom, 10))
      OR EXISTS (SELECT 1 FROM osm_stops b WHERE ST_DWithin(b.geometry, s.geom, 150)))
    THEN 1.0
  WHEN s.surface = 'road' AND
         EXISTS (SELECT 1 FROM osm_pedestrian p WHERE ST_Intersects(p.geometry, s.geom))
    THEN 1.0
  ELSE 0.5 END;

-- Serving table in WGS84 for the web
DROP TABLE IF EXISTS sidewalk_shade;
CREATE TABLE sidewalk_shade AS
SELECT s.seg_id,
       s.surface,
       round(st.s15::numeric, 1)                     AS s15,
       round(st.sh::numeric, 2)                      AS sh,
       round(s.cc::numeric, 1)                       AS cc,
       s.pi,
       round((s.pi * (6 - st.sh) / 6)::numeric, 3)   AS ps,
       -- rank() OVER (ORDER BY s.pi * (6 - st.sh) / 6 DESC, ST_Area(s.geom) DESC)::int AS rank,
       CASE WHEN ST_Area(s.geom) >= 25 THEN
         rank() OVER (PARTITION BY ST_Area(s.geom) >= 25
                      ORDER BY s.pi * (6 - st.sh) / 6 DESC, ST_Area(s.geom) DESC)
       END::int AS rank,
       round(ST_Area(s.geom)::numeric, 1)            AS area_m2,
       ST_Transform(s.geom, 4326)::geometry(Polygon, 4326) AS geom
FROM segments s JOIN shade_stats st USING (seg_id);
ALTER TABLE sidewalk_shade ADD PRIMARY KEY (seg_id);
CREATE INDEX ON sidewalk_shade USING gist (geom);
