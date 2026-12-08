"""Apply the pre-registered rule to the Gold tables.

Usage: python src/evaluate.py [DB_PATH] [RESULTS_DIR]
Relative risk = P(IL 3-30 days later | alert) / P(IL 3-30 days later | no alert).
CONFIRMED if RR >= 2.0 and the lower bound of the 95% bootstrap CI (resampling pitchers) is above 1.0.
"""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
N_BOOT, MIN_RR = 2000, 2.0


def relative_risk(alert, outcome):
    a, o = np.asarray(alert, bool), np.asarray(outcome, float)
    if a.sum() == 0 or (~a).sum() == 0 or o[~a].mean() == 0:
        return np.nan
    return o[a].mean() / o[~a].mean()


def boot_rr(alert, outcome, pitcher, n_boot=N_BOOT, seed=0):
    alert, outcome, pitcher = np.asarray(alert, bool), np.asarray(outcome, float), np.asarray(pitcher)
    uniq = np.unique(pitcher)
    idx = {p: np.flatnonzero(pitcher == p) for p in uniq}
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        i = np.concatenate([idx[p] for p in rng.choice(uniq, len(uniq))])
        draws.append(relative_risk(alert[i], outcome[i]))
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    return float(relative_risk(alert, outcome)), float(lo), float(hi)


def label(rr, lo):
    return "CONFIRMED" if rr >= MIN_RR and lo > 1.0 else "NOT CONFIRMED"


def main():
    db = sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "pipeline.duckdb"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "results"
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db), read_only=True)
    d = con.execute("SELECT pitcher, game_year, drop_mph, alert, il_3_30, il_0_2 FROM gold_alert_vs_il").df()

    res = {"outings": int(len(d)), "pitchers": int(d.pitcher.nunique()), "alerts": int(d.alert.sum())}
    for key, col in [("early_warning_3_30_days", "il_3_30"), ("same_outing_0_2_days", "il_0_2")]:
        rr, lo, hi = boot_rr(d.alert, d[col], d.pitcher)
        res[key] = {"risk_with_alert": round(float(d.loc[d.alert, col].mean()), 3),
                    "risk_without_alert": round(float(d.loc[~d.alert, col].mean()), 3),
                    "relative_risk": round(rr, 2), "ci": [round(lo, 2), round(hi, 2)]}
    res["early_warning_3_30_days"]["label"] = label(res["early_warning_3_30_days"]["relative_risk"],
                                                     res["early_warning_3_30_days"]["ci"][0])

    # Recall: IL placements of pitchers in the sample that had an eligible outing 3-30 days before.
    rec = con.execute("""
        SELECT COUNT(*) AS placements,
               SUM(CASE WHEN alerted THEN 1 ELSE 0 END) AS with_alert
        FROM (
            SELECT i.pitcher, i.il_date, BOOL_OR(a.alert) AS alerted
            FROM silver_il i
            JOIN gold_alerts a
              ON a.pitcher = i.pitcher
             AND i.il_date BETWEEN a.game_date + INTERVAL 3 DAY AND a.game_date + INTERVAL 30 DAY
            GROUP BY i.pitcher, i.il_date
        )""").fetchone()
    res["recall"] = {"il_placements_with_outing_before": int(rec[0]), "preceded_by_alert": int(rec[1]),
                     "share": round(rec[1] / rec[0], 3)}

    # Exploratory, not pre-registered: other thresholds
    res["exploratory_thresholds"] = {}
    for t in [1.0, 2.0, 2.5]:
        a = d.drop_mph <= -t
        rr = relative_risk(a, d.il_3_30)
        res["exploratory_thresholds"][f"{t} mph"] = {"alerts": int(a.sum()), "relative_risk": round(float(rr), 2)}

    # Risk by size of drop, for the chart
    bins = [-99, -2.5, -1.5, -1.0, -0.5, 0.5, 99]
    names = ["≤ -2.5", "-2.5 to -1.5", "-1.5 to -1.0", "-1.0 to -0.5", "-0.5 to +0.5", "> +0.5"]
    d["bin"] = np.digitize(d.drop_mph, bins[1:-1])
    res["risk_by_drop"] = [{"bin": names[b], "outings": int((d.bin == b).sum()),
                            "risk_3_30": round(float(d.loc[d.bin == b, "il_3_30"].mean()), 3),
                            "risk_0_2": round(float(d.loc[d.bin == b, "il_0_2"].mean()), 3)} for b in range(len(names))]
    (out / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
