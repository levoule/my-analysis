"""03_build_lags.py -- build gap_L12 and sent_o_L12 by calendar lag.

Implements plan.md §Variables 3 and 4: gap and sent_o from 12 months earlier,
matched month t-12 to month t. The first 12 months have no lagged value and
drop out; the number of rows before and after is printed.
Approved choices: C3 (ISO dates), C7 (calendar merge on date - 12 months, with
verification that every match is exactly 12 months), C8 (keep all 302 rows,
lag columns NaN for the first 12), C20 (paths from __file__), C21 (output format).

The lag is checked against the data, not against its own construction
(AGENTS.md, Data): the lagged value is printed next to the source value at
t-12 read back from gap.csv / panel_base.csv, and the dropped months must be
the first 12 months of the file.

Inputs:  data/derived/panel_base.csv   (date, topno, rmrf, sent_o)
         data/derived/gap.csv          (date, topno, gap)
Output:  data/derived/model_panel.csv  (date, rmrf, gap, gap_L12, sent_o,
                                       sent_o_L12, lag_date)
"""

from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "panel_base.csv"
GAP = PROJECT_ROOT / "data" / "derived" / "gap.csv"
OUT = PROJECT_ROOT / "data" / "derived" / "model_panel.csv"

EXPECTED_ROWS = 302
LAG_MONTHS = 12
EXPECTED_LAGGED_ROWS = EXPECTED_ROWS - LAG_MONTHS


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def require(path: Path) -> None:
    if not path.exists():
        stop(f"input not found: {path}")


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    require(PANEL)
    require(GAP)

    panel = pd.read_csv(PANEL)
    panel["date"] = pd.to_datetime(panel["date"], errors="raise")
    print(f"\nrows in panel_base.csv: {len(panel)}")

    gap = pd.read_csv(GAP)
    gap["date"] = pd.to_datetime(gap["date"], errors="raise")
    print(f"rows in gap.csv: {len(gap)}")

    n_before = len(panel)
    df = panel.merge(gap[["date", "gap"]], on="date", how="inner",
                     validate="one_to_one")
    n_after = len(df)
    print(f"merge panel_base x gap on date (inner): rows {n_before} -> {n_after}, "
          f"dropped {n_before - n_after} (reason: "
          f"{'none, both files have the same 302 months' if n_before == n_after else 'unmatched dates'})")
    if n_after != EXPECTED_ROWS:
        stop(f"merged sample has {n_after} rows, expected {EXPECTED_ROWS}")
    df = df.sort_values("date").reset_index(drop=True)

    # --- plan.md §Variables 3 and 4: calendar lag of 12 months -----------
    # lag_src is keyed by its own month; the value columns stay with that month.
    lag_src = df[["date", "gap", "sent_o"]].rename(
        columns={"date": "lag_date", "gap": "gap_L12", "sent_o": "sent_o_L12"})

    print(f"\nlag rule: match month t to month t-{LAG_MONTHS} on the calendar "
          f"(C7: merge on date - {LAG_MONTHS} months)")
    df["lag_date"] = df["date"] - pd.DateOffset(months=LAG_MONTHS)

    n_before = len(df)
    df = df.merge(lag_src, on="lag_date", how="left", validate="one_to_one")
    n_after = len(df)
    print(f"merge on lag_date (left): rows {n_before} -> {n_after}, "
          f"dropped {n_before - n_after} (reason: left join keeps every month)")

    matched = df["gap_L12"].notna()
    # A left join on a common key keeps the left key value for unmatched rows,
    # so lag_date is never NaN here; mark the 12 months with no source month.
    df.loc[~matched, "lag_date"] = pd.NaT
    n_matched = int(matched.sum())
    print(f"lag matches found: {n_matched}/{EXPECTED_LAGGED_ROWS}")

    # --- check 1 (key sanity, not a data check): 12 months apart ----------
    months_apart = (
        (df.loc[matched, "date"].dt.year - df.loc[matched, "lag_date"].dt.year) * 12
        + (df.loc[matched, "date"].dt.month - df.loc[matched, "lag_date"].dt.month)
    )
    days_apart = (df.loc[matched, "date"] - df.loc[matched, "lag_date"]).dt.days
    print(f"check 1 (key): all matches exactly {LAG_MONTHS} months apart: "
          f"{bool((months_apart == LAG_MONTHS).all())}; "
          f"days apart min={int(days_apart.min())} max={int(days_apart.max())}")
    if not (months_apart == LAG_MONTHS).all():
        stop("a lag match is not exactly 12 months apart")

    # --- check 2: the dropped months are the first 12 months -------------
    dropped = df.loc[~matched, "date"]
    first_months = df["date"].iloc[:LAG_MONTHS]
    print(f"check 2: months dropped: {len(dropped)} "
          f"({dropped.iloc[0]:%Y-%m} .. {dropped.iloc[-1]:%Y-%m}); "
          f"exactly the first {LAG_MONTHS} months of the file: "
          f"{bool(dropped.reset_index(drop=True).equals(first_months.reset_index(drop=True)))}")
    if len(dropped) != LAG_MONTHS:
        stop(f"{len(dropped)} months dropped, expected {LAG_MONTHS}")
    if not dropped.reset_index(drop=True).equals(first_months.reset_index(drop=True)):
        stop("the dropped months are not the first 12 months")

    n_missing_sent_o = int(df["sent_o_L12"].isna().sum())
    print(f"rows dropped for sent_o_L12: {n_missing_sent_o - len(dropped)} additional "
          f"(reason: {'none, sent_o exists at every t-12' if n_missing_sent_o == len(dropped) else 'missing sent_o at t-12'})")
    if n_missing_sent_o != len(dropped):
        stop("sent_o_L12 has a different missing pattern from gap_L12")

    # --- check 3: the value must equal the source series at t-12 ---------
    gap_by_date = gap.set_index("date")["gap"]
    sent_o_by_date = panel.set_index("date")["sent_o"]
    expected_gap = df["lag_date"].map(gap_by_date)
    diff_gap = (df["gap_L12"] - expected_gap).abs().max()
    print(f"check 3a: max |gap_L12 - gap@(date-{LAG_MONTHS}m) from gap.csv| = "
          f"{diff_gap:.3e} over {n_matched} matched rows")
    if not (diff_gap == 0):
        stop("gap_L12 does not equal gap at t-12 from gap.csv")

    expected_sent_o = df["lag_date"].map(sent_o_by_date)
    diff_sent_o = (df["sent_o_L12"] - expected_sent_o).abs().max()
    print(f"check 3b: max |sent_o_L12 - sent_o@(date-{LAG_MONTHS}m) from "
          f"panel_base.csv| = {diff_sent_o:.3e} over {n_matched} matched rows")
    if not (diff_sent_o == 0):
        stop("sent_o_L12 does not equal sent_o at t-12 from panel_base.csv")

    # --- check 4: independent positional cross-check ---------------------
    positional = df["gap"].shift(LAG_MONTHS)
    diff_pos = (df["gap_L12"] - positional).abs().max()
    print(f"check 4: max |gap_L12 - gap.shift({LAG_MONTHS})| = {diff_pos:.3e} "
          f"(valid because the file has no month gaps)")
    if not (diff_pos == 0):
        stop("calendar lag and positional shift disagree")

    # --- AGENTS.md: lagged value next to the source value at t-k ---------
    print(f"\nsample rows: lagged value next to the source value at t-{LAG_MONTHS}")
    print(f"{'row':>4} {'date':<12} {'lag_date':<12} {'gap_L12':>12} "
          f"{'gap@t-12':>12} {'diff':>10} {'sent_o_L12':>11} {'sent_o@t-12':>12}")
    sample_idx = [0, LAG_MONTHS - 1, LAG_MONTHS, LAG_MONTHS + 1,
                  len(df) // 2, len(df) - 1]
    for i in sample_idx:
        r = df.iloc[i]
        g_src = gap_by_date.get(r["lag_date"], float("nan"))
        s_src = sent_o_by_date.get(r["lag_date"], float("nan"))
        g_lag = r["gap_L12"]
        d = g_lag - g_src
        print(f"{i + 1:>4} {r['date']:%Y-%m-%d}   "
              f"{(r['lag_date'].strftime('%Y-%m-%d') if pd.notna(r['lag_date']) else 'NaT'):<12} "
              f"{g_lag:>12.6f} {g_src:>12.6f} {d:>10.1e} "
              f"{r['sent_o_L12']:>11.6f} {s_src:>12.6f}")

    sample = df.loc[matched, "date"]
    print(f"\nestimation sample: {sample.iloc[0]:%Y-%m} .. {sample.iloc[-1]:%Y-%m}, "
          f"N = {len(sample)}")
    if len(sample) != EXPECTED_LAGGED_ROWS:
        stop(f"estimation sample has {len(sample)} rows, expected {EXPECTED_LAGGED_ROWS}")

    # --- write (C8: all 302 rows, lags NaN for the first 12) -------------
    out = pd.DataFrame({
        "date": df["date"].dt.strftime("%Y-%m-%d"),
        "rmrf": df["rmrf"],
        "gap": df["gap"],
        "gap_L12": df["gap_L12"],
        "sent_o": df["sent_o"],
        "sent_o_L12": df["sent_o_L12"],
        "lag_date": df["lag_date"].dt.strftime("%Y-%m-%d"),
    })
    if len(out) != EXPECTED_ROWS:
        stop(f"output has {len(out)} rows, expected {EXPECTED_ROWS}")
    if int(out["gap_L12"].isna().sum()) != LAG_MONTHS:
        stop("unexpected number of missing gap_L12 values in the output")

    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} "
          f"({len(dropped)} rows carry NaN in the two lag columns) -> "
          f"{OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")
    print(f"missing in output: gap_L12 {int(out['gap_L12'].isna().sum())}, "
          f"sent_o_L12 {int(out['sent_o_L12'].isna().sum())}, "
          f"rmrf {int(out['rmrf'].isna().sum())}, "
          f"gap {int(out['gap'].isna().sum())}")


if __name__ == "__main__":
    main()
