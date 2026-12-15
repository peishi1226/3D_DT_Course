-- 3D solids for the 3D Tiles tileset: base at 0, top at the height above ground
-- (same "flat ground at 0" convention as the extruded buildings in the viewer)
CREATE EXTENSION IF NOT EXISTS postgis_sfcgal;

DROP TABLE IF EXISTS buildings_3d;
CREATE TABLE buildings_3d AS
SELECT row_number() OVER ()::int AS id,
       status,
       (h_used - g)::real AS h_rel,
       ST_Transform(ST_Extrude(ST_Force3D(part), 0, 0, h_used - g), 4326) AS geom
FROM (
  SELECT status, h_used, g,
         (ST_Dump(ST_CollectionExtract(
            ST_MakeValid(ST_SnapToGrid(geometry, 0.01)), 3))).geom AS part   -- repair footprints
  FROM bld_model
  WHERE h_used IS NOT NULL AND g IS NOT NULL AND h_used - g > 0.5
) b
WHERE ST_Area(part) > 1;                                                     -- drop tiny fragments
ALTER TABLE buildings_3d ADD PRIMARY KEY (id);
CREATE INDEX ON buildings_3d USING gist (st_centroid(st_envelope(geom)));