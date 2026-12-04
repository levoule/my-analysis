"""09_robustness.py -- post-hoc robustness checks R1-R7 (plan.md, added 4 Dec 2026).

Status: post-hoc, added after the main result was known. These checks are
reported as robustness and limitations only; they do not change the decision
rule and do not touch any file made by steps 01-08.
Approved choices: C24 (new script only), C25 (model_panel.csv, gap.csv, and
read-only access to the raw file for the five first-stage regressors and
recession), C26 (every lag by calendar merge on date - h months, checked
against the data), C27 (Newey-West exactly as C10/C11, only maxlags changing
in R1; HC1 and OLS also with use_t=True), C28 (long-format CSV), C29 (R4/R5
loops printed), C30 (C19-C21 apply).

Inputs:  data/derived/model_panel.csv   (date, rmrf, gap, gap_L12, sent_o, sent_o_L12)
         data/derived/gap.csv           (date, topno, gap)
         data/raw/sentiment_monthly.csv (read only: five macro columns, recession)
         results/model1.csv             (read only, R1 cross-check)
Output:  results/robustness.csv
"""

from pathlib import Path

import pandas as pd
import statsmodels
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import weights_bartlett

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PANEL = PROJECT_ROOT / "data" / "derived" / "model_panel.csv"
GAP = PROJECT_ROOT / "data" / "derived" / "gap.csv"
RAW = PROJECT_ROOT / "data" / "raw" / "sentiment_monthly.csv"
MODEL1 = PROJECT_ROOT / "results" / "model1.csv"
OUT = PROJECT_ROOT / "results" / "robustness.csv"

EXPECTED_ROWS = 302
MACRO = ["indprod", "consdur", "consnon", "consserv", "recession"]
WINDOW_START = pd.Timestamp("1999-11-01")
WINDOW_END = pd.Timestamp("2023-12-01")
HORIZONS = [1, 3, 6, 9, 12, 18, 24]
NW_LAGS = 12
MIN_WINDOW = 60
COLUMNS = ["check", "spec", "term", "coef", "se", "tvalue", "pvalue", "nobs",
           "r2", "sample_first_month", "sample_last_month", "cov_type",
           "maxlags", "value", "note"]


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def require(path: Path) -> None:
    if not path.exists():
        stop(f"input not found: {path}")


def blank_row(check: str, spec: str, note: str) -> dict:
    row = {c: "" for c in COLUMNS}
    row["check"] = check
    row["spec"] = spec
    row["note"] = note
    return row


