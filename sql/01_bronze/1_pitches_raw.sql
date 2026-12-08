-- BRONZE · pitches_raw
-- EN: Raw Statcast pitches exactly as downloaded from Baseball Savant (one file per day). Nothing is changed here.
-- ES: Lanzamientos de Statcast tal como se bajaron de Baseball Savant (un archivo por día). Aquí no se cambia nada.
-- union_by_name: days without games are empty files with no column types; this lines up columns by name.
-- union_by_name: los días sin juegos son archivos vacíos sin tipos; así las columnas se juntan por nombre.
CREATE OR REPLACE TABLE bronze_pitches AS
SELECT *
FROM read_parquet('{{DATA}}/pitches/*.parquet', union_by_name = true);
