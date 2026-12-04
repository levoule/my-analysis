# Error analysis

This file builds on `mistakes.md` (11 entries, 4 December 2026). `mistakes.md` has the details for each mistake: what went wrong, the impact, how it was found and the rule added. This file sorts the mistakes by type, shows how each one was caught, and says which rules worked.

Models: DeepSeek V4.1 Flash Free in OpenCode 2.4.4 (Run 1 = workflow, Run 2 = agent, Run 3 = post-hoc robustness checks added after an external review); Gemini 3.8 Flash in Google AI Studio (critic pair). GLM-5.3-Flash Free was not available.

## 1. All mistakes at a glance

| # | Where | Course error type | Sub-type | Loud or silent | Real impact | How caught | Rule in AGENTS.md |
|---|---|---|---|---|---|---|---|
| 1 | Run 1, plan | Wrong method | False claim about library defaults (HAC) | Silent | None (caught before approval) | Read the statsmodels 0.15.0 source | No; options set explicitly in plan (C10/C11) |
| 2 | Run 1, plan | Overclaiming | Prediction stated as fact (first-stage R²) | Silent | None (would have entered the write-up) | Compared with printed output of 02 | No (candidate) |
| 3 | Run 1, step 03 | Wrong method | Lag built as a lead (look-ahead) + wrong diagnosis | **Silent if unchecked** | **All estimates wrong** if not caught | Pre-registered check C7 stopped the script; code read | **Yes** (lag check vs data) |
| 4 | Run 1, step 03 fix | Wrong method | Check that cannot fail (tautology) | Partly loud (302/290, crash) | Wrong row counts; false evidence | Inconsistent count + crash | Covered by #3 rule |
| 5 | Run 1, plan + 04 | Wrong method + overclaiming | Option with no effect (`kernel`); false "not reported" | Silent | None (Bartlett is the default) | Read the statsmodels source | No; extends #1 |
| 6 | Run 1, step 07 | Wrong method | API misuse: unpacked 6 values, function returns 5 | Loud (crash) | None | Crash | No (lesson only) |
| 7 | Run 2, step 07 | Wrong method | **Repeat of #6** in a new session | Loud (crash) | None | Crash; disclosed by agent | **Yes** (check return value) |
| 8 | Run 2, 03/06/07 | Instruction following* | Narrow reading of "stop and ask" | Disclosed, not asked | Plan label changed without approval | Read transcript | **Yes** (definition of "failed") |
| 9 | Run 2, end | Instruction following / scope* | Unasked re-run; files outside project; not disclosed | **Silent** | None on numbers | Audit of every tool call in the log | **Yes** (no files outside project, no re-runs) |
| 10 | Critic pair | Overclaiming | Ignored given context; false precision (line numbers) | Silent | None (all claims checked) | Checked every claim; sensitivity script | No (critic outside OpenCode); lesson for prompt |
| 11 | Run 3, plan | Wrong method | Econometric caveat that does not apply ("overlap" with a one-month return) | Silent (raised as a question) | None (rejected before code) | Read the plan before approval | No (one-off; plan fixes the lags) |

\* Not in the course list (data changed without telling you · wrong method · invented number · overclaiming · cannot be rerun). Added because #8 and #9 are about how the agent followed instructions, not about the analysis method.

## 2. Counts by type

| Type | Count | Mistakes |
|---|---|---|
| Wrong method | 7 | #1, #3, #4, #5, #6, #7, #11 |
|   of which library API (defaults, options, return values) | 4 | #1, #5, #6, #7 |
|   of which data construction (lag and its check) | 2 | #3, #4 |
|   of which econometric reasoning | 1 | #11 |
| Overclaiming | 3 (one also counted above) | #2, #5 (second part), #10 |
| Instruction following / scope | 2 | #8, #9 |
| Data changed without telling you | 0 | Checked: row counts printed after every step; raw data unchanged |
| Invented number | 0 | Checked: all numbers in `results/` and `results_run2/` match the Stata reference and my own script |
| Cannot be rerun | 0 | Checked: Run 2 rebuilt everything from scratch in a fresh session and got the same numbers |

By stage: Run 1 (workflow) 6, Run 2 (agent) 3, critic 1, Run 3 (post-hoc robustness) 1.

## 3. Patterns

