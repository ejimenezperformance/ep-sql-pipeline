-- BRONZE · il_raw
-- EN: Raw injured-list transactions from the MLB Stats API, with the original text.
-- ES: Movimientos de la lista de lesionados de la MLB Stats API, con el texto original.
CREATE OR REPLACE TABLE bronze_il AS
SELECT *
FROM read_csv_auto('{{DATA}}/il_raw.csv', header = true);
