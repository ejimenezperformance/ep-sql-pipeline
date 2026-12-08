-- GOLD · alert_vs_il
-- EN: For each outing, did the pitcher go on the injured list 3-30 days later (early warning),
--     or 0-2 days later (the injury had already happened)? EXISTS checks for at least one matching placement.
-- ES: Para cada salida, ¿fue a la lista de lesionados 3-30 días después (aviso anticipado)
--     o 0-2 días después (la lesión ya había pasado)? EXISTS busca al menos una entrada que coincida.
CREATE OR REPLACE TABLE gold_alert_vs_il AS
SELECT a.*,
       EXISTS (SELECT 1 FROM silver_il i
               WHERE i.pitcher = a.pitcher
                 AND i.il_date BETWEEN a.game_date + INTERVAL 3 DAY AND a.game_date + INTERVAL 30 DAY) AS il_3_30,
       EXISTS (SELECT 1 FROM silver_il i
               WHERE i.pitcher = a.pitcher
                 AND i.il_date BETWEEN a.game_date AND a.game_date + INTERVAL 2 DAY) AS il_0_2
FROM gold_alerts a;

-- Summary / resumen: risk of an IL placement with and without an alert
CREATE OR REPLACE TABLE gold_summary AS
SELECT alert,
       COUNT(*)                        AS outings,
       SUM(il_3_30::INT)               AS il_3_30,
       AVG(il_3_30::INT)               AS risk_3_30,
       SUM(il_0_2::INT)                AS il_0_2,
       AVG(il_0_2::INT)                AS risk_0_2
FROM gold_alert_vs_il
GROUP BY alert
ORDER BY alert DESC;
