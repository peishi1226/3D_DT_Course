-- Hotspots: groups of neighbouring candidate cells (PS >= 0.9) that form one place
DROP TABLE IF EXISTS hotspots;
CREATE TABLE hotspots AS
WITH cand AS (
  SELECT s.seg_id, s.geom AS geom_rd, w.sh, w.s15, w.surface, ST_Area(s.geom) AS a
  FROM segments s JOIN sidewalk_shade w USING (seg_id)
  WHERE w.ps >= 0.9                                   -- candidate threshold
),
cl AS (                                               -- cells within 5 m of each other form one cluster
    SELECT *, ST_ClusterDBSCAN(geom_rd, eps := 25, minpoints := 1) OVER () AS cid FROM cand
),
agg AS (
  SELECT cid,
         count(*)                                                        AS n_cells,
         round(sum(a)::numeric)                                          AS area_m2,
         round((sum(sh * a) / sum(a))::numeric, 2)                       AS sh_mean,
         round((sum(s15 * a) / sum(a))::numeric, 1)                      AS s15_mean,
         round((100 * sum(CASE WHEN surface = 'road' THEN a ELSE 0 END) / sum(a))::numeric) AS road_pct,
         string_agg(seg_id::text, ',' ORDER BY seg_id)                   AS seg_ids,
         ST_Union(geom_rd)                                               AS geom_rd
  FROM cl GROUP BY cid
)
SELECT row_number() OVER (ORDER BY area_m2 DESC)::int AS hotspot_id,
       NULL::text AS name,
       n_cells, area_m2, sh_mean, s15_mean, road_pct, seg_ids,
       ST_Transform(ST_Multi(geom_rd), 4326)::geometry(MultiPolygon, 4326) AS geom
FROM agg;
ALTER TABLE hotspots ADD PRIMARY KEY (hotspot_id);
CREATE INDEX ON hotspots USING gist (geom);

-- link every candidate cell to its hotspot
ALTER TABLE sidewalk_shade ADD COLUMN IF NOT EXISTS hotspot_id int;
UPDATE sidewalk_shade w SET hotspot_id = h.hotspot_id
FROM hotspots h
WHERE w.seg_id::text = ANY (string_to_array(h.seg_ids, ','));