# plan.md

Fixed before any analysis. Ask before changing anything here.

## Question
Does the sentiment gap between wealthy stockholders and households that own no stocks predict the U.S. market excess return 12 months ahead?

## Theory
Sentiment-driven mispricing (Baker & Wurgler, 2006, 2007): when the investors who set prices are unusually optimistic, prices rise above fundamentals and later returns are lower as prices correct. Wealthy stockholders hold most of the stock market, so their optimism relative to non-owners measures sentiment among the investors who actually trade. A wider gap should therefore predict lower future market excess returns.

Small DAG (arrow = "predicts", not "causes"):
gap (top-third minus non-owners, net of the business cycle) at month t-12 → rmrf at month t (expected sign: negative)
Business cycle (indprod, consdur, consnon, consserv, recession) → gap, and → rmrf. This is why the gap is first cleaned of the business cycle. The first stage cleans gap with the business cycle in the same month as the gap (t−12), not with the business cycle at t: the arrow into gap is contemporaneous with gap, not with the return.

## Data
data/raw/sentiment_monthly.csv, 302 months (Nov 1998 – Dec 2023). Column meanings and units in data/README.md. rmrf is in percent per month.

## Variables (build in this order)
1. topno = sentiment_topthird − sentiment_nostock (all 302 months).
2. First stage: OLS of topno on a constant, indprod, consdur, consnon, consserv, recession, on all 302 months. gap = the residual. Report the first-stage coefficients and R².
3. gap_L12 = gap from 12 months earlier (gap at t−12 is matched with rmrf at t). The first 12 months have no lagged value and drop out. Print the number of rows before and after. The estimation sample is therefore 1999-11 to 2023-12, N = 290.
4. sent_o_L12 = sent_o from 12 months earlier, built the same way.

## Test
- Model 1 (headline): rmrf_t = a + b · gap_L12 + e_t
- Model 2: rmrf_t = a + b · gap_L12 + c · sent_o_L12 + e_t
- Estimation: OLS coefficients with Newey-West (HAC) standard errors, Bartlett kernel, 12 lags. Also report R² and N.
- Robustness (reported, not used for the decision): Model 1 with plain OLS standard errors.
- Diagnostic (reported, does not change the decision rule): Augmented Dickey-Fuller test with a constant and no trend, 12 lags, on topno, gap and rmrf.

## Decision rule (fixed now)
- Support: in Model 1, b < 0 and the two-sided Newey-West p-value < 0.05.
- The result that proves me wrong: b ≥ 0, or p ≥ 0.05. Then the gap does not predict the market excess return in this sample, and that is the conclusion.
- Model 2 answers a second question: does the gap add information beyond the Baker-Wurgler index? Same rule applied to b in Model 2.

## Limits to state in any write-up
- This is in-sample prediction (the first stage uses the full sample), not an out-of-sample forecast and not a causal effect.
- Monthly returns are noisy; a low R² is expected and is not by itself a reason to reject.
- Interpret b as: change in the monthly excess return 12 months later, in percentage points, per one index point of gap.
- The first stage for the gap does not include employment, while sent_o was orthogonalised by its authors with employment included. The two are cleaned of slightly different business-cycle sets.
- Known data issues are listed in data/README.md (interpolated May 2003 sentiment; sent_o equal to sent in October 2017).

## Implementation choices (approved 4 Dec 2026)

Choices that plan.md leaves open, fixed before any script is written.

| ID | Step | Decision |
|---|---|---|
| C1 | 01, 02 | Only 01 reads data/raw/. 01 writes `data/derived/panel_base.csv`. 02 also reads data/raw/ for the five macro columns it needs (they are not carried in `panel_base.csv`). |
| C2 | 01 | `panel_base.csv` holds `date, topno, rmrf, sent_o` only. |
| C3 | 01, 03 | Dates written as ISO text `YYYY-MM-01`. |
| C4 | 02 | First-stage coefficients reported with plain OLS (`nonrobust`) standard errors. |
| C5 | 02 | Unadjusted R² is the headline; adjusted R² also printed. |
| C6 | 02 | `gap` = raw OLS residual in index points, not rescaled. |
| C7 | 03 | Lag built by calendar merge on `date − DateOffset(months=12)`, with verification that every match is exactly 12 months. |
| C8 | 03 | `model_panel.csv` keeps all 302 rows; the two lag columns are NaN for the first 12. Each model script drops its own rows and prints them. |
| C9 | 04, 05, 06 | Complete-case per model; each model script prints the drop (302 → 290) and its reason. |
| C10 | 04, 05, 06 | Newey-West set explicitly, not left to statsmodels defaults: `cov_type="HAC"`, `cov_kwds={"maxlags": 12, "weights_func": weights_bartlett, "use_correction": True}`, `use_t=True`. In statsmodels 0.15.0 a `"kernel"` key in `cov_kwds` is ignored without a warning; the kernel is set by `weights_func` (default `statsmodels.stats.sandwich_covariance.weights_bartlett`) and is stored in `res.cov_kwds["weights_func"]`. Every model script prints the options actually used, read back from the fitted results object, not from its own code, with the kernel printed as `res.cov_kwds["weights_func"].__name__`. |
| C11 | 04, 05 | p-values from the t distribution with `df_resid`, via `use_t=True` set explicitly (see C10). |
| C12 | 02, 04–08 | One long-format CSV per step: one row per term, with `nobs, r2, adj_r2, sample_first_month, sample_last_month, cov_type, maxlags` repeated on every row. |
| C13 | 04, 05, 06 | Full float precision in CSV; rounding only in the printed table. |
| C14a | 06 | "Plain OLS standard errors" = classic homoskedastic (`nonrobust`) standard errors. |
| C14b | 06 | 06 recomputes Model 1 and also reads `results/model1.csv` to print `max|Δcoef|` and an OLS-vs-NW standard-error comparison. |
| C15 | 07 | ADF with `autolag=None, maxlag=12`, i.e. exactly 12 lagged differences. |
| C16 | 07 | ADF on all 302 months for `topno`, `gap` and `rmrf`; adfuller's internal `nobs` is reported. |
| C17 | 07 | ADF output reports statistic, p-value, lags used, nobs, 1/5/10% critical values, and a reject-at-5% flag. |
| C18 | 08 | 08 applies the decision rule and writes `results/decision.csv`. Model 1 is labelled the headline decision and Model 2 the second question, as in §Decision rule. |
| C19 | all | Each script carries its own row-count printer; no shared helper module. |
| C20 | all | `PROJECT_ROOT = Path(__file__).resolve().parents[1]`; all I/O uses absolute paths under it; a missing input file stops the script with a clear message. |
| C21 | all | CSV output via `to_csv(index=False, encoding="utf-8", lineterminator="\n")`. Each script prints the pandas and statsmodels versions and a "no randomness, no seed needed" note. |
| C22 | 05 | Model 2 prints `corr(gap_L12, sent_o_L12)` only (no VIF). |
| C23 | 01, 02 | Interpolated May 2003 sentiment is used as is; it is flagged in the printed evidence only. |
