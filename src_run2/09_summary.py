"""09: summary table. Reads only files in results_run2/ and writes summary_run2.csv.

No number in the summary is computed here; every value is copied from a results file
so the final table can be traced to the script that produced it.
"""

import sys
from pathlib import Path

import pandas as pd
from pandas.api.types import is_bool, is_float, is_integer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS = PROJECT_ROOT / "results_run2"
OUT = RESULTS / "summary_run2.csv"

FILES = [
    "first_stage.csv",
    "model1.csv",
    "model2.csv",
    "model1_ols.csv",
    "adf.csv",
    "decision.csv",
]


def fmt(v):
    if is_bool(v):
        return "yes" if bool(v) else "no"
    if is_integer(v):
        return str(int(v))
    if is_float(v):
        return f"{v:.6f}"
    return str(v)


def main() -> int:
    print("=== 09_summary.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print("randomness: none - reporting only, no seed needed")

    print("")
    print("--- inputs (all in results_run2/) ---")
    data = {}
    for name in FILES:
        p = RESULTS / name
        if not p.exists():
            print(f"STOP: missing results file {p}")
            return 1
        data[name] = pd.read_csv(p)
        print(f"  {name}: {len(data[name])} rows, columns: {', '.join(data[name].columns)}")

    fs = data["first_stage.csv"]
    m1 = data["model1.csv"]
    m2 = data["model2.csv"]
    rob = data["model1_ols.csv"]
    adf = data["adf.csv"]
    dec = data["decision.csv"]

    rows = []

    def add(block, item, value, source):
        rows.append({"block": block, "item": item, "value": fmt(value), "source_file": source})

    # first stage
    add("first_stage", "r2", fs["r2"].iloc[0], "first_stage.csv")
    add("first_stage", "adj_r2", fs["adj_r2"].iloc[0], "first_stage.csv")
    add("first_stage", "nobs", fs["nobs"].iloc[0], "first_stage.csv")
    add("first_stage", "sample_first_month", fs["sample_first_month"].iloc[0], "first_stage.csv")
    add("first_stage", "sample_last_month", fs["sample_last_month"].iloc[0], "first_stage.csv")
    for _, r in fs.iterrows():
        add("first_stage", f"coef[{r['term']}]", r["coef"], "first_stage.csv")
        add("first_stage", f"p_value[{r['term']}]", r["p_value"], "first_stage.csv")

    # models
    for block, df, src in (("model1", m1, "model1.csv"), ("model2", m2, "model2.csv")):
        for _, r in df.iterrows():
            add(block, f"coef[{r['term']}]", r["coef"], src)
            add(block, f"std_err[{r['term']}]", r["std_err"], src)
            add(block, f"p_value[{r['term']}]", r["p_value"], src)
        add(block, "r2", df["r2"].iloc[0], src)
        add(block, "adj_r2", df["adj_r2"].iloc[0], src)
        add(block, "nobs", df["nobs"].iloc[0], src)
        add(block, "cov_type", df["cov_type"].iloc[0], src)
        add(block, "maxlags", df["maxlags"].iloc[0], src)
    add("model2", "corr(gap_L12, sent_o_L12)", m2["corr_gap_L12_sent_o_L12"].iloc[0], "model2.csv")

    # robustness
    for _, r in rob.iterrows():
        add("robustness_ols", f"std_err[{r['term']}]", r["std_err"], "model1_ols.csv")
        add("robustness_ols", f"p_value[{r['term']}]", r["p_value"], "model1_ols.csv")
        add("robustness_ols", f"se_nw[{r['term']}]", r["se_nw"], "model1_ols.csv")
        add("robustness_ols", f"se_ratio_ols_over_nw[{r['term']}]", r["se_ratio_ols_over_nw"],
            "model1_ols.csv")
    add("robustness_ols", "max_abs_delta_coef", rob["max_abs_delta_coef"].iloc[0], "model1_ols.csv")

    # ADF
    for _, r in adf.iterrows():
        add("adf", f"stat[{r['series']}]", r["adf_stat"], "adf.csv")
        add("adf", f"p_value[{r['series']}]", r["p_value"], "adf.csv")
        add("adf", f"lags_used[{r['series']}]", r["lags_used"], "adf.csv")
        add("adf", f"nobs[{r['series']}]", r["nobs"], "adf.csv")
        add("adf", f"reject_5pct[{r['series']}]", r["reject_5pct"], "adf.csv")

    # decision
    for _, r in dec.iterrows():
        add("decision", f"decision[{r['label']}]", r["decision"], "decision.csv")
        add("decision", f"coef[{r['label']}]", r["coef"], "decision.csv")
        add("decision", f"p_value[{r['label']}]", r["p_value"], "decision.csv")

    table = pd.DataFrame(rows)

    print("")
    print("--- consistency check: decision.csv vs model files ---")
    ok = True
    for label, src_df, src in (("headline", m1, "model1.csv"), ("second question", m2, "model2.csv")):
        d = dec.loc[dec["label"] == label].iloc[0]
        s = src_df.loc[src_df["term"] == "gap_L12"].iloc[0]
        same = float(d["coef"]) == float(s["coef"]) and float(d["p_value"]) == float(s["p_value"])
        ok = ok and same
        print(f"  {label}: coef and p match {src}: {same}")
    if not ok:
        print("STOP: decision.csv does not match the model files")
        return 1

    table.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(table)} -> {OUT.name}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
