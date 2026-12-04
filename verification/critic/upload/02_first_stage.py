"""02_first_stage.py -- first stage: clean topno of the business cycle.

Implements plan.md §Variables 2: OLS of topno on a constant, indprod, consdur,
consnon, consserv, recession, on all 302 months; gap = the residual; report the
first-stage coefficients and R².
Approved choices: C1 (reads raw only for the five macro columns), C4 (plain OLS
standard errors), C5 (unadjusted R² headline, adjusted also reported),
C6 (gap = raw residual, not rescaled), C12 (long-format results file),
C20 (paths from __file__), C21 (output format).

Inputs:  data/derived/panel_base.csv        (date, topno)
         data/raw/sentiment_monthly.csv     (read only: five macro columns)
Outputs: data/derived/gap.csv               (date, topno, gap)
         results/first_stage.csv            (one row per term + fit statistics)
"""

from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "panel_base.csv"
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
OUT_GAP = PROJECT_ROOT / "data" / "derived" / "gap.csv"
OUT_RESULTS = PROJECT_ROOT / "results" / "first_stage.csv"

EXPECTED_ROWS = 302
MACRO = ["indprod", "consdur", "consnon", "consserv", "recession"]


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def require(path: Path) -> None:
    if not path.exists():
        stop(f"input not found: {path}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    require(PANEL)
    require(RAW)

    panel = pd.read_csv(PANEL)
    panel["date"] = pd.to_datetime(panel["date"], errors="raise")
    print(f"\nrows in panel_base.csv: {len(panel)}")

    raw = pd.read_csv(RAW)
    missing_cols = [c for c in ["dateofsurvey"] + MACRO if c not in raw.columns]
    if missing_cols:
        stop(f"columns missing from raw file: {missing_cols}")
    macro = raw[["dateofsurvey"] + MACRO].copy()
    macro["date"] = pd.to_datetime(macro["dateofsurvey"], errors="raise")
    macro = macro.drop(columns="dateofsurvey")
    print(f"rows in raw macro columns: {len(macro)}")

    for col in MACRO:
        n_missing = int(macro[col].isna().sum())
        if n_missing:
            stop(f"missing values in {col}: {n_missing}")
    print("missing values in the five macro columns: 0 each")

    # --- merge on the calendar date --------------------------------------
    n_before = len(panel)
    df = panel.merge(macro, on="date", how="inner", validate="one_to_one")
    n_after = len(df)
    print(f"\nmerge panel_base x macro on date (inner): rows {n_before} -> {n_after}, "
          f"dropped {n_before - n_after} (reason: "
          f"{'none, both files cover 1998-11 .. 2023-12' if n_before == n_after else 'unmatched dates'})")
    if n_after != EXPECTED_ROWS:
        stop(f"merged sample has {n_after} rows, expected {EXPECTED_ROWS}")
    df = df.sort_values("date").reset_index(drop=True)

    # --- plan.md §Variables 2: first stage -------------------------------
    y = df["topno"]
    X = sm.add_constant(df[MACRO], has_constant="add")
    res = sm.OLS(y, X).fit(cov_type="nonrobust")

    print(f"\nfirst stage (plan.md §Variables 2): topno ~ 1 + {' + '.join(MACRO)}")
    print(f"rows in: {n_after}; used in first stage: {int(res.nobs)}; "
          f"dropped: {n_after - int(res.nobs)} "
          f"(reason: plan.md §Variables 2 fixes all 302 months)")
    print(f"cov_type={res.cov_type!r}, use_t={res.use_t}")
    print(f"\n{'term':<10} {'coef':>12} {'se':>12} {'t':>10} {'p':>10}")
    for term in res.params.index:
        print(f"{term:<10} {res.params[term]:>12.4f} {res.bse[term]:>12.6f} "
              f"{res.tvalues[term]:>10.4f} {res.pvalues[term]:>10.4f}")

    r2 = res.rsquared
    r2_adj = res.rsquared_adj
    print(f"\nR2 = {r2:.6f}   adj R2 = {r2_adj:.6f}   N = {int(res.nobs)}   "
          f"df_resid = {int(res.df_resid)}")

    # C6: gap is the raw residual, in index points, not rescaled.
    df["gap"] = res.resid
    print(f"\ngap = OLS residual, not rescaled (C6)")
    print(f"  sd(topno) = {df['topno'].std():.4f}")
    print(f"  gap: mean={df['gap'].mean():.6f}  sd={df['gap'].std():.4f}  "
          f"min={df['gap'].min():.4f}  max={df['gap'].max():.4f}")

    # --- write -----------------------------------------------------------
    gap_out = pd.DataFrame({
        "date": df["date"].dt.strftime("%Y-%m-%d"),
        "topno": df["topno"],
        "gap": df["gap"],
    })
    if gap_out.isna().any().any():
        stop("NaN in gap.csv")
    if len(gap_out) != EXPECTED_ROWS:
        stop(f"gap.csv has {len(gap_out)} rows, expected {EXPECTED_ROWS}")

    first_month = df["date"].iloc[0].strftime("%Y-%m")
    last_month = df["date"].iloc[-1].strftime("%Y-%m")

    rows = []
    for term in res.params.index:
        rows.append({
            "model": "first_stage",
            "term": term,
            "coef": res.params[term],
            "std_err": res.bse[term],
            "t_stat": res.tvalues[term],
            "p_value": res.pvalues[term],
            "ci_low": res.conf_int().loc[term, 0],
            "ci_high": res.conf_int().loc[term, 1],
            "nobs": int(res.nobs),
            "r2": r2,
            "adj_r2": r2_adj,
            "sample_first_month": first_month,
            "sample_last_month": last_month,
            "cov_type": res.cov_type,
            "maxlags": "",
        })
    results_out = pd.DataFrame(rows)

    gap_out.to_csv(OUT_GAP, index=False, encoding="utf-8", lineterminator="\n")
    results_out.to_csv(OUT_RESULTS, index=False, encoding="utf-8", lineterminator="\n")

    print(f"\nrows written: {len(gap_out)} -> {OUT_GAP.relative_to(PROJECT_ROOT)}")
    print(f"rows written: {len(results_out)} -> {OUT_RESULTS.relative_to(PROJECT_ROOT)}")
    print(f"columns in gap.csv: {list(gap_out.columns)}")
    print(f"columns in first_stage.csv: {list(results_out.columns)}")


if __name__ == "__main__":
    main()
