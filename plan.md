# plan.md

Fixed before any analysis. Ask before changing anything here.

## Question
Does the sentiment gap between wealthy stockholders and households that own no stocks predict the U.S. market excess return 12 months ahead?

## Theory
Sentiment-driven mispricing (Baker & Wurgler, 2006, 2007): when the investors who set prices are unusually optimistic, prices rise above fundamentals and later returns are lower as prices correct. Wealthy stockholders hold most of the stock market, so their optimism relative to non-owners measures sentiment among the investors who actually trade. A wider gap should therefore predict lower future market excess returns.

Small DAG (arrow = "predicts", not "causes"):
gap (top-third minus non-owners, net of the business cycle) at month t-12 → rmrf at month t (expected sign: negative)
Business cycle (indprod, consdur, consnon, consserv, recession) → gap, and → rmrf. This is why the gap is first cleaned of the business cycle.

## Data
data/raw/sentiment_monthly.csv, 302 months (Nov 1998 – Dec 2023). Column meanings and units in data/README.md. rmrf is in percent per month.

## Variables (build in this order)
1. topno = sentiment_topthird − sentiment_nostock (all 302 months).
2. First stage: OLS of topno on a constant, indprod, consdur, consnon, consserv, recession, on all 302 months. gap = the residual. Report the first-stage coefficients and R².
3. gap_L12 = gap from 12 months earlier (gap at t−12 is matched with rmrf at t). The first 12 months have no lagged value and drop out. Print the number of rows before and after.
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