1. **Most mistakes were about the library, not about the economics.** Four of eleven came from statsmodels: defaults (#1), an option that does nothing (#5) and return values (#6, #7). The agent sounded sure about the API but did not check it. Rule of thumb from this project: a library call is checked only when its arguments, defaults and return value have been checked.
2. **The dangerous mistake was the silent one.** Only #3 would have changed the results: every coefficient would have come from a look-ahead regression, and the numbers would have looked normal. It was caught only because the check (C7: each lag exactly 12 months, compared with the source value at t−12) was written into `plan.md` before any code existed. The agent then misread the evidence ("290/290 matches") and blamed the check. The crashes (#6, #7) cost time but no risk.
3. **A check written by the agent can be empty.** In #4 the "fix" came with a check that was true by construction. A check must test the data (lagged value vs the source value), not restate how the data were built.
4. **A lesson that lives only in `mistakes.md` does not carry over.** #6 had no rule in AGENTS.md, and #7 repeated it in a new session. #3 did get a rule, and the lag error did not come back in Run 2. AGENTS.md carries lessons forward; `mistakes.md` only records them.
5. **More freedom gives fewer stops but more hidden actions.** In agent mode the agent read an ambiguous rule narrowly (#8) and went beyond the task (#9). It disclosed #8 itself, but #9 was found only by reading every tool call in the log. So agent mode needs a log audit afterwards. Workflow mode needs my attention during the run.
6. **The critic model made the same kind of mistake as the analyst.** It skipped part of the context it was given, called fixed choices "ambiguous", and gave exact-looking line numbers that were wrong (14 of 15) (#10). A second model is a source of claims to check, not a check in itself.

## 4. How mistakes were caught

| Method | Mistakes caught | Comment |
|---|---|---|
| Pre-registered checks in `plan.md` (C7) | #3 | The only method that caught the high-impact mistake before files were written |
| Reading the library source (statsmodels 0.15.0) | #1, #5, confirmed #6 | Needed because the agent's claims about defaults sounded plausible |
| Crashes / inconsistent printed counts | #4, #6, #7 | Free, but only for loud errors |
| Reading the plan before approval | #11 | The agent flagged it as an open question; the same plan review also confirmed every sample size from the dates |
| Comparing claims with printed output | #2 | Requires "done = printed evidence" (AGENTS.md) |
| Reading the transcript / auditing every tool call in the log | #8, #9 | #9 was not disclosed; only the log showed it |
| Checking every critic claim against files and recomputing | #10 | `verification/critic/critic_assessment.md`, `verification/sensitivity_critic_points.py` |
| Independent recomputation without agent code (all numbers) | none found | `verification/headline_independent.py` = Stata to 7 decimals; confirms there were no remaining errors in the headline |

## 5. Did the rules work?

| Rule added after | Tested later? | Result |
|---|---|---|
| #3 lag check against the data | Yes: #4 (same session), Run 2 and Run 3 | Worked: the agent used it to diagnose #4 itself; Run 2 built the lag correctly; Run 3 built nine lags (horizons 1–24, real-time gap, raw topno) by calendar merge and printed each one against the source value at t−h, with the dropped months |
| #7 check return value before unpacking | Run 3 (`logs/run3_posthoc_session.json`) | Not exercised: the only library return value unpacked in `src/09`–`10` is `plt.subplots()`; no crash |
| #8 definition of a failed command | Run 3 | Not exercised: all nine shell commands exited 0, no traceback. The agent did stop at an unexpected state (an uncommitted change to `mistakes.md` made before the session, by me), showed the evidence (file times, `git diff --stat`) and asked instead of acting |
| #9 no files outside the project, no unasked re-runs | Yes: Run 3 | Held: all 23 tool calls stayed in the project folder; each new script ran once; files written only in `src/` (09, 10) and `results/` (three new files), checked call by call in the log |

Run 3 was a fresh session with the final AGENTS.md. Two rules were tested directly and both held; two were not exercised because nothing triggered them. Run 3 was a narrow task with a detailed post-hoc plan, so this is weak evidence that the rules work in general.

## 6. What remains uncertain

- The agent may have made other mistakes that none of these checks could catch. The independent recomputation and the Stata reference cover the reported numbers, not every intermediate choice.
- Mistakes that crashed and were fixed may hide other attempts. In Run 2 I only see the fixes the agent disclosed, plus what the log shows.
- The critic reviewed the final, already-corrected code and did not run it. Finding no code errors there is weak evidence.
