"""01: build data/derived_run2/panel_base.csv from data/raw/sentiment_monthly.csv.

Reads only data/raw/sentiment_monthly.csv.
Writes date, topno, rmrf, sent_o for all 302 months (C2).
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
DERIVED = PROJECT_ROOT / "data" / "derived_run2"
OUT = DERIVED / "panel_base.csv"


def main() -> int:
    print("=== 01_build_panel.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - no fitting, no resampling, no seed needed")
    print(f"input:  {RAW}")
    print(f"output: {OUT}")

    if not RAW.exists():
        print(f"STOP: missing input file {RAW}")
        return 1

    raw = pd.read_csv(RAW, parse_dates=["dateofsurvey"])
    print("")
    print("--- input checks ---")
    print(f"rows read: {len(raw)}, columns: {len(raw.columns)}")
    print(
        f"date range: {raw['dateofsurvey'].min():%Y-%m-%d} .. "
        f"{raw['dateofsurvey'].max():%Y-%m-%d}"
    )
    print(f"duplicate dates: {int(raw['dateofsurvey'].duplicated().sum())}")
    months = raw["dateofsurvey"].dt.to_period("M").astype("int64")
    print(f"month gaps (non-consecutive months): {int(months.diff().dropna().ne(1).sum())}")
    print(f"missing cells in whole file: {int(raw.isna().sum().sum())}")

    used = ["sentiment_topthird", "sentiment_nostock", "rmrf", "sent_o"]
    print(f"columns used: {', '.join(used)}")
    print(f"missing cells in used columns: {int(raw[used].isna().sum().sum())}")

    panel = pd.DataFrame(
        {
            "date": raw["dateofsurvey"].dt.strftime("%Y-%m-%d"),
            "topno": raw["sentiment_topthird"] - raw["sentiment_nostock"],
            "rmrf": raw["rmrf"],
            "sent_o": raw["sent_o"],
        }
    )

    print("")
    print("--- built variables ---")
    print("topno = sentiment_topthird - sentiment_nostock (index points, not rescaled)")
    print("describe (4dp):")
    print(panel[["topno", "rmrf", "sent_o"]].describe().round(4).to_string())

    r_may = raw.loc[raw["dateofsurvey"] == pd.Timestamp("2003-05-01")].iloc[0]
    r_oct = raw.loc[raw["dateofsurvey"] == pd.Timestamp("2017-10-01")].iloc[0]
    print("")
    print("known data issues, values kept as is (evidence only, no cleaning):")
    print(
        "  2003-05-01 sentiment interpolated (mean of Apr and Jun 2003): "
        f"topthird={r_may['sentiment_topthird']}, nostock={r_may['sentiment_nostock']}, "
        f"topno={r_may['sentiment_topthird'] - r_may['sentiment_nostock']:.4f}"
    )
    print(
        f"  2017-10-01 sent_o == sent == {r_oct['sent_o']} "
        "(possible copy error, flagged in data/README.md)"
    )

    if len(panel) != 302:
        print(f"STOP: expected 302 rows, built {len(panel)}")
        return 1

    DERIVED.mkdir(parents=True, exist_ok=True)
    panel.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")

    print("")
    print("--- output ---")
    print(f"rows written: {len(panel)} -> {OUT.name}")
    print(f"columns written: {', '.join(panel.columns)}")
    print("head:")
    print(panel.head(3).round(6).to_string(index=False))
    print("tail:")
    print(panel.tail(3).round(6).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
