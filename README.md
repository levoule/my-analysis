# Does the sentiment gap between wealthy stockholders and non-owners predict market returns?

Individual AI Project, Business Analytics 20595 (Bocconi), December 2026.
Idea 5, "Analyst on demand": an AI coding agent (OpenCode) runs a pre-specified analysis. Idea 9, "Critic pair", is used as one of the verification methods.

**Question.** Does the gap between the consumer sentiment of the wealthiest third of stockholders and that of households owning no stocks, cleaned of the business cycle, predict the U.S. market excess return 12 months ahead?

**Answer (in-sample, not causal).** **Support** under the decision rule in `plan.md`, but the evidence is weak and fragile. The effect is small. It is significant only with Newey-West standard errors of 3 or more lags, only at the 9- and 12-month horizons, and in neither half of the sample on its own. Out of sample it adds almost nothing (see Robustness and Limitations).

## Where to start

| File | What it is |
|---|---|
| `plan.md` | Question, theory, model, **decision rule fixed before the agent's analysis** (but not before I knew the result, see Limitations), implementation choices C1–C23, and the post-hoc robustness section (R1–R7, C24–C30) |
| `data/README.md` | Data description: every column, unit, source and known data issues |
| `AGENTS.md` | Standing instructions for the agent, including the rules added after its mistakes |
| `results/decision.csv` | The decision, produced by `src/08_decision_rule.py` |
| `results/robustness.csv` | Post-hoc robustness checks R1–R7, produced by `src/09_robustness.py` |
| `error_analysis.md` | The agent's mistakes by type, how each was caught, and whether the new rules worked |
| `mistakes.md` | The underlying log: one entry per mistake, with error type, impact, how it was found and the rule added |
| `reflection.md` | One-page reflection |

## Data

`data/raw/sentiment_monthly.csv`: **my own dataset**, compiled for my bachelor thesis (Economics and Business Economics, Erasmus University Rotterdam) from public sources. It has 302 months (November 1998 to December 2023) and 17 columns. The sources are the University of Michigan Survey of Consumers (sentiment by stock-holding group), the Kenneth French Data Library (`rmrf` and other factors), the Baker-Wurgler sentiment index (`sent`, `sent_o`) and FRED (macro series and NBER recessions). All series are monthly aggregates, so there is no personal data. The file was never edited during the project. See `data/README.md` for the interpolated May 2003 sentiment values and the October 2017 `sent_o` value.

## Method (from `plan.md`)

1. `topno` = sentiment of the top third of stockholders − sentiment of non-owners.
2. First stage, OLS on all 302 months: `topno` on a constant, `indprod`, `consdur`, `consnon`, `consserv` and `recession`. `gap` = the residual.
3. `gap_L12` = `gap` 12 months earlier. The first 12 months drop out, leaving N = 290 (1999-11 to 2023-12).
4. Model 1 (headline): `rmrf_t = a + b·gap_L12 + e`. Model 2 adds `sent_o_L12`, the Baker-Wurgler index cleaned of macro conditions.
5. Newey-West (HAC) standard errors: Bartlett kernel, 12 lags, small-sample correction, t-distribution p-values.
6. Robustness: Model 1 with plain OLS standard errors. Diagnostic: ADF tests (constant, 12 lags). Further robustness checks (R1–R7) were added after the results were known; see Robustness.
7. **Decision rule:** support if b < 0 and the two-sided Newey-West p < 0.05 in Model 1. Model 2 asks whether the gap adds information beyond the Baker-Wurgler index, using the same rule.

## Results

| | b (gap_L12) | NW SE | p | R² | N | Decision |
|---|---|---|---|---|---|---|
| Model 1 (headline) | −0.1027 | 0.0489 | 0.037 | 0.009 | 290 | **Support** |
| Model 2 (+ sent_o_L12) | −0.1315 | 0.0494 | 0.008 | 0.035 | 290 | **Support** |
| Model 1, plain OLS SE (robustness) | −0.1027 | 0.0631 | 0.105 | 0.009 | 290 | (not used for the decision) |

