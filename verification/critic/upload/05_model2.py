"""05_model2.py -- Model 2: rmrf_t = a + b * gap_L12 + c * sent_o_L12 + e_t.

Implements plan.md §Test Model 2 (second question: does the gap add information
beyond the Baker-Wurgler index?) with Newey-West (HAC) standard errors,
Bartlett kernel, 12 lags; report R² and N.
Approved choices: C9 (complete case per model, drop printed), C10 as amended
(HAC options set explicitly; kernel via weights_func, read back from the fitted
object), C11 (t p-values via use_t), C12 (long-format results file), C13 (full
precision in CSV), C20, C21, C22 (print corr(gap_L12, sent_o_L12) only).

Input:  data/derived/model_panel.csv
Output: results/model2.csv
"""

from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import weights_bartlett

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "model_panel.csv"
OUT = PROJECT_ROOT / "results" / "model2.csv"

MODEL = "model2"
REQUIRED = ["rmrf", "gap_L12", "sent_o_L12"]
EXPECTED_ROWS = 302
EXPECTED_N = 290
LAG_MONTHS = 12
# statsmodels 0.15.0 HAC ignores a "kernel" key in cov_kwds; the kernel is set
# by weights_func (plan.md C10, amended 4 Dec 2026).
NW_KWDS = {"maxlags": LAG_MONTHS, "weights_func": weights_bartlett,
           "use_correction": True}


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    if not PANEL.exists():
        stop(f"input not found: {PANEL}")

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

    # --- plan.md §Test, Model 2 -----------------------------------------
    y = df["rmrf"]
    X = sm.add_constant(df[["gap_L12", "sent_o_L12"]], has_constant="add")
    res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds=NW_KWDS, use_t=True)

    print("\nModel 2 (plan.md §Test): rmrf ~ 1 + gap_L12 + sent_o_L12")
    print(f"cov_type       = {res.cov_type!r}")
    print(f"maxlags        = {res.cov_kwds.get('maxlags', 'not reported')!r}")
    wf = res.cov_kwds.get("weights_func")
    print(f"kernel         = {getattr(wf, '__name__', 'not reported')!r} "
          f"(res.cov_kwds['weights_func'].__name__)")
    print(f"use_correction = {res.cov_kwds.get('use_correction', 'not reported')!r}")
    print(f"use_t          = {res.use_t!r}")
    print(f"df_resid       = {int(res.df_resid)}")

    reported = {
        "maxlags": res.cov_kwds.get("maxlags"),
        "weights_func": getattr(wf, "__name__", None),
        "use_correction": res.cov_kwds.get("use_correction"),
        "use_t": res.use_t,
    }
    wanted = {"maxlags": LAG_MONTHS, "weights_func": "weights_bartlett",
              "use_correction": True, "use_t": True}
    bad = {k: (reported[k], v) for k, v in wanted.items()
           if reported[k] is not None and reported[k] != v}
    if bad:
        stop(f"fitted covariance options differ from plan.md C10: {bad}")
    missing_keys = [k for k, v in reported.items() if v is None]
    if missing_keys:
        print(f"note: results object does not report {missing_keys}")

    print(f"\n{'term':<12} {'coef':>12} {'NW se':>12} {'t':>9} {'p':>9} "
          f"{'ci_low':>12} {'ci_high':>12}")
    ci = res.conf_int()
    for term in res.params.index:
        print(f"{term:<12} {res.params[term]:>12.4f} {res.bse[term]:>12.6f} "
              f"{res.tvalues[term]:>9.4f} {res.pvalues[term]:>9.4f} "
              f"{ci.loc[term, 0]:>12.4f} {ci.loc[term, 1]:>12.4f}")

    print(f"\nR2 = {res.rsquared:.6f}   adj R2 = {res.rsquared_adj:.6f}   "
          f"N = {int(res.nobs)}")

    # C22: collinearity context, correlation only (no VIF).
    rho = df["gap_L12"].corr(df["sent_o_L12"])
    print(f"\nC22: corr(gap_L12, sent_o_L12) = {rho:.6f}")

    # --- decision inputs only; the verdict is step 08 -------------------
    b = res.params["gap_L12"]
    p = res.pvalues["gap_L12"]
    print("\ndecision inputs (plan.md §Decision rule, Model 2; verdict in 08):")
    print(f"  b (gap_L12) = {b:.6f}")
    print(f"  condition b < 0: {bool(b < 0)}")
    print(f"  p (two-sided, Newey-West) = {p:.6f}")
    print(f"  condition p < 0.05: {bool(p < 0.05)}")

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
            "maxlags": res.cov_kwds.get("maxlags", ""),
        })
    out = pd.DataFrame(rows)

    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")


if __name__ == "__main__":
    main()
