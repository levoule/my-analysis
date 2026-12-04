"""07: diagnostic. Augmented Dickey-Fuller tests on topno, gap and rmrf.

Reads data/derived_run2/model_panel.csv (all 302 months, C16).
Writes results_run2/adf.csv (one row per series).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels
from statsmodels.tsa.stattools import adfuller

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived_run2" / "model_panel.csv"
RESULTS = PROJECT_ROOT / "results_run2"
OUT = RESULTS / "adf.csv"

MAXLAG = 12
SERIES = ["topno", "gap", "rmrf"]


def main() -> int:
    print("=== 07_adf.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - ADF is deterministic, no seed needed")
    print(f"input:  {PANEL}")
    print(f"output: {OUT}")

    if not PANEL.exists():
        print(f"STOP: missing input file {PANEL}")
        return 1

    df = pd.read_csv(PANEL, dtype={"date": str})
    print("")
    print("--- sample ---")
    print(f"rows read: {len(df)}, sample: {df['date'].min()} .. {df['date'].max()}")
    print(f"missing values in {', '.join(SERIES)}: {int(df[SERIES].isna().sum().sum())}")
    print("ADF uses all 302 months for every series (no lag is dropped - C16)")
    if len(df) != 302:
        print(f"STOP: expected 302 rows, got {len(df)}")
        return 1

    print("")
    print("--- ADF: constant, no trend, exactly 12 lagged differences (autolag=None, maxlag=12 - C15) ---")
    rows = []
    for s in SERIES:
        x = df[s].to_numpy()
        out = adfuller(x, maxlag=MAXLAG, regression="c", autolag=None, result_object=False)
        stat, p, usedlag, nobs, crit = out[:5]
        reject = bool(p < 0.05)
        print(f"{s}:")
        print(f"  statistic = {stat:.6f}, p-value = {p:.6f}, lags used = {usedlag}, nobs = {nobs}")
        print(f"  critical values: 1% {crit['1%']:.6f}, 5% {crit['5%']:.6f}, 10% {crit['10%']:.6f}")
        print(f"  reject unit root at 5%: {'yes' if reject else 'no'}")
        rows.append(
            {
                "series": s,
                "adf_stat": stat,
                "p_value": p,
                "lags_used": usedlag,
                "nobs": nobs,
                "n_obs_input": len(df),
                "crit_1pct": crit["1%"],
                "crit_5pct": crit["5%"],
                "crit_10pct": crit["10%"],
                "reject_5pct": reject,
                "r2": "",
                "adj_r2": "",
                "cov_type": "",
                "maxlags": MAXLAG,
                "sample_first_month": df["date"].min(),
                "sample_last_month": df["date"].max(),
            }
        )

    table = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(table)} -> {OUT.name}")
    print(table.round({"adf_stat": 3, "p_value": 3, "crit_1pct": 3, "crit_5pct": 3,
                       "crit_10pct": 3}).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
