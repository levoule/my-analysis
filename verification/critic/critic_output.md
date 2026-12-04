### A. Audit Table by `plan.md` Step

| Step | File | Verdict | Evidence (quoted line or value) |
|---|---|---|---|
| Variables 1 (`topno`) | `src/01_build_panel.py` | matches plan | Line 69: `df["topno"] = df["sentiment_topthird"] - df["sentiment_nostock"]`; lines 81–86: carries `date`, `topno`, `rmrf`, `sent_o` forward for all 302 months. |
| Variables 2 (First stage OLS & `gap`) | `src/02_first_stage.py` | matches plan | Line 29: `MACRO = ["indprod", "consdur", "consnon", "consserv", "recession"]`; lines 71–72: `X = sm.add_constant(df[MACRO], has_constant="add")`, `res = sm.OLS(y, X).fit(cov_type="nonrobust")`; line 90: `df["gap"] = res.resid`. |
| Variables 2 (First stage output) | `results/first_stage.csv` | matches plan | `nobs`: `302`, `r2`: `0.3420263771427403`, `adj_r2`: `0.330911957837719`, terms: `const`, `indprod`, `consdur`, `consnon`, `consserv`, `recession`. *(Numerical point estimates cannot verify without raw data execution.)* |
| Variables 3 & 4 (`gap_L12` & `sent_o_L12`) | `src/03_build_lags.py` | matches plan | Line 57: `lag_src = df[["date", "gap", "sent_o"]].rename(columns={"date": "lag_date", "gap": "gap_L12", "sent_o": "sent_o_L12"})`; line 63: `df["lag_date"] = df["date"] - pd.DateOffset(months=LAG_MONTHS)`; lines 68–70: first 12 months drop out to `NaN`, exactly 290 lagged rows matched. |
| Test: Model 1 (Headline) | `src/04_model1.py` | matches plan | Line 34: `NW_KWDS = {"maxlags": LAG_MONTHS, "weights_func": weights_bartlett, "use_correction": True}`; lines 67–69: `X = sm.add_constant(df[["gap_L12"]], has_constant="add")`, `res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds=NW_KWDS, use_t=True)`. Drops first 12 rows to leave $N=290$. |
| Test: Model 1 output | `results/model1.csv` | matches plan | `model1,gap_L12,-0.10267619354995969,0.04887136750943589,-2.100947830652281,0.03651459175790832,...`, `nobs`: `290`, `cov_type`: `HAC`, `maxlags`: `12`. *(Numerical point estimates cannot verify without raw data execution.)* |
| Test: Model 2 (With `sent_o_L12`) | `src/05_model2.py` | matches plan | Lines 67–69: `X = sm.add_constant(df[["gap_L12", "sent_o_L12"]], has_constant="add")`, `res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds=NW_KWDS, use_t=True)`. Line 101: prints `rho = df["gap_L12"].corr(df["sent_o_L12"])`. |
| Test: Model 2 output | `results/model2.csv` | matches plan | `model2,gap_L12,-0.13149044843909122,0.049414769281840146,-2.6609544140361647,0.008230625358299,...`, `nobs`: `290`, `r2`: `0.03458977328658408`. *(Numerical point estimates cannot verify without raw data execution.)* |
| Test: Robustness (Plain OLS SE) | `src/06_model1_ols_robustness.py` | matches plan | Lines 67–69: `X = sm.add_constant(df[["gap_L12"]], has_constant="add")`, `res = sm.OLS(y, X).fit(cov_type="nonrobust")`; lines 86–101: cross-checks coefficients against `results/model1.csv` with zero difference tolerance. |
| Test: Robustness output | `results/model1_ols.csv` | matches plan | `model1_ols,gap_L12,-0.10267619354995969,0.06312628278904578,-1.6265205079963452,0.10493259259891778,...`, `cov_type`: `nonrobust`. Identical point estimates to `model1.csv`. *(Numerical point estimates cannot verify without raw data execution.)* |
| Test: ADF diagnostic | `src/07_adf.py` | matches plan | Lines 77–89: `adfuller(x, maxlag=LAGS, regression=REGRESSION, autolag=None, result_object=False)` executed on `topno`, `gap`, and `rmrf` with `LAGS = 12`, `REGRESSION = "c"`. |
| Test: ADF diagnostic output | `results/adf.csv` | matches plan | Reports `adf_stat`, `p_value`, `usedlag`: `12`, `nobs`: `289`, critical values (1%, 5%, 10%), and `reject_5pct`: `True` for all three series on 1998-11 to 2023-12. *(Numerical values cannot verify without raw data execution.)* |
| Decision rule | `src/08_decision_rule.py` | matches plan | Lines 53–57: extracts `b` and `p_value` from `results/model1.csv` and `results/model2.csv`; tests `cond_b = bool(b < 0)` and `cond_p = bool(p < 0.05)`. |
| Decision rule output | `results/decision.csv` | matches plan | `headline decision,model1,gap_L12,-0.10267619354995969,0.03651459175790832,True,True,SUPPORT,...` and `second question,model2,gap_L12,-0.13149044843909122,0.008230625358299,True,True,SUPPORT,...`. Follows decision rule strictly. |

