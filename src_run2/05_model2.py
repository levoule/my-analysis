"""05: Model 2. rmrf_t = a + b * gap_L12 + c * sent_o_L12 + e_t, Newey-West (12 lags).

Reads data/derived_run2/model_panel.csv.
Writes results_run2/model2.csv (long, one row per term).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import weights_bartlett

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived_run2" / "model_panel.csv"
RESULTS = PROJECT_ROOT / "results_run2"
OUT = RESULTS / "model2.csv"

MAXLAGS = 12


def main() -> int:
    print("=== 05_model2.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - OLS is deterministic, no seed needed")
    print(f"input:  {PANEL}")
    print(f"output: {OUT}")

    if not PANEL.exists():
        print(f"STOP: missing input file {PANEL}")
        return 1

    df = pd.read_csv(PANEL, dtype={"date": str})
    print("")
    print("--- sample ---")
    print(f"rows read: {len(df)}")
    sub = df.dropna(subset=["rmrf", "gap_L12", "sent_o_L12"]).copy()
    print(f"rows after dropping missing rmrf, gap_L12 or sent_o_L12: {len(sub)} "
          f"(dropped {len(df) - len(sub)}: the first 12 months have no lagged values - C9)")
    print(f"dropped months: {', '.join(df.loc[df['gap_L12'].isna(), 'date'].tolist())}")
    if len(sub) != 290:
        print(f"STOP: expected 290 estimation rows, got {len(sub)}")
        return 1

    corr = sub["gap_L12"].corr(sub["sent_o_L12"])
    print(f"corr(gap_L12, sent_o_L12) on the {len(sub)} estimation rows: {corr:.6f} (C22)")

    X = sm.add_constant(sub[["gap_L12", "sent_o_L12"]], has_constant="add")
    y = sub["rmrf"]
    res = sm.OLS(y, X).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": MAXLAGS, "weights_func": weights_bartlett, "use_correction": True},
        use_t=True,
    )

    ck = res.cov_kwds
    print("")
    print("--- Newey-West options read back from the fitted results object (C10) ---")
    print(f"cov_type: {res.cov_type}")
    print(f"cov_kwds keys: {sorted(ck.keys())}")
    print(f"maxlags: {ck.get('maxlags')}")
    print(f"weights_func: {getattr(ck.get('weights_func'), '__name__', ck.get('weights_func'))}")
    print(f"use_correction: {ck.get('use_correction')}")
    print(f"use_t: {getattr(res, 'use_t', None)}")
    print(f"df_resid: {res.df_resid:g}")

    first_month = sub["date"].min()
    last_month = sub["date"].max()
    print("")
    print("--- Model 2: rmrf ~ const + gap_L12 + sent_o_L12 ---")
    print(f"N = {int(res.nobs)}, sample: {first_month} .. {last_month}")
    print(f"R2 = {res.rsquared:.6f}   adj R2 = {res.rsquared_adj:.6f}")
    print("coefficients (Newey-West SE, Bartlett kernel, 12 lags, t with df_resid):")
    tbl = pd.DataFrame(
        {"coef": res.params, "std_err": res.bse, "t": res.tvalues, "p_value": res.pvalues}
    )
    print(tbl.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6}).to_string())
    print("b is the gap coefficient in percentage points of monthly excess return per index point")

    rows = []
    for term in res.params.index:
        rows.append(
            {
                "term": term,
                "coef": res.params[term],
                "std_err": res.bse[term],
                "t": res.tvalues[term],
                "p_value": res.pvalues[term],
                "df_resid": res.df_resid,
                "nobs": int(res.nobs),
                "r2": res.rsquared,
                "adj_r2": res.rsquared_adj,
                "corr_gap_L12_sent_o_L12": corr,
                "sample_first_month": first_month,
                "sample_last_month": last_month,
                "cov_type": res.cov_type,
                "maxlags": ck.get("maxlags"),
            }
        )
    table = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(table)} -> {OUT.name}")
    print(table.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6, "r2": 4, "adj_r2": 4,
                       "corr_gap_L12_sent_o_L12": 4}).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
