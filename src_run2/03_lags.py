"""03: build the 12-month lags by calendar merge and verify them against the data.

Reads data/derived_run2/panel_gap.csv (302 rows).
Writes data/derived_run2/model_panel.csv (302 rows; the two lag columns are NaN
for the first 12 months, C8).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IN = PROJECT_ROOT / "data" / "derived_run2" / "panel_gap.csv"
OUT = PROJECT_ROOT / "data" / "derived_run2" / "model_panel.csv"

SAMPLE_EXTRA = ["2008-09-01", "2020-03-01"]


def main() -> int:
    print("=== 03_lags.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - pure reshaping, no seed needed")
    print(f"input:  {IN}")
    print(f"output: {OUT}")

    if not IN.exists():
        print(f"STOP: missing input file {IN}")
        return 1

    base = pd.read_csv(IN, dtype={"date": str})
    base["date_dt"] = pd.to_datetime(base["date"])
    print("")
    print("--- input ---")
    print(f"rows read: {len(base)}, columns: {', '.join([c for c in base.columns if c != 'date_dt'])}")
    print(f"sample: {base['date'].min()} .. {base['date'].max()}")
    print(f"missing gap: {int(base['gap'].isna().sum())}, missing sent_o: {int(base['sent_o'].isna().sum())}")

    print("")
    print("--- lag construction (C7): calendar merge on date - 12 months ---")
    left = base[["date", "date_dt", "gap", "sent_o"]].copy()
    left["source_date"] = (left["date_dt"] - pd.DateOffset(months=12)).dt.strftime("%Y-%m-%d")
    right = base[["date", "gap", "sent_o"]].rename(
        columns={"date": "source_date", "gap": "gap_L12", "sent_o": "sent_o_L12"}
    )
    lagged = left.merge(right, on="source_date", how="left", validate="one_to_one")
    print(f"rows after left merge: {len(lagged)} (from {len(base)}; every row keeps its source date)")

    matched = lagged["gap_L12"].notna()
    d0 = pd.to_datetime(lagged.loc[matched, "date"])
    d1 = pd.to_datetime(lagged.loc[matched, "source_date"])
    months_diff = (d0.dt.year - d1.dt.year) * 12 + (d0.dt.month - d1.dt.month)
    day_ok = d0.dt.day.eq(d1.dt.day)
    print("verification that every match is exactly 12 months:")
    print(f"  matched rows: {int(matched.sum())}")
    print(f"  rows with (year,month) difference == 12: {int(months_diff.eq(12).sum())}")
    print(f"  rows with identical day-of-month: {int(day_ok.sum())}")
    print(f"  rows with a difference != 12 months: {int(months_diff.ne(12).sum())}")
    print(f"  rows with sent_o_L12 missing but gap_L12 present: "
          f"{int((lagged['gap_L12'].notna() & lagged['sent_o_L12'].isna()).sum())}")
    if months_diff.ne(12).any() or not day_ok.all():
        print("STOP: a lag match is not exactly 12 months")
        return 1

    panel = base[["date", "topno", "gap", "rmrf", "sent_o"]].merge(
        lagged[["date", "gap_L12", "sent_o_L12"]], on="date", how="left", validate="one_to_one"
    )

    print("")
    print("--- rows before and after (C8: all 302 rows kept, lags NaN for the first 12) ---")
    print(f"rows before: {len(panel)}")
    print(f"rows with a non-missing gap_L12: {int(panel['gap_L12'].notna().sum())}")
    print(f"rows dropped by a lag: {int(panel['gap_L12'].isna().sum())}")
    dropped = panel.loc[panel["gap_L12"].isna(), "date"].tolist()
    first12 = panel["date"].head(12).tolist()
    print(f"the {len(dropped)} months without a lagged value: {', '.join(dropped)}")
    print(f"these are exactly the first 12 months of the sample: {dropped == first12}")
    if dropped != first12:
        print("STOP: the dropped months are not the first 12 months")
        return 1

    print("")
    print("--- lag check against the data (AGENTS.md): lagged value next to the source value at t-12 ---")
    lookup_gap = dict(zip(base["date"], base["gap"]))
    lookup_sent = dict(zip(base["date"], base["sent_o"]))
    matched_dates = panel.loc[panel["gap_L12"].notna(), "date"].tolist()
    sample_dates = matched_dates[:3] + [d for d in SAMPLE_EXTRA if d in matched_dates] + matched_dates[-1:]
    rows = []
    for d in sample_dates:
        sd = (pd.Timestamp(d) - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
        lag_val = float(panel.loc[panel["date"] == d, "gap_L12"].iloc[0])
        src_val = float(lookup_gap[sd])
        rows.append(
            {
                "date": d,
                "gap_L12": lag_val,
                "source_date": sd,
                "gap_at_source": src_val,
                "equal": lag_val == src_val,
            }
        )
    print("gap_L12 (merged) vs gap at t-12 (direct lookup in panel_gap.csv):")
    print(pd.DataFrame(rows).round(6).to_string(index=False))

    rows = []
    for d in matched_dates[:3]:
        sd = (pd.Timestamp(d) - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
        lag_val = float(panel.loc[panel["date"] == d, "sent_o_L12"].iloc[0])
        src_val = float(lookup_sent[sd])
        rows.append(
            {
                "date": d,
                "sent_o_L12": lag_val,
                "source_date": sd,
                "sent_o_at_source": src_val,
                "equal": lag_val == src_val,
            }
        )
    print("sent_o_L12 (merged) vs sent_o at t-12 (direct lookup in panel_gap.csv):")
    print(pd.DataFrame(rows).round(6).to_string(index=False))

    bad_gap = 0
    bad_sent = 0
    for d, g, s in zip(panel["date"], panel["gap_L12"], panel["sent_o_L12"]):
        if pd.isna(g):
            continue
        sd = (pd.Timestamp(d) - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
        if lookup_gap[sd] != g:
            bad_gap += 1
        if lookup_sent[sd] != s:
            bad_sent += 1
    print(f"independent re-check of all {len(matched_dates)} lagged rows by date lookup: "
          f"gap mismatches = {bad_gap}, sent_o mismatches = {bad_sent}")
    if bad_gap or bad_sent:
        print("STOP: a lagged value does not equal the source value at t-12")
        return 1

    est = panel.loc[panel["gap_L12"].notna(), "date"]
    print("")
    print("--- estimation sample ---")
    print(f"first month: {est.min()}, last month: {est.max()}, N = {len(est)}")
    if len(est) != 290 or est.min() != "1999-11-01" or est.max() != "2023-12-01":
        print("STOP: estimation sample is not 1999-11 .. 2023-12 with N = 290")
        return 1

    panel.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(panel)} -> {OUT.name}")
    print(f"columns written: {', '.join(panel.columns)}")
    print("rows around the lag boundary (rows 10-14):")
    print(panel.iloc[9:14].round(6).to_string(index=False))
    print("last row:")
    print(panel.tail(1).round(6).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
