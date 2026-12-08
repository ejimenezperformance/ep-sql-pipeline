# Pre-registration / Pre-registro

Written and committed before any velocity alert was compared with the injured list.
Escrito y guardado en git antes de comparar cualquier alerta de velocidad con la lista de lesionados.

## Decision question

Does a drop in a pitcher's fastball velocity warn a club **before** he goes on the injured list?

## Data

- Baseball Savant, MLB regular season pitches, 2024, 2025 and 2026.
- MLB Stats API transactions: every "placed on the injured list" entry, March 2024 to November 2026.

## Definitions (fixed in advance)

- **Outing:** a pitcher's game with 50 or more pitches (in practice, almost always a start).
- **Primary fastball:** the pitcher's most-thrown pitch that season among four-seamer (FF) and sinker (SI).
- **Outing velocity:** mean speed of his primary fastball in that outing; at least 8 of them required.
- **Baseline:** mean outing velocity of his previous outings that season; at least 3 previous outings required.
- **Alert:** outing velocity at least **1.5 mph below** the baseline.
- **Early warning outcome:** an injured-list placement whose effective date is **3 to 30 days after** the outing.
- Placements 0 to 2 days after the outing are reported separately as "same-outing injuries": those drops describe an injury that already happened, not a warning.
- Outings in the last 30 days of a season's data are left out, because their 30-day window is incomplete.

## Decision rule

- Relative risk = P(early warning outcome | alert) / P(early warning outcome | no alert).
- **CONFIRMED** if relative risk ≥ 2.0 **and** the lower bound of its 95% bootstrap CI (2,000 draws, resampling pitchers) is above 1.0.
- Also reported: how many alerts there were, how many IL placements an alert came before (recall), and how many alerts were followed by an IL placement (precision).

## Known limitations, stated in advance

- Injured-list entries name the injury only sometimes, so all placements are counted, not only arm injuries.
- Clubs sometimes use the injured list for reasons other than injury severity (roster management), which adds noise.
- A pitcher who is hurt may be pulled before he reaches 50 pitches; those outings are not in the sample.
