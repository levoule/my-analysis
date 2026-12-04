"""06: robustness. Model 1 with plain (classic homoskedastic) OLS standard errors.

Reads data/derived_run2/model_panel.csv and results_run2/model1.csv (C14b).
Writes results_run2/model1_ols.csv (long, one row per term).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived_run2" / "model_panel.csv"
MODEL1 = PROJECT_ROOT / "results_run2" / "model1.csv"
RESULTS = PROJECT_ROOT / "results_run2"
OUT = RESULTS / "model1_ols.csv"


def main() -> int:
    print("=== 06_model1_ols.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - OLS is deterministic, no seed needed")
    print(f"inputs: {PANEL}")
    print(f"        {MODEL1}")
    print(f"output: {OUT}")

    for p in (PANEL, MODEL1):
        if not p.exists():
            print(f"STOP: missing input file {p}")
            return 1

    df = pd.read_csv(PANEL, dtype={"date": str})
    print("")
    print("--- sample ---")
    print(f"rows read: {len(df)}")
    sub = df.dropna(subset=["rmrf", "gap_L12"]).copy()
    print(f"rows after dropping missing rmrf or gap_L12: {len(sub)} (dropped {len(df) - len(sub)})")
    if len(sub) != 290:
        print(f"STOP: expected 290 estimation rows, got {len(sub)}")
        return 1

    X = sm.add_constant(sub[["gap_L12"]], has_constant="add")
    y = sub["rmrf"]
    res = sm.OLS(y, X).fit()

    first_month = sub["date"].min()
    last_month = sub["date"].max()
    print("")
    print("--- Model 1, plain OLS standard errors (C14a: classic homoskedastic 'nonrobust') ---")
    print(f"cov_type read back: {res.cov_type}")
    print(f"N = {int(res.nobs)}, df_resid = {res.df_resid:g}, sample: {first_month} .. {last_month}")
    print(f"R2 = {res.rsquared:.6f}   adj R2 = {res.rsquared_adj:.6f}")
    tbl = pd.DataFrame(
        {"coef": res.params, "std_err": res.bse, "t": res.tvalues, "p_value": res.pvalues}
    )
    print(tbl.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6}).to_string())

    nw = pd.read_csv(MODEL1).set_index("term")
    print("")
    print("--- comparison with results_run2/model1.csv (C14b) ---")
    comp = []
    for term in res.params.index:
        comp.append(
            {
                "term": term,
                "coef_file": float(nw.loc[term, "coef"]),
                "coef_recomputed": float(res.params[term]),
                "delta": float(res.params[term]) - float(nw.loc[term, "coef"]),
                "se_ols": float(res.bse[term]),
                "se_nw": float(nw.loc[term, "std_err"]),
                "se_ratio_ols_over_nw": float(res.bse[term]) / float(nw.loc[term, "std_err"]),
                "p_ols": float(res.pvalues[term]),
                "p_nw": float(nw.loc[term, "p_value"]),
            }
        )
    comp_df = pd.DataFrame(comp)
    max_delta = float(comp_df["delta"].abs().max())
    print(comp_df.round(6).to_string(index=False))
    print(f"max|delta(coef)| between the recomputed Model 1 and results_run2/model1.csv: {max_delta:.3e}")
    if max_delta > 1e-10:
        print("STOP: the recomputed Model 1 coefficients do not match model1.csv")
        return 1
    nw_b = float(nw.loc["gap_L12", "coef"])
    print(f"gap_L12 coefficient under both fits: {nw_b:.6f} (identical, only the SEs differ)")
    print(f"gap_L12 SE: plain OLS {float(res.bse['gap_L12']):.6f} vs Newey-West "
          f"{float(nw.loc['gap_L12', 'std_err']):.6f}; "
          f"p: {float(res.pvalues['gap_L12']):.6f} vs {float(nw.loc['gap_L12', 'p_value']):.6f}")

    rows = []
    for term in res.params.index:
        rows.append(
            {
                "term": term,
                "coef": res.params[term],
                "std_err": res.bse[term],
                "t": res.tvalues[term],
                "p_value": res.pvalues[term],
                "se_nw": float(nw.loc[term, "std_err"]),
                "se_ratio_ols_over_nw": float(res.bse[term]) / float(nw.loc[term, "std_err"]),
                "max_abs_delta_coef": max_delta,
                "df_resid": res.df_resid,
                "nobs": int(res.nobs),
                "r2": res.rsquared,
                "adj_r2": res.rsquared_adj,
                "sample_first_month": first_month,
                "sample_last_month": last_month,
                "cov_type": res.cov_type,
                "maxlags": "",
            }
        )
    table = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(table)} -> {OUT.name}")
    print(table.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6, "se_nw": 4,
                       "se_ratio_ols_over_nw": 4, "r2": 4, "adj_r2": 4}).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
