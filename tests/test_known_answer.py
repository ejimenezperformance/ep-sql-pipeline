"""Known-answer tests.

1. The SQL pipeline: a tiny made-up season where we know exactly which outing should trigger an alert,
   that the baseline uses only previous outings, and which IL placement counts as early warning.
2. The decision rule: synthetic outings where alerts truly raise the risk (must be CONFIRMED)
   and where they do not (must be NOT CONFIRMED).
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import boot_rr, label  # noqa: E402
from run_pipeline import run  # noqa: E402


def make_data(tmp: Path):
    """Pitcher 1: five starts at 95 mph, then 92.5 mph (alert), IL 10 days later.
    Pitcher 2: steady 93 mph, no IL. One late game per pitcher keeps the 30-day cutoff away from the tested starts."""
    (tmp / "pitches").mkdir(parents=True)
    rows, pk = [], 0
    start = date(2025, 4, 1)
    plan = {1: [95, 95, 95, 95, 95, 92.5], 2: [93] * 6}
    for pitcher, velos in plan.items():
        for k, v in enumerate(velos + [95 if pitcher == 1 else 93]):
            pk += 1
            d = start + timedelta(days=6 * k) if k < 6 else date(2025, 9, 28)
            for n in range(60):  # 60 pitches: 40 primary fastballs + 20 sliders
                rows.append({"game_date": d.isoformat(), "game_year": 2025, "game_pk": pk, "at_bat_number": n // 4 + 1,
                             "pitch_number": n % 4 + 1, "pitcher": pitcher,
                             "pitch_type": "FF" if n < 40 else "SL", "release_speed": v if n < 40 else 85.0})
    pd.DataFrame(rows).to_parquet(tmp / "pitches" / "all.parquet", index=False)
    alert_day = start + timedelta(days=30)
    pd.DataFrame([{"transaction_id": 1, "player_id": 1, "player_name": "Test One",
                   "date": (alert_day + timedelta(days=10)).isoformat(),
                   "effective_date": (alert_day + timedelta(days=10)).isoformat(),
                   "description": "Team placed RHP Test One on the 15-day injured list. Right elbow inflammation."}]
                 ).to_csv(tmp / "il_raw.csv", index=False)


def test_pipeline_known_answer(tmp_path):
    make_data(tmp_path)
    con = run(tmp_path)
    a = con.execute("SELECT pitcher, game_date, velo, baseline, prior_outings, alert FROM gold_alerts "
                    "ORDER BY pitcher, game_date").df()
    p1 = a[a.pitcher == 1]
    # baseline of the drop start = mean of the 5 previous starts only (95.0), never including itself
    last = p1.iloc[-1]
    assert abs(last.baseline - 95.0) < 1e-9 and last.prior_outings == 5
    assert bool(last.alert) and p1.alert.sum() == 1
    assert a[a.pitcher == 2].alert.sum() == 0
    il = con.execute("SELECT pitcher, alert, il_3_30, il_0_2 FROM gold_alert_vs_il WHERE alert").df()
    assert len(il) == 1 and bool(il.il_3_30.iloc[0]) and not bool(il.il_0_2.iloc[0])
    inj = con.execute("SELECT injury FROM silver_il").fetchone()[0]
    assert inj == "Right elbow inflammation."


def world(rate_alert, rate_none, n_pitchers=300, per=25, p_alert=0.03, seed=0):
    rng = np.random.default_rng(seed)
    pitcher = np.repeat(np.arange(n_pitchers), per)
    alert = rng.random(len(pitcher)) < p_alert
    outcome = rng.random(len(pitcher)) < np.where(alert, rate_alert, rate_none)
    return alert, outcome, pitcher


def test_rule_confirms_real_signal():
    rr, lo, hi = boot_rr(*world(0.40, 0.10), n_boot=300)
    assert label(rr, lo) == "CONFIRMED"


def test_rule_rejects_no_signal():
    rr, lo, hi = boot_rr(*world(0.12, 0.12, seed=1), n_boot=300)
    assert label(rr, lo) == "NOT CONFIRMED"