Sources: `results/model1.csv` (`src/04_model1.py`), `results/model2.csv` (`src/05_model2.py`), `results/model1_ols.csv` (`src/06_model1_ols_robustness.py`), `results/decision.csv` (`src/08_decision_rule.py`).

- **Interpretation.** A gap one index point higher is followed by a monthly excess return 12 months later that is lower by about 0.10 percentage points. One standard deviation of the gap is about 4.5 points, so that corresponds to about −0.46 pp per month. This is the sign that sentiment-driven mispricing predicts.
- In Model 2, `sent_o_L12` is also negative (−1.09, p < 0.001). The gap stays significant next to it, so it carries information that the Baker-Wurgler index does not.
- `gap_L12` and `sent_o_L12` are only weakly correlated (r = −0.165, check R7). Both coefficients are negative, so leaving `sent_o_L12` out pulls the gap coefficient toward zero; this is why the gap coefficient is larger in Model 2 (−0.13 vs −0.10).
- **Why the Newey-West SE is smaller than the OLS SE.** The heteroskedasticity-robust SE is already smaller than the OLS SE (HC1 0.059 vs 0.063, check R1), and the Newey-West autocovariance terms are negative on balance, which lowers it further (0.049).
- First stage (`results/first_stage.csv`): R² 0.342. ADF (`results/adf.csv`) rejects a unit root at 5% for `topno` (−3.61), `gap` (−5.36) and `rmrf` (−4.55).

![Sentiment gap over time](results/fig_gap_timeseries.png)

![gap_L12 vs rmrf](results/fig_scatter_gapL12_rmrf.png)

Figures: `src/10_figures.py`.

## Robustness (post hoc)

These checks were added on 4 December 2026, **after** the results were known and after an external review of the first submission. They were written into `plan.md` ("Post-hoc robustness", C24–C30) and committed before the agent ran them (Run 3). They do not change the decision, because changing the rule after seeing the result would break the pre-registration. They change how strongly I read it. All numbers are from `results/robustness.csv` (`src/09_robustness.py`); b is the coefficient on the lagged gap.

| Check | Specification | b | SE | p | N |
|---|---|---|---|---|---|
| R1 SE choice | plain OLS | −0.1027 | 0.0631 | 0.105 | 290 |
| | HC1 (= Newey-West 0 lags) | −0.1027 | 0.0588 | 0.082 | 290 |
| | Newey-West 1 lag | −0.1027 | 0.0569 | 0.072 | 290 |
| | Newey-West 3 lags | −0.1027 | 0.0518 | 0.048 | 290 |
| | Newey-West 6 lags | −0.1027 | 0.0487 | 0.036 | 290 |
| | Newey-West 12 lags (headline) | −0.1027 | 0.0489 | 0.037 | 290 |
| | Newey-West 24 lags | −0.1027 | 0.0502 | 0.042 | 290 |
| R2 horizon (NW 12) | h = 1 | −0.0648 | 0.0558 | 0.247 | 290 |
| | h = 3 | +0.0356 | 0.0563 | 0.528 | 290 |
| | h = 6 | −0.0256 | 0.0488 | 0.600 | 290 |
| | h = 9 | −0.1254 | 0.0600 | 0.038 | 290 |
| | h = 12 (headline) | −0.1027 | 0.0489 | 0.037 | 290 |
| | h = 18 | −0.0296 | 0.0537 | 0.582 | 284 |
| | h = 24 | −0.0918 | 0.0630 | 0.146 | 278 |
| R3 subsamples | 1999-11 to 2011-12 | −0.0909 | 0.0834 | 0.277 | 146 |
| | 2012-01 to 2023-12 | −0.1007 | 0.0595 | 0.092 | 144 |
| | without 2008–2009 | −0.0971 | 0.0494 | 0.051 | 266 |
| R4 real-time gap | expanding first stage, 60-month minimum (2004-10 to 2023-12) | −0.0997 | 0.0524 | 0.058 | 231 |
| R6 raw `topno_L12` | no first stage | −0.1263 | 0.0403 | 0.002 | 290 |

