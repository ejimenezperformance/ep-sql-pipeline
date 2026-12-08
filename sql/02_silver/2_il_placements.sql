-- SILVER · il_placements
-- EN: From all injured-list transactions, keep only placements (not activations or transfers).
--     The injury, when the club gives it, is the text after "injured list".
-- ES: De todos los movimientos, solo las entradas a la lista (no las activaciones ni los traslados).
--     La lesión, cuando el club la informa, es el texto después de "injured list".
CREATE OR REPLACE TABLE silver_il AS
SELECT DISTINCT
       player_id AS pitcher,
       CAST(effective_date AS DATE) AS il_date,
       NULLIF(TRIM(regexp_extract(description, 'injured list[^.]*\.\s*(.*)$', 1)), '') AS injury,
       description
FROM bronze_il
WHERE lower(description) LIKE '%placed%'
  AND lower(description) LIKE '%injured list%'
  AND lower(description) NOT LIKE '%transferred%';
