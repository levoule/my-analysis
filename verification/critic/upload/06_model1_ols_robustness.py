"""06_model1_ols_robustness.py -- Model 1 with plain OLS standard errors.

Implements plan.md §Test: "Robustness (reported, not used for the decision):
Model 1 with plain OLS standard errors."
Approved choices: C9 (complete case per model, drop printed), C12 (long-format
results file), C13 (full precision in CSV), C14a (plain OLS = classic
homoskedastic nonrobust SE), C14b (cross-check against results/model1.csv),
C20, C21.

This script never writes to results/model1.csv; it only reads it.

Inputs:  data/derived/model_panel.csv   (estimation data)
         results/model1.csv            (read only, for the C14b cross-check)
Output:  results/model1_ols.csv
"""

from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "model_panel.csv"
PREV = PROJECT_ROOT / "results" / "model1.csv"
OUT = PROJECT_ROOT / "results" / "model1_ols.csv"

MODEL = "model1_ols"
REQUIRED = ["rmrf", "gap_L12"]
EXPECTED_ROWS = 302
EXPECTED_N = 290
LAG_MONTHS = 12


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    for path in (PANEL, PREV):
        if not path.exists():
            stop(f"input not found: {path}")

    df = pd.read_csv(PANEL)
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    print(f"\nrows in model_panel.csv: {len(df)}")

    missing_cols = [c for c in REQUIRED + ["date"] if c not in df.columns]
    if missing_cols:
        stop(f"columns missing: {missing_cols}")

    n_before = len(df)
    counts = {c: int(df[c].isna().sum()) for c in REQUIRED}
    df = df.dropna(subset=REQUIRED).sort_values("date").reset_index(drop=True)
    n_after = len(df)
    print(f"rows dropped: {n_before - n_after} (reason: missing values per column: "
          f"{', '.join(f'{c} {counts[c]}' for c in REQUIRED)}; the missing gap_L12 "
          f"values are the first {LAG_MONTHS} months, which have no t-12 value); "
          f"rows in: {n_before} -> used: {n_after}")
    if n_after != EXPECTED_N:
        stop(f"estimation sample has {n_after} rows, expected {EXPECTED_N}")

    first_month = df["date"].iloc[0].strftime("%Y-%m")
    last_month = df["date"].iloc[-1].strftime("%Y-%m")
    print(f"sample: {first_month} .. {last_month}, N = {n_after}")

    # --- Model 1 again, but with classic (nonrobust) standard errors ------
    y = df["rmrf"]
    X = sm.add_constant(df[["gap_L12"]], has_constant="add")
    res = sm.OLS(y, X).fit(cov_type="nonrobust")

    print("\nModel 1 (plan.md §Test, robustness): rmrf ~ 1 + gap_L12, plain OLS SE")
    print(f"cov_type = {res.cov_type!r} (read back from the fitted results object)")
    print(f"use_t    = {res.use_t!r}")
    print(f"df_resid = {int(res.df_resid)}")

    print(f"\n{'term':<10} {'coef':>12} {'OLS se':>12} {'t':>9} {'p':>9} "
          f"{'ci_low':>12} {'ci_high':>12}")
    ci = res.conf_int()
    for term in res.params.index:
        print(f"{term:<10} {res.params[term]:>12.4f} {res.bse[term]:>12.6f} "
              f"{res.tvalues[term]:>9.4f} {res.pvalues[term]:>9.4f} "
              f"{ci.loc[term, 0]:>12.4f} {ci.loc[term, 1]:>12.4f}")

    print(f"\nR2 = {res.rsquared:.6f}   adj R2 = {res.rsquared_adj:.6f}   "
          f"N = {int(res.nobs)}")

    # --- C14b: cross-check against results/model1.csv --------------------
    prev = pd.read_csv(PREV).set_index("term")
    print("\nC14b cross-check against results/model1.csv (read only):")
    print(f"  nobs(04) = {int(prev['nobs'].iloc[0])}, "
          f"nobs(06) = {int(res.nobs)}")
    if int(prev["nobs"].iloc[0]) != int(res.nobs):
        stop("nobs differs between model1.csv and this run")
    prev_first = prev["sample_first_month"].iloc[0]
    prev_last = prev["sample_last_month"].iloc[0]
    print(f"  sample(04) = {prev_first} .. {prev_last}; "
          f"sample(06) = {first_month} .. {last_month}")
    if (prev_first, prev_last) != (first_month, last_month):
        stop("sample period differs between model1.csv and this run")

    diffs = {term: res.params[term] - prev.loc[term, "coef"]
             for term in res.params.index}
    max_abs = max(abs(d) for d in diffs.values())
    print(f"  max |coef(06) - coef(04)| over {len(diffs)} terms = {max_abs:.3e}")
    for term, d in diffs.items():
        print(f"    {term:<10} coef(06)={res.params[term]:.15f} "
              f"coef(04)={prev.loc[term, 'coef']:.15f} diff={d:.3e}")
    if max_abs != 0:
        stop("point estimates differ between model1.csv and this run")

    print(f"\n  {'term':<10} {'OLS se (06)':>14} {'NW se (04)':>14} {'ratio':>8}")
    for term in res.params.index:
        nw = prev.loc[term, "std_err"]
        print(f"  {term:<10} {res.bse[term]:>14.6f} {nw:>14.6f} "
              f"{res.bse[term] / nw:>8.4f}")

    print("\nThis is the robustness check only; it is not used in the "
          "decision rule (plan.md §Test, §Decision rule).")

    # --- write (C12, C13) ------------------------------------------------
    rows = []
    for term in res.params.index:
        rows.append({
            "model": MODEL,
            "term": term,
            "coef": res.params[term],
            "std_err": res.bse[term],
            "t_stat": res.tvalues[term],
            "p_value": res.pvalues[term],
            "ci_low": ci.loc[term, 0],
            "ci_high": ci.loc[term, 1],
            "nobs": int(res.nobs),
            "r2": res.rsquared,
            "adj_r2": res.rsquared_adj,
            "sample_first_month": first_month,
            "sample_last_month": last_month,
            "cov_type": res.cov_type,
            "maxlags": "",
        })
    out = pd.DataFrame(rows)

    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")


if __name__ == "__main__":
    main()
