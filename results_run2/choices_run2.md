# choices_run2.md

Decisions taken in run 2 that `plan.md` (including its "Implementation choices" C1–C23)
and `AGENTS.md` do not fix. `plan.md` was not edited. C1–C23 were applied as written,
with two forced exceptions: the output paths (R1) and one printed label (R25).

Files: scripts in `src_run2/`, derived data in `data/derived_run2/`, outputs in
`results_run2/`. No file of the earlier run was opened, read, copied or imported.

## Choices

| ID | Script | What was open | Alternatives considered | Choice and why | Visible in |
|---|---|---|---|---|---|
| R1 | all | C1/C2/C8/C12/C14b/C18 name `data/derived/` and `results/`; this run must not touch them | keep the plan's paths | `data/derived_run2/`, `results_run2/`, `src_run2/`; forced by the task, and the only way to keep run 2 independent | all paths printed by every script |
| R2 | 02, 03 | The plan names `panel_base.csv` (01) and `model_panel.csv` (03) but not 02's output, so 02 has nowhere to put `gap` | (a) 02 writes `model_panel.csv` and 03 rewrites it; (b) a separate intermediate | (b) 02 writes `panel_gap.csv`; 03 is the only writer of `model_panel.csv`. One writer per derived file, and 03 can be re-run alone | `data/derived_run2/panel_gap.csv` |
| R3 | 03 | Columns of `model_panel.csv` | also carry the five macro columns | `date, topno, gap, rmrf, sent_o, gap_L12, sent_o_L12`. The macro columns are used only in 02; C1 already establishes that they stay in `data/raw/` | `data/derived_run2/model_panel.csv` |
| R4 | 01–03 | Date column name downstream | keep `dateofsurvey` | renamed to `date` at 01, written as ISO text `YYYY-MM-01` (C3) | all derived CSVs |
| R5 | 02 | C4 fixes nonrobust SEs but not the reference distribution for the first-stage p-values | normal | statsmodels default for nonrobust OLS: t with `df_resid = 296`; `df_resid` printed. Matches C11's t-based logic | `results_run2/first_stage.csv`, console |
| R6 | 02, 06, 07 | C12 requires a `maxlags` field, but 02 and 06 use no HAC | `12` everywhere; omit the column | empty for 02 and 06 (`cov_type = nonrobust`); `12` for 07, where 12 is the ADF maxlag | `first_stage.csv`, `model1_ols.csv`, `adf.csv` |
| R7 | 07 | C12's `r2, adj_r2, cov_type` are regression concepts; ADF has no terms | omit inapplicable columns | kept present but empty (literal C12), plus `series, adf_stat, p_value, lags_used, nobs, n_obs_input, crit_1/5/10pct, reject_5pct`. `nobs` is adfuller's internal nobs (289); `n_obs_input` is 302, so the two cannot be confused | `results_run2/adf.csv` |
| R8 | 04–06 | `df_resid` is not in C12's column list but the t p-values depend on it | console only | added as a repeated column, so every p-value in the CSVs is reproducible from the file | `model1.csv`, `model2.csv`, `model1_ols.csv` |
| R9 | 04–08 | File names not fixed by the plan (`first_stage.csv`, `model2.csv`, `model1_ols.csv`, `adf.csv`, `summary_run2.csv`) | — | as listed; `model1.csv` and `decision.csv` are fixed by C14b/C18 | `results_run2/` |
| R10 | 06 | C14b says the OLS-vs-NW comparison is printed; the quality lens needs reported numbers saved | console only; a separate comparison file | repeated columns on `model1_ols.csv`: `se_nw`, `se_ratio_ols_over_nw`, `max_abs_delta_coef`. Keeps one file per step (C12) | `results_run2/model1_ols.csv` |
| R11 | 08 | C18 fixes the content of `decision.csv`, not its schema | minimal `model, decision` | `model, label, term, coef, std_err, p_value, sign_ok, p_ok, decision, conclusion` plus C12's repeated `nobs, r2, adj_r2, sample_first_month, sample_last_month, cov_type, maxlags` carried from the model CSVs. `conclusion` is the plan's own wording with the numbers filled in | `results_run2/decision.csv` |
| R12 | 08 | Strict or non-strict inequalities; which coefficient Model 2 judges | `<=`; test `c` instead of `b` | strict `b < 0` and `p < 0.05`, because the plan writes `< 0.05`; Model 2 judges `b` on `gap_L12` only, and `c` is reported but not judged (plan §Decision rule) | `decision.csv`, console |
| R13 | 05 | Sample for `corr(gap_L12, sent_o_L12)` | all 302 rows (pairwise) | the 290 rows Model 2 actually uses, since that is the collinearity that matters | `results_run2/model2.csv` |
| R14 | 01 | Scale of `topno` | standardise | raw index points, `sentiment_topthird − sentiment_nostock`, no rescaling. C6 fixes only `gap` | `panel_base.csv` |
| R15 | 02 | Form of the first-stage regressors (data/README warns the four series trend) | logs, growth rates, detrending, lags | exactly the levels listed in plan §Variables 2, `recession` as 0/1, no trend term. The plan fixes the list, so no transformation was added | console of 02 |
| R16 | all | C13 fixes full precision in CSV but not printed rounding | one precision everywhere | printed: 4 dp for coefficients/SE/t/R², 6 dp for p-values, 3 dp for ADF statistics and critical values. CSVs untouched | console only |
| R17 | 04–06 | Term labels and row order | — | `const, gap_L12, sent_o_L12` in design-matrix order | model CSVs |
| R18 | 01 | C23 requires flagging May 2003 only; plan §Limits also names the October 2017 issue | flag October 2017 only in the write-up | both flagged in 01's printed evidence, values unchanged | console of 01 |
| R19 | all | Console logs | `logs_run2/` via `Tee-Object` | no log files: the approved command is the plain `uv run`, so no redirection. Evidence is the console output; every number is also in `results_run2/` | — |
| R20 | run end | Who writes this file | a script | written by the agent: it is narrative, and a script inventing it would be fake | this file |
| R21 | 03 | Representation of the 12 missing lag values | sentinel such as `-999` | pandas default, an empty field | `model_panel.csv` |
| R22 | 09 | The plan numbers scripts 01–08, but "done" needs a summary table read from files | fold into 08; build the table in chat | new `src_run2/09_summary.py`: reads the six results CSVs, writes `summary_run2.csv`, prints it. 08 keeps one job (C18) and one output | `results_run2/summary_run2.csv` |
| R23 | 05 | C22 requires printing `corr(gap_L12, sent_o_L12)`, but a printed number is not saved | console only | added `corr_gap_L12_sent_o_L12` as a repeated column on `model2.csv`, so the reported correlation exists in a file | `results_run2/model2.csv` |
| R24 | 07 | statsmodels 0.15.0 returns a 5-tuple when `autolag=None` and warns that the default will change | accept the future result-object API; unpack defensively | `result_object=False` passed explicitly, keeping the plain tuple and making the API choice visible rather than accidental | console of 07 |
| R25 | 06 | C14b's label is `max|Δcoef|`, but the Windows console is cp1252 and cannot encode `Δ` | reconfigure stdout to UTF-8; drop the label | printed as `max|delta(coef)|`; the CSV column is `max_abs_delta_coef`. The number is unchanged; only the label is ASCII | console of 06 |
| R26 | 09 | Shape of the summary file | wide one-row-per-block table | long format `block, item, value, source_file`, so every number carries the file it came from; values displayed at 6 dp, read from the CSVs at full precision | `results_run2/summary_run2.csv` |

