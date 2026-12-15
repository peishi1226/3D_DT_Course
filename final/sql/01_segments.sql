DROP TABLE IF EXISTS segments;
CREATE TABLE segments AS
WITH sw AS (
  SELECT CASE WHEN functie = 'rijbaan lokale weg' THEN 'road' ELSE 'pedestrian' END AS surface,
         ST_Union(geometry) AS geom
  FROM bgt_wegdeel
  WHERE eind_registratie IS NULL
    AND functie IN ('voetpad', 'voetgangersgebied', 'voetpad op trap', 'rijbaan lokale weg')
  GROUP BY 1
),
grid AS (
  SELECT (ST_SquareGrid(25, ST_Union(geom))).geom AS cell FROM sw
),
pieces AS (
  SELECT sw.surface,
         (ST_Dump(ST_CollectionExtract(ST_Intersection(grid.cell, sw.geom), 3))).geom AS geom
  FROM grid, sw
  WHERE ST_Intersects(grid.cell, sw.geom)
)
SELECT row_number() OVER (ORDER BY ST_X(ST_Centroid(geom)), ST_Y(ST_Centroid(geom)))::int AS seg_id,
       surface,
       ST_SetSRID(geom, 28992)::geometry(Polygon, 28992) AS geom
FROM pieces
WHERE ST_Area(geom) >= 5;

-- keep only segments that touch the AOI (not the 150 m buffer)
DELETE FROM segments s
WHERE NOT EXISTS (SELECT 1 FROM aoi a WHERE ST_Intersects(a.geometry, s.geom));

ALTER TABLE segments ADD PRIMARY KEY (seg_id);
CREATE INDEX ON segments USING gist (geom);