- **R5, out of sample.** Campbell-Thompson out-of-sample R² with the real-time gap: 0.003 (171 forecasts, 2009-10 to 2023-12). The gap barely beats the historical mean.
- **R7.** corr(`gap_L12`, `sent_o_L12`) = −0.165 (N 290).

**Reading.** At the 12-month horizon the coefficient is stable across standard errors, subsamples and the real-time gap (−0.091 to −0.103). Significance is not stable: it needs Newey-West with 3 or more lags, appears at h = 9 and 12 only, and disappears in each half of the sample and in the real-time version (p ≈ 0.05–0.06). The raw `topno` series (R6) is significant on its own, so the signal is not created by the first stage.

## Limitations

- **The pre-registration is only partial.** `plan.md` fixed the decision rule before the agent ran anything, but not before I knew the result: I had estimated the same models in Stata for my bachelor thesis (Verification, point 1). The 12-month horizon and the 12 Newey-West lags come from the thesis, and `plan.md` states the expected sign (negative), so the agent also knew the expected direction. The Robustness checks were added after the results. I therefore keep the decision as the rule gives it and treat it as weak evidence, not as a confirmed out-of-sample prediction.
- **The significance depends on the standard errors.** With plain OLS errors p = 0.105, with HC1 p = 0.082; p < 0.05 needs Newey-West with 3 or more lags (R1). Here the Newey-West SE is smaller than the OLS SE, which is unusual for return regressions.
- **The result is fragile.** Significant only at h = 9 and 12 (R2); not significant in either half of the sample (R3); p = 0.051 without 2008–2009; p = 0.058 with a real-time gap (R4).
- **No useful out-of-sample forecast.** Out-of-sample R² ≈ 0.003 (R5).
- **This is in-sample prediction, not a forecast and not a causal effect.** The first stage uses the full sample, so `gap` is a generated regressor estimated with information from after t−12. R4 removes this look-ahead; the coefficient is almost the same, but p rises to 0.058.
- In favour of the result: the raw `topno` series, with no first stage, gives p = 0.002 (R6).
- R² is below 1% (Model 1) and below 4% (Model 2): most return variation is unexplained.
- The first-stage regressors are trending levels, as specified in `plan.md`. The critic model raised this, and I accept it as a limitation. The ADF test on the residual `gap` (−5.36) is mitigating, but ADF on a generated residual is not a cointegration test with correct critical values.
- `gap` is cleaned without employment, whereas `sent_o` was orthogonalised by its authors with employment included.
- Data points: May 2003 is interpolated, and October 2017 `sent_o` equals `sent`. Dropping either month leaves both decisions unchanged (`verification/sensitivity_critic_points.py`).
- The rule "b < 0 and two-sided p < 0.05" is effectively a one-sided 2.5% test.

## How the agent was used

All analysis code was written and run by **DeepSeek V4.1 Flash Free** in **OpenCode 2.4.4** (desktop, Windows). GLM-5.3-Flash Free, the brief's first choice, was not in OpenCode's free-model list on 4 December 2026. Each session started in Plan mode, and a plan was approved before Build.

| | Run 1 — workflow | Run 2 — agent |
|---|---|---|
| How | One step at a time; I checked each step's printed output, then approved and committed it | One plan approval, then the agent ran all steps on its own in a fresh session |
| Code / outputs | `src/01–08`, `data/derived/`, `results/` | `src_run2/01–09`, `data/derived_run2/`, `results_run2/` |
| Choices the plan left open | proposed by the agent in Plan mode, approved by me, recorded in `plan.md` (C1–C23); 4 further choices disclosed during the run (in the log) | `results_run2/choices_run2.md` (R1–R26, plus errors during the run) |
| Session log | `logs/run1_workflow_session.json` | `logs/run2_agent_session.json` |
| My messages / time | 16 / 59 min | 2 / ~15 min |
| Tokens (input + output + reasoning, from the log) | 130k | 92k |
| Numbers | identical | identical |

