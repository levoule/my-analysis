"""07_adf.py -- Augmented Dickey-Fuller diagnostic on topno, gap and rmrf.

Implements plan.md §Test: "Diagnostic (reported, does not change the decision
rule): Augmented Dickey-Fuller test with a constant and no trend, 12 lags, on
topno, gap and rmrf."
Approved choices: C15 (autolag=None, maxlag=12 -> exactly 12 lagged
differences), C16 (all 302 months for all three series; adfuller's internal
nobs reported), C17 (stat, p, lags used, nobs, 1/5/10% critical values,
reject-at-5% flag), C20, C21.

adfuller signature in statsmodels 0.15.0:
    (x, maxlag=None, regression='c', autolag='AIC', store=False,
     regresults=False, *, result_object=None)
- regression='c' : constant, no trend.
- autolag=None   : the number of included lags is set to maxlag (not AIC).
- result_object=False : keep the tuple return; only silences the 0.15.0
  FutureWarning, no effect on the test.

Inputs:  data/derived/panel_base.csv   (topno, rmrf)
         data/derived/gap.csv          (gap)
Output:  results/adf.csv
"""

from pathlib import Path

import pandas as pd
import statsmodels
from statsmodels.tsa.stattools import adfuller

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "panel_base.csv"
GAP = PROJECT_ROOT / "data" / "derived" / "gap.csv"
OUT = PROJECT_ROOT / "results" / "adf.csv"

MODEL = "adf"
EXPECTED_ROWS = 302
LAGS = 12
REGRESSION = "c"


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    for path in (PANEL, GAP):
        if not path.exists():
            stop(f"input not found: {path}")

    panel = pd.read_csv(PANEL)
    panel["date"] = pd.to_datetime(panel["date"], errors="raise")
    gap = pd.read_csv(GAP)
    gap["date"] = pd.to_datetime(gap["date"], errors="raise")
    print(f"\nrows in panel_base.csv: {len(panel)}")
    print(f"rows in gap.csv: {len(gap)}")

    merged = panel[["date", "topno", "rmrf"]].merge(
        gap[["date", "gap"]], on="date", how="inner", validate="one_to_one")
    print(f"merge on date (inner): rows {len(panel)} -> {len(merged)}, "
          f"dropped {len(panel) - len(merged)} "
          f"(reason: {'none, both files have the same 302 months' if len(merged) == len(panel) else 'unmatched dates'})")
    if len(merged) != EXPECTED_ROWS:
        stop(f"merged sample has {len(merged)} rows, expected {EXPECTED_ROWS}")
    merged = merged.sort_values("date").reset_index(drop=True)

    print(f"\nADF options passed: regression={REGRESSION!r} (constant, no trend), "
          f"maxlag={LAGS}, autolag=None (exactly {LAGS} lags), result_object=False")
    print(f"{'series':<8} {'n_obs_in':>8} {'usedlag':>7} {'nobs':>5} "
          f"{'ADF stat':>10} {'p':>8} {'crit 1%':>9} {'crit 5%':>9} "
          f"{'crit 10%':>9} {'reject 5%':>9}")

    rows = []
    for series in ["topno", "gap", "rmrf"]:
        x = merged[series]
        n_obs_input = len(x)
        n_missing = int(x.isna().sum())
        if n_missing:
            stop(f"{series} has {n_missing} missing values")
        adf_stat, p_value, usedlag, nobs, crit = adfuller(
            x, maxlag=LAGS, regression=REGRESSION, autolag=None,
            result_object=False)
        reject = bool(p_value < 0.05)
        print(f"{series:<8} {n_obs_input:>8} {usedlag:>7} {nobs:>5} "
              f"{adf_stat:>10.4f} {p_value:>8.4f} {crit['1%']:>9.4f} "
              f"{crit['5%']:>9.4f} {crit['10%']:>9.4f} {str(reject):>9}")
        rows.append({
            "model": MODEL,
            "series": series,
            "n_obs_input": n_obs_input,
            "regression": REGRESSION,
            "maxlag": LAGS,
            "autolag": "None",
            "usedlag": int(usedlag),
            "nobs": int(nobs),
            "adf_stat": adf_stat,
            "p_value": p_value,
            "crit_1pct": crit["1%"],
            "crit_5pct": crit["5%"],
            "crit_10pct": crit["10%"],
            "reject_5pct": reject,
            "sample_first_month": merged["date"].iloc[0].strftime("%Y-%m"),
            "sample_last_month": merged["date"].iloc[-1].strftime("%Y-%m"),
        })

    print(f"\nsample for all three series: "
          f"{merged['date'].iloc[0]:%Y-%m} .. {merged['date'].iloc[-1]:%Y-%m} "
          f"({EXPECTED_ROWS} months); adfuller drops the first "
          f"{LAGS} lags plus one observation internally, so nobs < n_obs_input")

    print("\nThis is a diagnostic only; it does not enter the decision rule "
          "(plan.md §Test, §Decision rule).")

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")


if __name__ == "__main__":
    main()