# ---------------------------------------------------------------------------
# lag block (C26, AGENTS.md Data)
# ---------------------------------------------------------------------------
def build_and_check_lag(df, col, h, source_map, source_label):
    """Calendar lag by h months, with the checks required by C26/AGENTS.md."""
    lag_name = f"{col}_L{h}"
    print(f"\n--- lag block: {col} at t-{h} -> {lag_name} "
          f"(C26: calendar merge on date - {h} months) ---")

    work = df.sort_values("date").reset_index(drop=True).copy()
    src = work[["date", col]].rename(columns={"date": "lag_date", col: lag_name})
    n_before = len(work)
    work["lag_date"] = work["date"] - pd.DateOffset(months=h)
    work = work.merge(src, on="lag_date", how="left", validate="one_to_one")
    n_after = len(work)
    print(f"merge on lag_date (left): rows {n_before} -> {n_after}, dropped "
          f"{n_before - n_after} (reason: a left join on the calendar keeps every month)")
    if n_after != n_before:
        stop("the left lag merge changed the row count")
    work = work.sort_values("date").reset_index(drop=True)

    matched = work[lag_name].notna()
    work.loc[~matched, "lag_date"] = pd.NaT
    n_matched = int(matched.sum())
    src_valid = work.loc[work[col].notna(), "date"].reset_index(drop=True)
    src_missing = work.loc[work[col].isna(), "date"].reset_index(drop=True)
    first_h = src_valid.iloc[:h].reset_index(drop=True)
    dropped = work.loc[~matched, "date"].reset_index(drop=True)
    expected_dropped = pd.concat([src_missing, first_h]).sort_values().reset_index(drop=True)

    print(f"rows with a lagged value: {n_matched}; rows dropped: {len(dropped)} "
          f"({len(src_missing)} months with no source value + the first {min(h, len(src_valid))} "
          f"months of the source series)")
    if len(dropped):
        print(f"  dropped months: {dropped.iloc[0]:%Y-%m} .. {dropped.iloc[-1]:%Y-%m}")

    # check 1: key sanity -- every match exactly h months apart
    months_apart = ((work.loc[matched, "date"].dt.year - work.loc[matched, "lag_date"].dt.year) * 12
                    + (work.loc[matched, "date"].dt.month - work.loc[matched, "lag_date"].dt.month))
    ok1 = bool((months_apart == h).all())
    print(f"check 1 (key): every match exactly {h} months apart: {ok1} "
          f"(min={int(months_apart.min())}, max={int(months_apart.max())})")
    if not ok1:
        stop(f"a lag match is not exactly {h} months apart")

    # check 2: dropped rows are the missing-source months plus the first h
    # months of the source series
    ok2 = bool(dropped.equals(expected_dropped))
    print(f"check 2 (drop): dropped months are exactly (months with no source value) "
          f"+ (the first {h} months of the source series): {ok2}")
    if not ok2:
        stop("the dropped months are not the first h months of the source series")

    # check 3: the value equals the source value at t-h, read back from the file
    expected_val = work["lag_date"].map(source_map)
    d3 = (work[lag_name] - expected_val).abs().max()
    print(f"check 3 (value): max |{lag_name} - {col}@(t-{h}) read back from "
          f"{source_label}| = {d3:.3e} over {n_matched} rows")
    if not (d3 == 0):
        stop(f"{lag_name} does not equal {col} at t-{h} from {source_label}")

    # check 4: independent positional cross-check (valid: no month gaps)
    positional = work[col].shift(h)
    d4 = (work[lag_name] - positional).abs().max()
    print(f"check 4 (positional): max |{lag_name} - {col}.shift({h})| = {d4:.3e} "
          f"(valid: the file has no month gaps)")
    if not (d4 == 0):
        stop("the calendar lag and the positional shift disagree")

    # check 6: direction -- show the source value before and after t
    pos_list = list(work.index[matched])
    i0 = pos_list[0]
    t0 = work["date"].iloc[i0]
    v_minus = source_map.get(t0 - pd.DateOffset(months=h), float("nan"))
    v_zero = source_map.get(t0, float("nan"))
    v_plus = source_map.get(t0 + pd.DateOffset(months=h), float("nan"))
    print(f"check 5 (direction): t={t0:%Y-%m}: {col}(t-{h})={v_minus:.6f}, "
          f"{col}(t)={v_zero:.6f}, {col}(t+{h})={v_plus:.6f} -> "
          f"{lag_name}(t)={work[lag_name].iloc[i0]:.6f}")
    print(f"  first source month in the series: {src_valid.iloc[0]:%Y-%m}; "
          f"the first match uses source month "
          f"{work['lag_date'].iloc[i0]:%Y-%m}")

    print(f"  sample rows: lagged value next to the source value at t-{h}")
    print(f"  {'date':<9} {'lag_date':<9} {'lagged':>12} {'source@t-h':>12} "
          f"{'diff':>10} {'source@t':>12}")
    picks = [pos_list[0],
             pos_list[min(1, len(pos_list) - 1)],
             pos_list[len(pos_list) // 2],
             pos_list[-1]]
    for i in picks:
        r = work.iloc[i]
        s = source_map.get(r["lag_date"], float("nan"))
        print(f"  {r['date']:%Y-%m}    {r['lag_date']:%Y-%m}    "
              f"{r[lag_name]:>12.6f} {s:>12.6f} {r[lag_name] - s:>10.1e} "
              f"{r[col]:>12.6f}")

    return work, lag_name


# ---------------------------------------------------------------------------
# covariance read-back and one regression block
# ---------------------------------------------------------------------------
def print_cov(res) -> None:
    if res.cov_type == "HAC":
        wf = res.cov_kwds.get("weights_func")
        print(f"  cov options read back: cov_type={res.cov_type!r}, "
              f"maxlags={res.cov_kwds.get('maxlags')!r}, "
              f"kernel={getattr(wf, '__name__', None)!r}, "
              f"use_correction={res.cov_kwds.get('use_correction')!r}, "
              f"use_t={res.use_t!r}, df_resid={int(res.df_resid)}")
    else:
        print(f"  cov options read back: cov_type={res.cov_type!r}, "
              f"cov_kwds={res.cov_kwds!r}, use_t={res.use_t!r}, "
              f"df_resid={int(res.df_resid)}")


def assert_cov(res, cov_type: str, maxlags) -> None:
    if res.cov_type != cov_type:
        stop(f"cov_type read back is {res.cov_type!r}, requested {cov_type!r}")
    if bool(res.use_t) is not True:
        stop(f"use_t read back is {res.use_t!r}, requested True")
    if cov_type == "HAC":
        wf = res.cov_kwds.get("weights_func")
        if getattr(wf, "__name__", None) != "weights_bartlett":
            stop("the HAC kernel read back is not weights_bartlett")
        if res.cov_kwds.get("maxlags") != maxlags:
            stop(f"maxlags read back is {res.cov_kwds.get('maxlags')!r}, "
                 f"requested {maxlags!r}")
        if bool(res.cov_kwds.get("use_correction")) is not True:
            stop("use_correction read back is not True")


def fit_block(check, spec, df, x_cols, cov_type, maxlags, note):
    """Fit rmrf on 1 + x_cols, print the block, return (res, long-format rows)."""
    y = df["rmrf"]
    X = sm.add_constant(df[x_cols], has_constant="add")
    kwds = {}
    if cov_type == "HAC":
        kwds = {"maxlags": maxlags, "weights_func": weights_bartlett,
                "use_correction": True}
    res = sm.OLS(y, X).fit(cov_type=cov_type, cov_kwds=kwds, use_t=True)
    assert_cov(res, cov_type, maxlags)

    first = df["date"].iloc[0].strftime("%Y-%m")
    last = df["date"].iloc[-1].strftime("%Y-%m")
    print(f"\n[{check}] {spec}: rmrf ~ 1 + {' + '.join(x_cols)}")
    print_cov(res)
    print(f"  N = {int(res.nobs)}   R2 = {res.rsquared:.6f}   sample {first} .. {last}")
    print(f"  {'term':<10} {'coef':>12} {'se':>12} {'t':>9} {'p':>9}")
    for term in res.params.index:
        print(f"  {term:<10} {res.params[term]:>12.6f} {res.bse[term]:>12.6f} "
              f"{res.tvalues[term]:>9.4f} {res.pvalues[term]:>9.4f}")

    rows = []
    for term in res.params.index:
        row = blank_row(check, spec, note)
        row["term"] = term
        row["coef"] = res.params[term]
        row["se"] = res.bse[term]
        row["tvalue"] = res.tvalues[term]
        row["pvalue"] = res.pvalues[term]
        row["nobs"] = int(res.nobs)
        row["r2"] = res.rsquared
        row["sample_first_month"] = first
        row["sample_last_month"] = last
        row["cov_type"] = res.cov_type
        row["maxlags"] = res.cov_kwds.get("maxlags", "")
        rows.append(row)
    return res, rows


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")
    print("post-hoc robustness only: the decision rule and results/decision.csv "
          "are not changed or re-read as a rule")

    for path in (PANEL, GAP, RAW, MODEL1):
        require(path)

    panel = pd.read_csv(PANEL)
    panel["date"] = pd.to_datetime(panel["date"], errors="raise")
    panel = panel.sort_values("date").reset_index(drop=True)
    print(f"\nrows in model_panel.csv: {len(panel)} "
          f"({panel['date'].iloc[0]:%Y-%m} .. {panel['date'].iloc[-1]:%Y-%m})")
    if len(panel) != EXPECTED_ROWS:
        stop(f"model_panel.csv has {len(panel)} rows, expected {EXPECTED_ROWS}")

    gap = pd.read_csv(GAP)
    gap["date"] = pd.to_datetime(gap["date"], errors="raise")
    gap = gap.sort_values("date").reset_index(drop=True)
    print(f"rows in gap.csv: {len(gap)} "
          f"({gap['date'].iloc[0]:%Y-%m} .. {gap['date'].iloc[-1]:%Y-%m})")
    if len(gap) != EXPECTED_ROWS:
        stop(f"gap.csv has {len(gap)} rows, expected {EXPECTED_ROWS}")

    raw = pd.read_csv(RAW)
    missing_cols = [c for c in ["dateofsurvey"] + MACRO if c not in raw.columns]
    if missing_cols:
        stop(f"columns missing from the raw file: {missing_cols}")
    macro = raw[["dateofsurvey"] + MACRO].copy()
    macro["date"] = pd.to_datetime(macro["dateofsurvey"], errors="raise")
    macro = macro.drop(columns="dateofsurvey")
    print(f"rows in raw macro columns: {len(macro)} "
          f"({macro['date'].iloc[0]:%Y-%m} .. {macro['date'].iloc[-1]:%Y-%m}); "
          f"missing values: {int(macro[MACRO].isna().sum().sum())}")
    if len(macro) != EXPECTED_ROWS:
        stop(f"raw file has {len(macro)} rows, expected {EXPECTED_ROWS}")

    model1 = pd.read_csv(MODEL1)

    # cross-source check: the two files carry the same gap
    cmp_gap = panel[["date", "gap"]].merge(
        gap[["date", "gap"]], on="date", how="inner", suffixes=("_panel", "_gap"),
        validate="one_to_one")
    d_gap = (cmp_gap["gap_panel"] - cmp_gap["gap_gap"]).abs().max()
    print(f"\ncross-source check: max |gap(model_panel) - gap(gap.csv)| = {d_gap:.3e} "
          f"over {len(cmp_gap)} rows")
    if not (d_gap == 0):
        stop("the gap column differs between model_panel.csv and gap.csv")

    # ------------------------------------------------------------------
    # lags (C26)
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("LAGS (C26): every lag built by calendar merge and checked against the data")
    print("=" * 78)
    gap_map = gap.set_index("date")["gap"]
    base = panel[["date", "rmrf", "gap"]].copy()
    lag_frames = {}
    for h in HORIZONS:
        frame, _ = build_and_check_lag(base, "gap", h, gap_map, "gap.csv")
        lag_frames[h] = frame

    # the 12-month lag built here must reproduce step 03's gap_L12
    d12 = (lag_frames[12]["gap_L12"] - panel["gap_L12"]).abs().max()
    print(f"\ncross-check against step 03: max |gap_L12(new) - gap_L12(model_panel)| "
          f"= {d12:.3e} over {len(panel)} rows")
    if not (d12 == 0):
        stop("the new 12-month gap lag does not reproduce model_panel.gap_L12")

    topno_frame = gap[["date", "topno"]].merge(
        panel[["date", "rmrf"]], on="date", how="inner", validate="one_to_one")
    print(f"\nmerge gap.csv[topno] x model_panel[rmrf] on date (inner): "
          f"rows {len(gap)} -> {len(topno_frame)}, dropped {len(gap) - len(topno_frame)} "
          f"(reason: none, both cover 1998-11 .. 2023-12)")
    if len(topno_frame) != EXPECTED_ROWS:
        stop("the topno frame does not have 302 rows")
    topno_frame, _ = build_and_check_lag(
        topno_frame.sort_values("date").reset_index(drop=True), "topno", 12,
        gap.set_index("date")["topno"], "gap.csv")
    # independent check of topno itself: raw topthird - raw nostock
    raw_top = raw[["dateofsurvey", "sentiment_topthird", "sentiment_nostock"]].copy()
    raw_top["date"] = pd.to_datetime(raw_top["dateofsurvey"], errors="raise")
    raw_top["topno_raw"] = raw_top["sentiment_topthird"] - raw_top["sentiment_nostock"]
    d_top = (gap["topno"] - raw_top.set_index("date")["topno_raw"].reindex(gap["date"]).to_numpy()).abs().max()
    print(f"\ncheck: max |topno(gap.csv) - (sentiment_topthird - sentiment_nostock)(raw)| "
          f"= {d_top:.3e}")
    if not (d_top == 0):
        stop("topno in gap.csv does not equal topthird - nostock in the raw file")

    # ------------------------------------------------------------------
    # R1
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R1: standard-error variants, Model 1 (rmrf_t on gap_L12)")
    print("=" * 78)
    n_before = len(panel)
    est = panel.dropna(subset=["rmrf", "gap_L12"]).reset_index(drop=True)
    print(f"estimation frame: rows {n_before} -> {len(est)}, dropped "
          f"{n_before - len(est)} (reason: gap_L12 is NaN for the first 12 months "
          f"1998-11 .. 1999-10, which have no t-12 value)")
    if len(est) != 290:
        stop(f"R1 estimation frame has {len(est)} rows, expected 290")

    rows = []
    r1_res = {}
    r1_specs = [
        ("se_nonrobust", "nonrobust", None, ""),
        ("se_HC1", "HC1", None, ""),
        ("se_HAC_lag0", "HAC", 0, "HAC with 0 lags and small-sample correction"),
        ("se_HAC_lag1", "HAC", 1, ""),
        ("se_HAC_lag3", "HAC", 3, ""),
        ("se_HAC_lag6", "HAC", 6, ""),
        ("se_HAC_lag12", "HAC", 12, ""),
        ("se_HAC_lag24", "HAC", 24, ""),
    ]
    for spec, cov_type, maxlags, note in r1_specs:
        res, block = fit_block("R1", spec, est, ["gap_L12"], cov_type, maxlags, note)
        r1_res[spec] = res
        rows.extend(block)

    base_params = r1_res["se_nonrobust"].params
    max_db = max(abs(r1_res[s].params[t] - base_params[t])
                 for s in r1_res for t in base_params.index)
    print(f"\nR1 check: max |coef(spec) - coef(se_nonrobust)| over "
          f"{len(r1_res)} specs x {len(base_params)} terms = {max_db:.3e} "
          f"(only the covariance should change)")
    if not (max_db == 0):
        stop("point estimates differ across R1 covariance variants")

    m1 = model1.set_index("term")
    res12 = r1_res["se_HAC_lag12"]
    print("\nR1 cross-check against results/model1.csv (read only):")
    for term in ["const", "gap_L12"]:
        dc = abs(res12.params[term] - m1.loc[term, "coef"])
        ds = abs(res12.bse[term] - m1.loc[term, "std_err"])
        dp = abs(res12.pvalues[term] - m1.loc[term, "p_value"])
        print(f"  {term:<8} |dcoef|={dc:.3e}  |dse|={ds:.3e}  |dp|={dp:.3e}")
        if max(dc, ds, dp) > 1e-12:
            stop(f"R1 HAC-12 {term} does not reproduce results/model1.csv")

    # ------------------------------------------------------------------
    # R2
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R2: horizons h = 1, 3, 6, 9, 12, 18, 24 (gap lagged h months)")
    print("=" * 78)
    for h in HORIZONS:
        frame = lag_frames[h]
        lag_name = f"gap_L{h}"
        in_window = (frame["date"] >= WINDOW_START) & (frame["date"] <= WINDOW_END)
        sub = frame[in_window].dropna(subset=["rmrf", lag_name]).reset_index(drop=True)
        n_win = int(in_window.sum())
        print(f"\nh = {h}: months in the fixed window {n_win}, of which "
              f"{len(sub)} have both rmrf_t and {lag_name}; dropped {n_win - len(sub)} "
              f"(reason: {lag_name} does not exist that far back)")
        if len(sub) == 0:
            stop(f"R2 h={h} has no rows")
        _, block = fit_block("R2", f"h={h}", sub, [lag_name], "HAC", NW_LAGS,
                             f"gap lagged {h} months, full-sample first-stage residual")
        rows.extend(block)

    # ------------------------------------------------------------------
    # R3
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R3: subsamples of Model 1, Newey-West 12 lags")
    print("=" * 78)
    r3_masks = [
        ("sub_1999_11_2011_12", est["date"] <= pd.Timestamp("2011-12-01"),
         "1999-11 .. 2011-12"),
        ("sub_2012_01_2023_12", est["date"] >= pd.Timestamp("2012-01-01"),
         "2012-01 .. 2023-12"),
        ("excl_2008_2009", ~est["date"].dt.year.isin([2008, 2009]),
         "two breaks in the monthly sequence; HAC applied to remaining rows in date order"),
    ]
    for spec, mask, note in r3_masks:
        sub = est[mask].reset_index(drop=True)
        print(f"\n{spec}: rows {len(est)} -> {len(sub)}, dropped {len(est) - len(sub)} "
              f"(reason: {note})")
        if len(sub) == 0:
            stop(f"R3 {spec} has no rows")
        _, block = fit_block("R3", spec, sub, ["gap_L12"], "HAC", NW_LAGS, note)
        rows.extend(block)

    # ------------------------------------------------------------------
    # R4
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R4: real-time gap (expanding-window first stage, 60-month minimum)")
    print("=" * 78)
    rt = gap[["date", "topno"]].merge(macro, on="date", how="inner",
                                      validate="one_to_one")
    rt = rt.sort_values("date").reset_index(drop=True)
    print(f"merge gap.csv[topno] x raw[five macro columns] on date (inner): "
          f"rows {len(gap)} -> {len(rt)}, dropped {len(gap) - len(rt)} "
          f"(reason: none, both cover 1998-11 .. 2023-12)")
    if len(rt) != EXPECTED_ROWS:
        stop("the real-time first-stage frame does not have 302 rows")

    X_rt = sm.add_constant(rt[MACRO], has_constant="add")
    y_rt = rt["topno"]
    gap_rt = [float("nan")] * len(rt)
    print(f"\nexpanding window: for each month t, the first stage is fitted on "
          f"months <= t only; first fit when {MIN_WINDOW} months are available")
    for i in range(len(rt)):
        n = i + 1
        if n < MIN_WINDOW:
            continue
        fit = sm.OLS(y_rt.iloc[:n], X_rt.iloc[:n]).fit()
        gap_rt[i] = float(fit.resid.iloc[-1])
        if rt["date"].iloc[:n].max() != rt["date"].iloc[i]:
            stop("the real-time window ends after month t")
        if int(fit.nobs) != n or len(fit.resid) != n:
            stop("the real-time fit does not use exactly the months <= t")
        if i in (MIN_WINDOW - 1, 150, len(rt) - 1):
            print(f"  example: t={rt['date'].iloc[i]:%Y-%m}, window "
                  f"{rt['date'].iloc[0]:%Y-%m} .. {rt['date'].iloc[:n].max():%Y-%m}, "
                  f"n={n}, df_resid={int(fit.df_resid)}, gap_rt={gap_rt[i]:.6f}")

    rt["gap_rt"] = gap_rt
    n_rt = int(rt["gap_rt"].notna().sum())
    print(f"months with a real-time estimate: {n_rt} "
          f"({rt.loc[rt['gap_rt'].notna(), 'date'].iloc[0]:%Y-%m} .. "
          f"{rt.loc[rt['gap_rt'].notna(), 'date'].iloc[-1]:%Y-%m})")

    cmp_rt = rt[["date", "gap_rt"]].merge(gap[["date", "gap"]], on="date",
                                          how="inner", validate="one_to_one")
    d_rt = (cmp_rt["gap_rt"] - cmp_rt["gap"]).abs().max()
    d_rt_last = abs(cmp_rt["gap_rt"].iloc[-1] - cmp_rt["gap"].iloc[-1])
    print(f"look-ahead evidence: max |gap_rt - gap(full sample)| over all months = "
          f"{d_rt:.6f}; at the last month 2023-12 the window is the full sample, so "
          f"|gap_rt - gap| = {d_rt_last:.3e}")
    if not (d_rt_last == 0):
        stop("at 2023-12 the real-time gap should equal the full-sample gap")

    rt_frame = rt[["date", "gap_rt"]].merge(panel[["date", "rmrf"]], on="date",
                                            how="inner", validate="one_to_one")
    rt_frame, _ = build_and_check_lag(rt_frame.sort_values("date").reset_index(drop=True),
                                      "gap_rt", 12, rt.set_index("date")["gap_rt"],
                                      "the real-time series")
    in_window = (rt_frame["date"] >= WINDOW_START) & (rt_frame["date"] <= WINDOW_END)
    r4 = rt_frame[in_window].dropna(subset=["rmrf", "gap_rt_L12"]).reset_index(drop=True)
    print(f"\nR4 regression sample: rows {len(rt_frame)} -> {len(r4)}, dropped "
          f"{len(rt_frame) - len(r4)} (reason: gap_rt_L12 missing before 2004-10; "
          f"gap_rt itself starts 2003-10)")
    if len(r4) != 231:
        stop(f"R4 estimation sample has {len(r4)} rows, expected 231")
    _, block = fit_block("R4", "realtime_gap_expanding60", r4, ["gap_rt_L12"],
                         "HAC", NW_LAGS,
                         "expanding-window first stage from 1998-11, 60-month "
                         "minimum; gap_rt(t) = residual of month t from the fit through t")
    rows.extend(block)

    # ------------------------------------------------------------------
    # R5
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R5: Campbell-Thompson out-of-sample R2 for gap_rt_L12")
    print("=" * 78)
    s = r4.copy()
    n_s = len(s)
    pred = [float("nan")] * n_s
    bench = [float("nan")] * n_s
    print(f"training rows must be strictly before t; first forecast when the "
          f"training set has {MIN_WINDOW} observations of the R4 sample")
    for i in range(n_s):
        if i < MIN_WINDOW:
            continue
        train = s.iloc[:i]
        if not (train["date"].max() < s["date"].iloc[i]):
            stop("the R5 training set contains month t or later")
        if len(train) != i:
            stop("the R5 training set is not the strict prefix of the sample")
        fit = sm.OLS(train["rmrf"],
                     sm.add_constant(train[["gap_rt_L12"]], has_constant="add")).fit()
        pred[i] = float(fit.params["const"] + fit.params["gap_rt_L12"]
                        * s["gap_rt_L12"].iloc[i])
        bench[i] = float(train["rmrf"].mean())
        if i in (MIN_WINDOW, n_s // 2, n_s - 1):
            print(f"  example: forecast month {s['date'].iloc[i]:%Y-%m}, training "
                  f"{train['date'].iloc[0]:%Y-%m} .. {train['date'].max():%Y-%m} "
                  f"(n_train={len(train)}), const={fit.params['const']:.6f}, "
                  f"b={fit.params['gap_rt_L12']:.6f}, benchmark mean={bench[i]:.6f}, "
                  f"forecast={pred[i]:.6f}, actual={s['rmrf'].iloc[i]:.6f}")

    sse_model = 0.0
    sse_mean = 0.0
    n_fc = 0
    first_fc = None
    last_fc = None
    for i in range(n_s):
        if pred[i] != pred[i]:
            continue
        e_m = s["rmrf"].iloc[i] - pred[i]
        e_b = s["rmrf"].iloc[i] - bench[i]
        sse_model += e_m * e_m
        sse_mean += e_b * e_b
        n_fc += 1
        if first_fc is None:
            first_fc = s["date"].iloc[i]
        last_fc = s["date"].iloc[i]

    oos_r2 = 1.0 - sse_model / sse_mean
    print(f"\nnumber of forecasts: {n_fc}")
    print(f"first forecast month: {first_fc:%Y-%m}; last forecast month: {last_fc:%Y-%m}")
    print(f"SSE_model = {sse_model:.10f}; SSE_mean = {sse_mean:.10f}")
    print(f"OOS R2 = 1 - SSE_model/SSE_mean = {oos_r2:.10f}")
    if n_fc != 171:
        stop(f"R5 produced {n_fc} forecasts, expected 171")

    row = blank_row("R5", "campbell_thompson_expanding60",
                    "60 training rows; benchmark = expanding mean of rmrf on the "
                    "same training rows; same 171 months for both SSEs")
    row["nobs"] = n_fc
    row["sample_first_month"] = first_fc.strftime("%Y-%m")
    row["sample_last_month"] = last_fc.strftime("%Y-%m")
    row["value"] = oos_r2
    rows.append(row)

    # ------------------------------------------------------------------
    # R6
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R6: raw topno at t-12 (no first stage)")
    print("=" * 78)
    in_window = ((topno_frame["date"] >= WINDOW_START)
                 & (topno_frame["date"] <= WINDOW_END))
    r6 = topno_frame[in_window].dropna(subset=["rmrf", "topno_L12"]).reset_index(drop=True)
    print(f"R6 sample: rows {len(topno_frame)} -> {len(r6)}, dropped "
          f"{len(topno_frame) - len(r6)} (reason: topno_L12 is NaN for the first "
          f"12 months 1998-11 .. 1999-10)")
    if len(r6) != 290:
        stop(f"R6 sample has {len(r6)} rows, expected 290")
    _, block = fit_block("R6", "raw_topno_L12", r6, ["topno_L12"], "HAC", NW_LAGS,
                         "raw topno (step 01), no first stage")
    rows.extend(block)

    # ------------------------------------------------------------------
    # R7
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("R7: Pearson correlation of gap_L12 and sent_o_L12")
    print("=" * 78)
    n_before = len(panel)
    r7 = panel[["date", "gap_L12", "sent_o_L12"]].dropna().reset_index(drop=True)
    print(f"rows {n_before} -> {len(r7)}, dropped {n_before - len(r7)} "
          f"(reason: gap_L12 / sent_o_L12 missing for the first 12 months)")
    if len(r7) != 290:
        stop(f"R7 sample has {len(r7)} rows, expected 290")
    r_val = float(r7["gap_L12"].corr(r7["sent_o_L12"]))
    print(f"Pearson r(gap_L12, sent_o_L12) = {r_val:.10f}   N = {len(r7)}   "
          f"sample {r7['date'].iloc[0]:%Y-%m} .. {r7['date'].iloc[-1]:%Y-%m}")
    row = blank_row("R7", "pearson_gapL12_sentoL12",
                    "Pearson correlation on the Model 2 sample")
    row["nobs"] = len(r7)
    row["sample_first_month"] = r7["date"].iloc[0].strftime("%Y-%m")
    row["sample_last_month"] = r7["date"].iloc[-1].strftime("%Y-%m")
    row["value"] = r_val
    rows.append(row)

    # ------------------------------------------------------------------
    # write
    # ------------------------------------------------------------------
    out = pd.DataFrame(rows, columns=COLUMNS)
    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("\n" + "=" * 78)
    print(f"rows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")
    print("rows per check:")
    for check, count in out.groupby("check", sort=False).size().items():
        print(f"  {check}: {count}")
    print("\npost-hoc robustness only; the decision rule is unchanged and "
          "results/decision.csv was not touched.")


if __name__ == "__main__":
    main()
