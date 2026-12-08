-- SILVER · pitches_clean
-- EN: Keep only the columns we need, drop pitches without speed or type, and remove duplicate rows
--     (the same pitch can appear twice if a day was downloaded twice).
-- ES: Solo las columnas necesarias, sin lanzamientos sin velocidad o sin tipo, y sin filas repetidas.
CREATE OR REPLACE TABLE silver_pitches AS
SELECT DISTINCT ON (game_pk, at_bat_number, pitch_number)
       CAST(game_date AS DATE) AS game_date,
       game_year,
       game_pk,
       at_bat_number,
       pitch_number,
       pitcher,
       pitch_type,
       release_speed
FROM bronze_pitches
WHERE release_speed IS NOT NULL
  AND pitch_type IS NOT NULL;
