# Mistakes log

## 1. Wrong claim about library defaults (4 Dec 2026, Run 1 plan, DeepSeek V4.1 Flash Free, Plan mode)
- What: the agent proposed HAC options "use_correction=True" and "t with df_resid" as "statsmodels default". In statsmodels 0.15.0 the HAC defaults are use_correction=False and use_t=False.
- Error type: wrong method (false claim about a tool's defaults).
- Impact if accepted: SEs and p-values computed with settings different from the ones the plan describes, silently.
- How found: checked statsmodels 0.15.0 source (get_robustcov_results) before approving the plan.
- Rule added: none yet; options are now set explicitly and printed from the results object (plan.md, Implementation choices C10/C11).

## 2. Prediction stated as fact (4 Dec 2026, Run 1 plan, DeepSeek V4.1 Flash Free, Plan mode)
- What: in the plan (note A5) the agent wrote that the first stage "will have a very high R²" and that the residual will be "small in variance". Script 02 gives R² = 0.342 and sd(gap) = 4.47 vs sd(topno) = 5.51: neither holds.
- Error type: overclaiming (unverified expectation written as a fact, without "I am not sure").
- Impact if accepted: a wrong statement about the first stage would have gone into the limitations / write-up.
- How found: compared the plan note with the printed output of src/02_first_stage.py (results/first_stage.csv).
- Rule added: none yet; candidate rule: "Do not predict results before the script has run; mark expectations as expectations."
