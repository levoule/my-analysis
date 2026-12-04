"""01_build_panel.py -- build the base panel: topno, rmrf, sent_o.

Implements plan.md §Variables 1 (topno, all 302 months) and carries rmrf and
sent_o forward for §Variables 4 and §Test.
Approved choices: C1 (only 01 reads data/raw/), C2 (four columns only),
C3 (ISO dates), C20 (paths from __file__), C21 (output format),
C23 (interpolated May 2003 used as is, flagged only).

Input:  data/raw/sentiment_monthly.csv   (read only, never written)
Output: data/derived/panel_base.csv      (date, topno, rmrf, sent_o)
"""

from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
OUT = PROJECT_ROOT / "data" / "derived" / "panel_base.csv"

EXPECTED_ROWS = 302
USED = ["dateofsurvey", "sentiment_topthird", "sentiment_nostock", "rmrf", "sent_o"]


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    if not RAW.exists():
        stop(f"input not found: {RAW}")
    if not OUT.parent.exists():
        stop(f"output folder not found: {OUT.parent}")

    raw = pd.read_csv(RAW)
    print(f"\nrows read: {len(raw)}, columns: {raw.shape[1]}")

    missing_cols = [c for c in USED if c not in raw.columns]
    if missing_cols:
        stop(f"columns missing from raw file: {missing_cols}")

    df = raw[USED].copy()
    df["dateofsurvey"] = pd.to_datetime(df["dateofsurvey"], errors="raise")
    df = df.sort_values("dateofsurvey").reset_index(drop=True)

    # --- checks on the input, before anything is built -------------------
    first, last = df["dateofsurvey"].iloc[0], df["dateofsurvey"].iloc[-1]
    print(f"first month: {first:%Y-%m}, last month: {last:%Y-%m}")

    expected_months = pd.date_range(first, last, freq="MS")
    print(f"months present: {len(df)}, months between first and last: "
          f"{len(expected_months)} (expected {EXPECTED_ROWS})")
    if len(df) != EXPECTED_ROWS:
        stop(f"expected {EXPECTED_ROWS} rows, found {len(df)}")
    if not df["dateofsurvey"].equals(pd.Series(expected_months, name="dateofsurvey")):
        stop("dates are not one row per calendar month with no gaps")

    dupes = int(df["dateofsurvey"].duplicated().sum())
    print(f"duplicate dates: {dupes}")
    if dupes:
        stop("duplicate dates in raw file")

    print("missing values in used columns:")
    for col in USED:
        n_missing = int(df[col].isna().sum())
        print(f"  {col}: {n_missing}")
        if n_missing:
            stop(f"missing values in {col}")

    # --- plan.md §Variables 1 -------------------------------------------
    df["topno"] = df["sentiment_topthird"] - df["sentiment_nostock"]
    print("\ntopno = sentiment_topthird - sentiment_nostock  (plan.md §Variables 1)")
    print(f"  mean={df['topno'].mean():.4f}  sd={df['topno'].std():.4f}  "
          f"min={df['topno'].min():.4f}  max={df['topno'].max():.4f}")

    # C23: the May 2003 sentiment values are interpolated in the raw file.
    may03 = df.loc[df["dateofsurvey"] == pd.Timestamp("2003-05-01")].iloc[0]
    print(f"  2003-05 (C23): sentiment_topthird={may03['sentiment_topthird']:.4f}, "
          f"sentiment_nostock={may03['sentiment_nostock']:.4f}, "
          f"topno={may03['topno']:.4f}")
    print("  2003-05 inputs are interpolated, not survey observations "
          "(data/README.md); used as is")

    # --- write -----------------------------------------------------------
    out = pd.DataFrame({
        "date": df["dateofsurvey"].dt.strftime("%Y-%m-%d"),
        "topno": df["topno"],
        "rmrf": df["rmrf"],
        "sent_o": df["sent_o"],
    })
    if out.isna().any().any():
        stop("NaN in the output panel")
    if len(out) != EXPECTED_ROWS:
        stop(f"output has {len(out)} rows, expected {EXPECTED_ROWS}")

    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")


if __name__ == "__main__":
    main()