---

### B. Findings

1. **Independent numerical recalculation of point estimates and test statistics cannot be verified**
   - **File and line**: All outputs in `results/` (`first_stage.csv`, `model1.csv`, `model2.csv`, `model1_ols.csv`, `adf.csv`, `decision.csv`).
   - **What is wrong**: The raw input dataset `data/raw/sentiment_monthly.csv` was not provided to the reviewer, and external execution is disabled. Therefore, whether the raw data values produce the exact regression coefficients (e.g. `b = -0.10267619354995969` in `results/model1.csv` or `p = 0.03651459175790832`) cannot be verified independently.
   - **Why it matters**: If there were underlying data truncation, encoding corruption, or precision loss in the unprovided raw data, the headline numerical results and the resulting decision outcome could change.
   - **How to check**: Run scripts `01_build_panel.py` through `08_decision_rule.py` in an environment containing `data/raw/sentiment_monthly.csv` under `pandas` and `statsmodels` 0.15.0 and diff generated CSVs against `results/`.
   - **Confidence**: High.

---

### C. Ambiguities in `plan.md` That Could Lead Two Analysts to Different Numbers

1. **Stationarity / transformation of macroeconomic regressors in the first stage**
   - *Ambiguity*: `plan.md` §Variables 2 dictates an "OLS of topno on a constant, indprod, consdur, consnon, consserv, recession, on all 302 months." However, `data/README.md` explicitly notes that `indprod`, `consdur`, `consnon`, and `consserv` are upward-trending level series, not stationary growth rates.
   - *Impact*: An analyst following standard time-series practice would transform trending series into growth rates (log-differences) or detrend them to avoid spurious correlation. An analyst taking the text literally (as was done here) regresses on raw levels. This choice substantially changes the first-stage residuals (`gap`) and thus changes all downstream estimates in Models 1 and 2.
2. **Lag specification and model selection in the Augmented Dickey-Fuller test**
   - *Ambiguity*: `plan.md` §Test specifies an "Augmented Dickey-Fuller test with a constant and no trend, 12 lags, on topno, gap and rmrf."
   - *Impact*: In `statsmodels.tsa.stattools.adfuller`, the argument `maxlag=12` defaults to selecting the optimal lag length via AIC (`autolag='AIC'`) unless `autolag=None` is explicitly supplied (depends on library version, please check). One analyst might interpret "12 lags" as maximum candidate lags with AIC selection, while another forces exactly 12 lags (`autolag=None`), producing different test statistics and degrees of freedom.
3. **Newey-West small-sample adjustments and degrees of freedom**
   - *Ambiguity*: `plan.md` §Test states "Newey-West (HAC) standard errors, Bartlett kernel, 12 lags", but leaves open whether small-sample degrees-of-freedom corrections are applied and whether inference uses standard normal critical values ($z$) or Student's $t$ critical values.
   - *Impact*: In `statsmodels`, HAC standard errors can be computed with or without finite-sample scale adjustment (`use_correction=True` vs. `False`), and p-values default to normal asymptotics unless `use_t=True` is specified. For $N=290$ and a marginal headline p-value ($p = 0.0365$), toggling finite-sample corrections and normal vs. $t$ distributions alters standard errors and p-values, potentially shifting borderline outcomes across the $p=0.05$ decision boundary.
4. **Treatment of known data irregularities (May 2003 and October 2017)**
   - *Ambiguity*: `plan.md` §Limits acknowledges that May 2003 sentiment was linearly interpolated and that October 2017 `sent_o` equals `sent`, but `plan.md` does not specify whether to retain, drop, or dummy out these months.
   - *Impact*: If an analyst drops the artificial May 2003 observation (and consequently the 12-month forward return at May 2004), the sample size drops from $N=290$ to $N=289$ or $288$, altering the regression coefficients and standard errors.