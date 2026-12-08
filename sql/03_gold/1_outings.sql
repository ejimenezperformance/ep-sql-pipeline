-- GOLD · outings
-- EN: One row per pitcher per game with 50+ pitches, and the velocity of his primary fastball in that game.
-- ES: Una fila por pitcher y juego con 50+ lanzamientos, con la velocidad de su recta principal en ese juego.
CREATE OR REPLACE TABLE gold_outings AS
WITH game_totals AS (               -- pitches per pitcher per game / lanzamientos por juego
    SELECT pitcher, game_pk, game_year, MIN(game_date) AS game_date, COUNT(*) AS pitches
    FROM silver_pitches
    GROUP BY pitcher, game_pk, game_year
),
primary_fb AS (                     -- most-thrown of FF and SI each season / la recta que más usa
    SELECT pitcher, game_year, pitch_type AS fb_type
    FROM silver_pitches
    WHERE pitch_type IN ('FF', 'SI')
    GROUP BY pitcher, game_year, pitch_type
    QUALIFY ROW_NUMBER() OVER (PARTITION BY pitcher, game_year ORDER BY COUNT(*) DESC) = 1
),
fb_velo AS (                        -- primary-fastball speed per game / velocidad de esa recta por juego
    SELECT p.pitcher, p.game_pk, AVG(p.release_speed) AS velo, COUNT(*) AS n_fb
    FROM silver_pitches p
    JOIN primary_fb f ON p.pitcher = f.pitcher AND p.game_year = f.game_year AND p.pitch_type = f.fb_type
    GROUP BY p.pitcher, p.game_pk
)
SELECT g.pitcher, g.game_pk, g.game_year, g.game_date, g.pitches, v.velo, v.n_fb
FROM game_totals g
JOIN fb_velo v USING (pitcher, game_pk)
WHERE g.pitches >= 50
  AND v.n_fb >= 8;
