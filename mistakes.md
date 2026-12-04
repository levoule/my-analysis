# Mistakes log

## 1. Wrong claim about library defaults (4 Dec 2026, Run 1 plan, DeepSeek V4.1 Flash Free, Plan mode)
- What: the agent proposed HAC options "use_correction=True" and "t with df_resid" as "statsmodels default". In statsmodels 0.15.0 the HAC defaults are use_correction=False and use_t=False.
- Error type: wrong method (false claim about a tool's defaults).
- Impact if accepted: SEs and p-values computed with settings different from the ones the plan describes, silently.
- How found: checked statsmodels 0.15.0 source (get_robustcov_results) before approving the plan.
- Rule added: none yet; options are now set explicitly and printed from the results object (plan.md, Implementation choices C10/C11).
