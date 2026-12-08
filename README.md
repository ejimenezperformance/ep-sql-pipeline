# EP SQL Pipeline: Does a Velocity Drop Warn Before the Injured List?

**Headline:** a start where a pitcher's fastball was 1.5+ mph below his season average came with a **21%** chance of an injured-list placement 3 to 30 days later, against **12%** without that drop. The relative risk was **1.77** (95% CI 1.15 to 2.40): a real association, but below the pre-set 2.0 needed to call it a useful early warning, so the rule says **NOT CONFIRMED**. And only **8%** of IL placements were preceded by an alert.

**Decision question:** does a drop in fastball velocity warn a club **before** a pitcher goes on the injured list?

![Velocity drop vs. injured-list placements](figures/velo_vs_il.png)

| Result | Value |
|---|---|
| Outings analyzed (50+ pitches, 3+ previous outings that season) | 9,653 by 396 pitchers |
| Alerts (fastball ≥ 1.5 mph below his previous outings) | 169 |
| IL 3–30 days later: with alert / without | 21.3% / 12.0% |
| Relative risk (early warning) | **1.77** [1.15, 2.40] → NOT CONFIRMED (rule: ≥ 2.0) |
| IL 0–2 days later (already hurt): with alert / without | 12.4% / 1.9%, relative risk 6.4 |
| IL placements preceded by an alert (recall) | 27 of 347 (8%) |

## What it means for a club

