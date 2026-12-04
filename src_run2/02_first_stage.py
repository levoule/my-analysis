"""02: first stage. Regress topno on the business cycle, keep the residual as gap.

Reads data/derived_run2/panel_base.csv (date, topno, rmrf, sent_o) and
data/raw/sentiment_monthly.csv for the five macro columns only (C1).
Writes results_run2/first_stage.csv (long, one row per term) and
data/derived_run2/panel_gap.csv (302 rows).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE = PROJECT_ROOT / "data" / "derived_run2" / "panel_base.csv"
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
RESULTS = PROJECT_ROOT / "results_run2"
DERIVED = PROJECT_ROOT / "data" / "derived_run2"
OUT_TABLE = RESULTS / "first_stage.csv"
OUT_PANEL = DERIVED / "panel_gap.csv"

MACRO = ["indprod", "consdur", "consnon", "consserv", "recession"]


def main() -> int:
    print("=== 02_first_stage.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - OLS is deterministic, no seed needed")
    print(f"inputs: {BASE}")
    print(f"        {RAW} (macro columns only: {', '.join(MACRO)})")
    print(f"outputs: {OUT_TABLE}")
    print(f"         {OUT_PANEL}")

    for p in (BASE, RAW):
        if not p.exists():
            print(f"STOP: missing input file {p}")
            return 1

    base = pd.read_csv(BASE, dtype={"date": str})
    raw = pd.read_csv(RAW, parse_dates=["dateofsurvey"], usecols=["dateofsurvey"] + MACRO)
    raw["date"] = raw["dateofsurvey"].dt.strftime("%Y-%m-%d")
    macro = raw.drop(columns=["dateofsurvey"])

    print("")
    print("--- merge ---")
    print(f"panel_base rows: {len(base)}, macro rows: {len(macro)}")
    print(f"duplicate dates: panel_base {int(base['date'].duplicated().sum())}, macro {int(macro['date'].duplicated().sum())}")
    df = base.merge(macro, on="date", how="inner", validate="one_to_one")
    print(f"rows after inner merge on date: {len(df)} (from {len(base)}; dropped {len(base) - len(df)})")
    if len(df) != 302:
        print(f"STOP: expected 302 rows in the first stage, got {len(df)}")
        return 1

    print("")
    print("--- first stage: topno ~ const + indprod + consdur + consnon + consserv + recession ---")
    print("estimator: OLS, all 302 months, nonrobust (classic) standard errors (C4)")
    print("regressors enter in levels, recession as 0/1, no trend, no logs, no lags")
    X = sm.add_constant(df[MACRO], has_constant="add")
    y = df["topno"]
    res = sm.OLS(y, X).fit()

    first_month = df["date"].min()
    last_month = df["date"].max()
    print(f"N = {int(res.nobs)}, df_resid = {res.df_resid:g}")
    print(f"sample: {first_month} .. {last_month}")
    print(f"R2 = {res.rsquared:.6f}   adj R2 = {res.rsquared_adj:.6f}")
    print("coefficients (nonrobust SE, t with df_resid):")
    tbl = pd.DataFrame(
        {
            "coef": res.params,
            "std_err": res.bse,
            "t": res.tvalues,
            "p_value": res.pvalues,
        }
    )
    print(tbl.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6}).to_string())

    gap = pd.Series(res.resid, index=df.index, name="gap")
    print("")
    print("--- residual = gap (raw OLS residual, index points, not rescaled - C6) ---")
    print(f"mean = {gap.mean():.3e} (should be 0), sd = {gap.std():.6f}, "
          f"min = {gap.min():.6f}, max = {gap.max():.6f}")
    may = df.loc[df["date"] == "2003-05-01"].index[0]
    print(
        "May 2003 (interpolated sentiment, used as is - C23): "
        f"topno={df.loc[may, 'topno']:.4f}, gap={gap.loc[may]:.6f}"
    )

    print("")
    print("--- output: first_stage.csv (long, one row per term) ---")
    rows = []
    for term in res.params.index:
        rows.append(
            {
                "term": term,
                "coef": res.params[term],
                "std_err": res.bse[term],
                "t": res.tvalues[term],
                "p_value": res.pvalues[term],
                "nobs": int(res.nobs),
                "r2": res.rsquared,
                "adj_r2": res.rsquared_adj,
                "sample_first_month": first_month,
                "sample_last_month": last_month,
                "cov_type": "nonrobust",
                "maxlags": "",
            }
        )
    table = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT_TABLE, index=False, encoding="utf-8", lineterminator="\n")
    print(f"rows written: {len(table)} -> {OUT_TABLE.name}")
    print(table.round({"coef": 4, "std_err": 4, "t": 4, "p_value": 6, "r2": 4, "adj_r2": 4}).to_string(index=False))

    print("")
    print("--- output: panel_gap.csv ---")
    panel = pd.DataFrame(
        {
            "date": df["date"],
            "topno": df["topno"],
            "gap": gap,
            "rmrf": df["rmrf"],
            "sent_o": df["sent_o"],
        }
    )
    panel.to_csv(OUT_PANEL, index=False, encoding="utf-8", lineterminator="\n")
    print(f"rows written: {len(panel)} -> {OUT_PANEL.name}")
    print(f"columns written: {', '.join(panel.columns)}")
    print("head:")
    print(panel.head(3).round(6).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