**Run 3 — post-hoc robustness** (4 December, 22:28–22:38, new session, same model, Plan then Build, 23 tool calls, $0). After the external review I added the "Post-hoc robustness" section to `plan.md` and committed it; then the agent planned and wrote `src/09_robustness.py` (→ `results/robustness.csv`, 42 rows) and `src/10_figures.py` (→ 2 PNG files). Its plan contained one wrong econometric claim (mistake #11). Log: `logs/run3_posthoc_session.json`.

Run 2 serves two purposes. It is the agent run, and it is also the brief's **re-run in a fresh session**: a new session with the same question and no access to Run 1's code, results, logs or `mistakes.md` gives identical numbers. Because `plan.md` fixes every analytic choice, the run-to-run spread is zero here. The comparison with another model is covered by the critic pair.

## Verification

The agent's output was tested against sources it had not produced. Some checks were run by the AI review assistant described under "AI use and privacy": the library-source checks, independent recomputation of Run 1's files and of the post-hoc robustness numbers, and the Run 3 log audit. I reviewed its findings and ran `verification/headline_independent.py` myself.

1. **Reference from my thesis.** I had estimated the same models in Stata (`newey`, 12 lags) during my bachelor thesis. The first stage, Models 1 and 2, the OLS robustness check and the ADF tests all match to the reported precision. The headline p-value is 0.0365 in Python and 0.037 in Stata; both use the t distribution, so this is only rounding (Stata reports three decimals). The ADF 5% critical values differ slightly (−2.872 vs −2.878) because the two programs compute critical values with different approximations; the test conclusions are the same.
2. **Checks fixed in advance.** `plan.md` C7 required every lag to be exactly 12 months, checked against the source data. This check stopped the wrong lag in Run 1 (mistake #3) before any file was written.
3. **Library source.** The agent's claims about statsmodels defaults and options were checked in the statsmodels 0.15.0 source (mistakes #1, #5, #6).
4. **Headline recomputed without the agent.** `verification/headline_independent.py` uses numpy/scipy only, imports nothing from `src/` and uses no statsmodels. I ran it myself. It reproduces the first stage, Model 1 (b, NW SE, p, R²), Model 2 and the OLS SE to 7 decimals. It also checks the lags in `data/derived_run2/model_panel.csv`.
5. **Log audit.** I read every tool call in the Run 2 log. This found an undisclosed re-run with files written outside the project (mistake #9).
6. **Critic pair.** A second model from another family audited the code and results: **Gemini 3.8 Flash** (`gemini-3.8-flash`, fixed model name, not an alias), in Google AI Studio's free tier, with Thinking High and all tools off. It saw only the 16 files in `verification/critic/upload/`, not `mistakes.md` or the logs. The prompt, output and settings screenshots are in `verification/critic/`. I checked every claim in `verification/critic/critic_assessment.md`. One limitation was valid and new (trending first-stage regressors). Three claims were wrong: they concerned points `plan.md` already fixes. 14 of the 15 line numbers were wrong (mistake #10). The sensitivity checks the critic suggested are in `verification/sensitivity_critic_points.py`.
7. **First data report.** Before any analysis, the agent's read-only report on the raw CSV (row counts, min/max, the May 2003 and October 2017 issues) was checked claim by claim with an independent pandas script; all claims held, and the report found four gaps in my own documentation (`verification/data_report_check.md`).
8. **Post-hoc robustness (Run 3).** Every number in `results/robustness.csv` (R1–R7) was recomputed independently by the review assistant and matched to 4 decimals. The figures were checked by eye (two cosmetic flaws kept: "+ -0.1027" in a legend, and a legend covering one point). The audit of the Run 3 log found all 23 tool calls inside the project folder and each script run once. The agent noticed a change to `mistakes.md` that it had not made, showed the evidence (file times, `git diff --stat`) and left the file alone. Mistake #11 (a false overlap claim at h = 24) was found by reading the agent's plan before Build.

## How to reproduce

Requires [uv](https://docs.astral.sh/uv/). Python packages are pinned in `uv.lock`: pandas 3.1.2, statsmodels 0.15.0, matplotlib 3.11.2. There is no randomness, so no seeds are needed.

```
uv sync
uv run python src/01_build_panel.py
uv run python src/02_first_stage.py
uv run python src/03_build_lags.py
uv run python src/04_model1.py
uv run python src/05_model2.py
uv run python src/06_model1_ols_robustness.py
uv run python src/07_adf.py
uv run python src/08_decision_rule.py
uv run python src/09_robustness.py
uv run python src/10_figures.py
uv run python verification/headline_independent.py .
uv run python verification/sensitivity_critic_points.py .
```

The two verification scripts take the project folder as their only argument (`.` when run from the project root). They use numpy and scipy, which are installed as dependencies of pandas and statsmodels. `headline_independent.py` reads `data/derived_run2/model_panel.csv` for the lag check, so it needs Run 2's step 03 to have run.

Run 2 is reproduced the same way with `src_run2/01_build_panel.py` … `src_run2/09_summary.py`. Every script prints its row counts and package versions. Every file in `results/` is made by exactly one script.

## Repository structure

```
my-analysis/
├── AGENTS.md              standing instructions for the agent (rules added after mistakes #3, #7, #8, #9)
├── plan.md                question, theory, test, decision rule, implementation choices C1–C23, post-hoc robustness (C24–C30)
├── data/
│   ├── README.md          data description
│   ├── raw/               sentiment_monthly.csv, never edited
│   ├── derived/           Run 1: panel_base, gap, model_panel
│   └── derived_run2/      Run 2: same steps, built independently
├── src/                   Run 1 code (01–08) and Run 3 code (09 robustness, 10 figures). src/my_analysis/ is an unused package stub created by `uv init`
├── src_run2/              Run 2 code (01–09)
├── results/               Run 1 tables: first_stage, model1, model2, model1_ols, adf, decision; Run 3: robustness.csv, 2 figures
├── results_run2/          Run 2 tables + choices_run2.md + summary_run2.csv
├── logs/                  full OpenCode session logs of Runs 1–3 (JSON)
├── verification/
│   ├── headline_independent.py       headline recomputed without the agent's code
│   ├── sensitivity_critic_points.py  checks of the critic's points
│   ├── data_report_check.md          check of the agent's first data report
│   └── critic/                       critic pair: prompt, settings, exact input (upload/), output, my assessment
├── mistakes.md            agent mistakes log (11 entries)
├── error_analysis.md      mistakes by type, detection, rule effectiveness
└── reflection.md          one-page reflection
```

The git history shows the process. In Run 1 there is one commit per approved step, and `git diff d8ae92f` (the setup commit) shows everything the agent changed afterwards.

## AI use and privacy

- **Analysis and critic:** models allowed by the brief. DeepSeek V4.1 Flash Free (OpenCode) wrote and ran all analysis code in `src/` and `src_run2/`. Gemini 3.8 Flash (Google AI Studio, EU terms) was the critic and saw only the files in `verification/critic/upload/`.
- **Review assistant:** I also used a general-purpose AI chat model as a planning and review assistant. It helped me write the prompts and `plan.md` (including the post-hoc section) and checked the agent's output. It also ran verification scripts on `data/raw/sentiment_monthly.csv`. This model is **not** on the brief's model list (B8 rule 1). The data are public monthly aggregates with no personal data. It did not write the analysis code in `src/` or `src_run2/`.
- OpenCode was opened in the project folder only. No API keys are stored in the repository.