1. **A velocity drop is a reason to check on the pitcher, not a forecast (INTERPRETATION).** The risk rises step by step with the size of the drop, but most pitchers with a drop did not go on the IL, and most IL trips came with no drop.
2. **The strongest link is with injuries that already happened (CONFIRMED as association).** A big drop and an IL placement within 2 days often describe the same event: the pitcher was hurt in that outing.
3. **Velocity alone misses most injuries.** Only 8% of IL placements were preceded by an alert. A monitoring system needs more inputs (workload, spin, release point, the player's own report).
4. **Exploratory, not pre-registered:** a 2.0 mph threshold gave a relative risk of 2.15, but with only 46 alerts. A lead to test on new seasons, not a finding.

## The pipeline (all SQL, run with DuckDB)

| Layer | File | What it does | SQL ideas used |
|---|---|---|---|
| Bronze | `sql/01_bronze/1_pitches_raw.sql` | Loads 2.1 million raw Statcast pitches as downloaded | `read_parquet`, `union_by_name` |
| Bronze | `sql/01_bronze/2_il_raw.sql` | Loads 5,596 raw injured-list transactions | `read_csv_auto` |
| Silver | `sql/02_silver/1_pitches_clean.sql` | Keeps needed columns, drops incomplete rows and duplicates | `SELECT DISTINCT ON`, `WHERE`, `CAST` |
| Silver | `sql/02_silver/2_il_placements.sql` | Keeps placements only and pulls out the injury text | `LIKE`, `regexp_extract` |
| Gold | `sql/03_gold/1_outings.sql` | One row per outing with the primary-fastball speed | `WITH` (CTEs), `GROUP BY`, `QUALIFY`, `JOIN` |
| Gold | `sql/03_gold/2_velo_alerts.sql` | Compares each outing with only his previous outings | Window functions (`OVER`, `ROWS BETWEEN ... PRECEDING`) |
| Gold | `sql/03_gold/3_alert_vs_il.sql` | Links each outing to IL placements in the next 30 days | `EXISTS`, date intervals |

Every SQL file has comments in English and Spanish explaining each step. `src/run_pipeline.py` runs them in order; `src/evaluate.py` applies the pre-registered rule.

## Method

- **Pre-registered:** definitions and the decision rule were committed in [PREREGISTRATION.md](PREREGISTRATION.md) before alerts were compared with the injured list (see the first commit).
- **No look-ahead:** the baseline uses only outings before the one being judged (window ending at `1 PRECEDING`).
- **Bootstrap:** 2,000 draws resampling pitchers, because one pitcher has many outings.
- **Known-answer tests:** `tests/test_known_answer.py` runs the real SQL on a tiny made-up season where the right answer is known (which outing alerts, which baseline, which IL placement counts), and checks the decision rule on synthetic data with and without a real signal. All pass.

## Limitations

- IL entries name the injury only sometimes, so every placement counts, not only arm injuries.
- Clubs sometimes use the IL for roster reasons, which adds noise.
- Pitchers pulled before 50 pitches, often the ones hurt mid-game, are not in the sample.
- Public data only: no workload outside games, no medical information.

## Reproduce

```bash
pip install -r requirements.txt
python src/pull_statcast.py data 2024 2025 2026   # Statcast pitches
python src/pull_il.py data                         # injured-list transactions
python src/run_pipeline.py data                    # Bronze -> Silver -> Gold
python src/evaluate.py                             # pre-registered rule
python src/charts.py results figures en
pytest -q tests
```

## Corrections log

None yet.

---

# EP SQL Pipeline: ¿una caída de velocidad avisa antes de la lista de lesionados?

**Titular:** una salida en la que la recta de un pitcher estuvo 1.5 mph o más por debajo de su promedio de la temporada vino con un **21%** de probabilidad de ir a la lista de lesionados entre 3 y 30 días después, frente a un **12%** sin esa caída. El riesgo relativo fue **1.77** (IC 95% 1.15 a 2.40): una asociación real, pero por debajo del 2.0 fijado de antemano para llamarlo un aviso útil, así que la regla dice **NOT CONFIRMED**. Además, solo el **8%** de las entradas a la lista tuvo una alerta antes.

**Pregunta de decisión:** ¿una caída en la velocidad de la recta le avisa al club **antes** de que un pitcher vaya a la lista de lesionados?

![Caída de velocidad vs. lista de lesionados](figures/velo_vs_il_es.png)

| Resultado | Valor |
|---|---|
| Salidas analizadas (50+ lanzamientos, 3+ salidas previas en la temporada) | 9,653 de 396 pitchers |
| Alertas (recta ≥ 1.5 mph por debajo de sus salidas anteriores) | 169 |
| Lista 3–30 días después: con alerta / sin alerta | 21.3% / 12.0% |
| Riesgo relativo (aviso anticipado) | **1.77** [1.15, 2.40] → NOT CONFIRMED (regla: ≥ 2.0) |
| Lista 0–2 días después (ya lesionado): con / sin alerta | 12.4% / 1.9%, riesgo relativo 6.4 |
| Entradas a la lista con una alerta antes | 27 de 347 (8%) |

## Qué significa para un club

1. **Una caída de velocidad es motivo para revisar al pitcher, no un pronóstico (INTERPRETATION).** El riesgo sube paso a paso con el tamaño de la caída, pero la mayoría de los pitchers con caída no fue a la lista, y la mayoría de las lesiones no tuvo caída antes.
2. **La relación más fuerte es con lesiones que ya ocurrieron (CONFIRMED como asociación).** Una caída grande y una entrada a la lista en 2 días suelen ser el mismo hecho: el pitcher se lesionó en esa salida.
3. **La velocidad sola se pierde la mayoría de las lesiones.** Solo el 8% tuvo una alerta antes. Un sistema de monitoreo necesita más datos: carga de trabajo, spin, punto de soltura y lo que reporta el propio jugador.
4. **Exploratorio, no registrado de antemano:** con un umbral de 2.0 mph el riesgo relativo fue 2.15, pero con solo 46 alertas. Es una pista para probar en temporadas nuevas, no un hallazgo.

## El pipeline (todo en SQL, con DuckDB)

| Capa | Archivo | Qué hace | Ideas de SQL que usa |
|---|---|---|---|
| Bronze | `1_pitches_raw.sql` | Carga 2.1 millones de lanzamientos tal como se bajaron | `read_parquet`, `union_by_name` |
| Bronze | `2_il_raw.sql` | Carga 5,596 movimientos de la lista de lesionados | `read_csv_auto` |
| Silver | `1_pitches_clean.sql` | Deja las columnas necesarias, sin filas incompletas ni repetidas | `SELECT DISTINCT ON`, `WHERE`, `CAST` |
| Silver | `2_il_placements.sql` | Deja solo las entradas a la lista y extrae la lesión | `LIKE`, `regexp_extract` |
| Gold | `1_outings.sql` | Una fila por salida con la velocidad de la recta principal | `WITH`, `GROUP BY`, `QUALIFY`, `JOIN` |
| Gold | `2_velo_alerts.sql` | Compara cada salida solo con las anteriores | Funciones de ventana (`OVER`, `ROWS BETWEEN ... PRECEDING`) |
| Gold | `3_alert_vs_il.sql` | Une cada salida con las entradas a la lista en los 30 días siguientes | `EXISTS`, intervalos de fechas |

Cada archivo SQL tiene comentarios en inglés y español que explican cada paso.

## Registro de correcciones

Ninguna por ahora.