Minor formatting choices, made once and applied consistently: booleans print as `yes`/`no`
and are stored as `True`/`False`; sample months are ISO text in every CSV; `cov_type` is
taken from `res.cov_type` (read back, not retyped); ADF `nobs` is an integer, `df_resid`
is a float because statsmodels returns one.

## Errors during the run (not choices)

Three of my own scripts failed on the first attempt. The approved `uv run` command itself
never failed, so the AGENTS.md stop-and-ask rule was not triggered; each error was in my
code and was fixed before re-running, with no change to any estimate.

1. `03_lags.py`, first attempt: `KeyError: 'date_dt'`. The parsed date column was dropped
   from a column subset. Fixed by keeping it; re-run produced the same 302 → 290 result.
2. `07_adf.py`, first attempt: `ValueError: not enough values to unpack (expected 6, got 5)`.
   statsmodels 0.15.0 returns five values with `autolag=None`. Fixed and pinned with
   `result_object=False` (R24).
3. `06_model1_ols.py`, first attempt: `UnicodeEncodeError` on `Δ` under cp1252. Fixed by
   the ASCII label in R25. No file had been written at that point.

## What was not decided here

C1–C23 as written: only 01 reads the raw file except for 02's five macro columns; the
`panel_base` columns; ISO dates; nonrobust first-stage SEs; unadjusted R² headline;
unrescaled residual `gap`; calendar-merge lag with a 12-month verification; all 302 rows
kept in `model_panel.csv`; complete-case per model with the 302 → 290 drop printed;
explicit Newey-West options read back from the fitted object; t p-values via `use_t=True`;
long-format CSVs; full precision; `nonrobust` as "plain OLS"; 06 recomputing Model 1 and
reading `model1.csv`; ADF with `autolag=None, maxlag=12` on all 302 rows; the decision-rule
file; per-script row printers; `PROJECT_ROOT` and absolute paths; the CSV write options;
the correlation instead of VIF; May 2003 used as is.
