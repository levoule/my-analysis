"""10_figures.py -- two figures for the post-hoc section (plan.md, 4 Dec 2026).

Figure 1: gap (step 02) over all 302 months, NBER recession months shaded,
          horizontal line at 0, axis labels with units.
Figure 2: gap_L12 (x) against rmrf (y) on the N = 290 Model 1 sample, with the
          Model 1 OLS line drawn from the coefficients in results/model1.csv.
Plain matplotlib defaults, no styles or custom colour themes, save only.
Approved choices: C24 (new script only), C25 (read-only raw access for
recession), C30 (C19-C21 apply).

Inputs:  data/derived/gap.csv           (date, gap)
         data/derived/model_panel.csv   (date, gap_L12, rmrf)
         data/raw/sentiment_monthly.csv (read only: recession)
         results/model1.csv             (read only: coef of const and gap_L12)
Outputs: results/fig_gap_timeseries.png
         results/fig_scatter_gapL12_rmrf.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GAP = PROJECT_ROOT / "data" / "derived" / "gap.csv"
PANEL = PROJECT_ROOT / "data" / "derived" / "model_panel.csv"
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
MODEL1 = PROJECT_ROOT / "results" / "model1.csv"
OUT_TS = PROJECT_ROOT / "results" / "fig_gap_timeseries.png"
OUT_SC = PROJECT_ROOT / "results" / "fig_scatter_gapL12_rmrf.png"

EXPECTED_ROWS = 302
EXPECTED_N = 290
RECESSION_MONTHS_IN_README = 31


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def require(path: Path) -> None:
    if not path.exists():
        stop(f"input not found: {path}")


def main() -> None:
    print(f"pandas {pd.__version__}, matplotlib {matplotlib.__version__}")
    print("no randomness in this script, no seed needed")
    print("save only: plt.show() is never called")

    for path in (GAP, PANEL, RAW, MODEL1):
        require(path)

    gap = pd.read_csv(GAP)
    gap["date"] = pd.to_datetime(gap["date"], errors="raise")
    gap = gap.sort_values("date").reset_index(drop=True)
    print(f"\nrows in gap.csv: {len(gap)} "
          f"({gap['date'].iloc[0]:%Y-%m} .. {gap['date'].iloc[-1]:%Y-%m})")
    if len(gap) != EXPECTED_ROWS:
        stop(f"gap.csv has {len(gap)} rows, expected {EXPECTED_ROWS}")

    raw = pd.read_csv(RAW)
    rec = raw[["dateofsurvey", "recession"]].copy()
    rec["date"] = pd.to_datetime(rec["dateofsurvey"], errors="raise")
    rec = rec.drop(columns="dateofsurvey")

    n_before = len(gap)
    df = gap.merge(rec, on="date", how="inner", validate="one_to_one")
    print(f"merge gap x raw[recession] on date (inner): rows {n_before} -> {len(df)}, "
          f"dropped {n_before - len(df)} (reason: none, both cover 1998-11 .. 2023-12)")
    if len(df) != EXPECTED_ROWS:
        stop("the figure 1 frame does not have 302 rows")

    n_rec = int(df["recession"].sum())
    print(f"recession months in the file: {n_rec} "
          f"(data/README.md states {RECESSION_MONTHS_IN_README})")
    if n_rec != RECESSION_MONTHS_IN_README:
        stop("the recession-month count does not match data/README.md")

    # contiguous runs of recession months, shaded for the full month
    runs = []
    start = None
    for _, row in df.iterrows():
        if row["recession"] == 1 and start is None:
            start = row["date"]
        elif row["recession"] == 0 and start is not None:
            runs.append((start, row["date"]))
            start = None
    if start is not None:
        runs.append((start, df["date"].iloc[-1] + pd.DateOffset(months=1)))
    print(f"contiguous recession runs: {len(runs)}; shaded months: "
          f"{sum((b.year - a.year) * 12 + (b.month - a.month) for a, b in runs)} "
          f"(should equal the {n_rec} printed above)")
    for a, b in runs:
        print(f"  {a:%Y-%m} .. {(b - pd.DateOffset(months=1)):%Y-%m}")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["date"], df["gap"], color="C0", linewidth=1.0,
            label="gap (index points)")
    for i, (a, b) in enumerate(runs):
        ax.axvspan(a, b, color="0.85", zorder=0,
                   label="NBER recession" if i == 0 else None)
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xlabel("Month")
    ax.set_ylabel("Gap (index points)")
    ax.set_title("Sentiment gap, 1998-11 to 2023-12")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUT_TS, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"\nfigure 1 written: {OUT_TS.relative_to(PROJECT_ROOT)} "
          f"({OUT_TS.stat().st_size} bytes)")

    panel = pd.read_csv(PANEL)
    panel["date"] = pd.to_datetime(panel["date"], errors="raise")
    print(f"\nrows in model_panel.csv: {len(panel)}")
    n_before = len(panel)
    sc = panel.dropna(subset=["gap_L12", "rmrf"]).reset_index(drop=True)
    print(f"scatter sample: rows {n_before} -> {len(sc)}, dropped {n_before - len(sc)} "
          f"(reason: gap_L12 is NaN for the first 12 months 1998-11 .. 1999-10)")
    if len(sc) != EXPECTED_N:
        stop(f"the scatter sample has {len(sc)} rows, expected {EXPECTED_N}")

    m1 = pd.read_csv(MODEL1).set_index("term")
    b0 = float(m1.loc["const", "coef"])
    b1 = float(m1.loc["gap_L12", "coef"])
    print(f"coefficients read from results/model1.csv: const = {b0:.15f}, "
          f"gap_L12 = {b1:.15f}")

    x_min = float(sc["gap_L12"].min())
    x_max = float(sc["gap_L12"].max())
    print(f"gap_L12 range in the sample: {x_min:.6f} .. {x_max:.6f}; "
          f"line endpoints: ({x_min:.6f}, {b0 + b1 * x_min:.6f}) and "
          f"({x_max:.6f}, {b0 + b1 * x_max:.6f})")

    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.scatter(sc["gap_L12"], sc["rmrf"], s=12, color="C0",
               label=f"months (N={len(sc)})")
    ax.plot([x_min, x_max], [b0 + b1 * x_min, b0 + b1 * x_max], color="C1",
            label=f"OLS: rmrf = {b0:.4f} + {b1:.4f} * gap_L12")
    ax.axhline(0.0, color="black", linewidth=0.6)
    ax.set_xlabel("gap at t-12 (index points)")
    ax.set_ylabel("rmrf at t (percent per month)")
    ax.set_title("Gap at t-12 vs market excess return at t, 1999-11 to 2023-12")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUT_SC, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"figure 2 written: {OUT_SC.relative_to(PROJECT_ROOT)} "
          f"({OUT_SC.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
