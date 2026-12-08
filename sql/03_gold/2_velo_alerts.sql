-- GOLD · velo_alerts
-- EN: Compare each outing with the average of the pitcher's PREVIOUS outings that season (a window function),
--     and flag a drop of 1.5 mph or more. Only previous outings count, so the alert never looks into the future.
-- ES: Compara cada salida con el promedio de sus salidas ANTERIORES en la temporada (función de ventana)
--     y marca una caída de 1.5 mph o más. Solo cuentan las anteriores: la alerta nunca mira al futuro.
CREATE OR REPLACE TABLE gold_alerts AS
WITH w AS (
    SELECT *,
           AVG(velo)  OVER prev AS baseline,
           COUNT(*)   OVER prev AS prior_outings
    FROM gold_outings
    WINDOW prev AS (PARTITION BY pitcher, game_year ORDER BY game_date
                    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
),
season_end AS (
    SELECT game_year, MAX(game_date) AS last_date FROM silver_pitches GROUP BY game_year
)
SELECT w.*,
       velo - baseline AS drop_mph,
       (velo - baseline) <= -1.5 AS alert
FROM w
JOIN season_end s USING (game_year)
WHERE prior_outings >= 3
  AND w.game_date <= s.last_date - INTERVAL 30 DAY;
