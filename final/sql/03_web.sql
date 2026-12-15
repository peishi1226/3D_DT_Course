DROP TABLE IF EXISTS buildings_web;
CREATE TABLE buildings_web AS
SELECT row_number() OVER ()::int AS id,
       (h_used - g)::real AS h_rel,                       -- height above ground
       status,
       ST_Transform(geometry, 4326) AS geom
FROM bld_model WHERE h_used IS NOT NULL AND g IS NOT NULL;
ALTER TABLE buildings_web ADD PRIMARY KEY (id);

DROP TABLE IF EXISTS trees_web;
CREATE TABLE trees_web AS
SELECT row_number() OVER ()::int AS id, h_p90::real AS h,
       ST_Transform(geometry, 4326) AS geom
FROM trees;
ALTER TABLE trees_web ADD PRIMARY KEY (id);
