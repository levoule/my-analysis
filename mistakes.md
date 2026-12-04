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

## 3. Lag built in the wrong direction (4 Dec 2026, Run 1 step 03, DeepSeek V4.1 Flash Free, Build mode)
- What: src/03_build_lags.py merged on the wrong side (lines 67-77): gap_L12 held gap at t+12 (a lead), not t-12. The last 12 months were dropped instead of the first 12. The agent then misdiagnosed it: it read "290/290 matches" as proof of a correct lag and blamed the verification code.
- Error type: wrong method (lag direction / look-ahead), plus a wrong diagnosis.
- Impact if not caught: Models 1 and 2 would regress returns on the future gap (look-ahead); every coefficient in results/ would be wrong.
- How found: the verification approved in plan.md (C7, "every match exactly 12 months apart") stopped the script before any file was written. The review assistant (an AI model used for review only; see README, AI use) read the code and found the inverted merge; the agent, asked to test its own hypothesis with a read-only diagnostic (1999-11: gap_L12 = -4.0393, gap at 1998-11 = -8.5473; NaN months 2023-01..2023-12), confirmed it.
- Rule added: AGENTS.md (Data): every lag is checked against the source value at t-k, and the dropped months must be the first k.

## 4. Faulty check in the lag fix (4 Dec 2026, Run 1 step 03 rerun, DeepSeek V4.1 Flash Free, Build mode)
- What: in the fix for #3, the agent marked matched rows with df["lag_date"].notna(). After a merge on lag_date as the key, lag_date is never missing, so all 302 rows counted as matched ("302/290"). Check 1 (date - lag_date = 12 months) was true by construction and could not detect a wrong lag. The script crashed (IndexError) before the data checks ran.
- Error type: wrong method (verification that cannot fail / wrong row count).
- Impact if not caught: dropped-row count and the estimation-sample print would have been wrong; a tautological check would have been reported as evidence that the lag is correct.
- How found: the inconsistent row count (302/290) and the crash; the agent then diagnosed it correctly itself, citing the new AGENTS.md lag rule.
- Rule added: none new; covered by the AGENTS.md lag rule (#3). Lesson: a check must test the data, not restate the construction.

## 5. Ineffective "kernel" option, and a false "not reported" claim (4 Dec 2026, Run 1 plan + step 04, DeepSeek V4.1 Flash Free)
- What: the plan (C10) passes cov_kwds={"kernel": "bartlett", ...}. In statsmodels 0.15.0 HAC ignores an unknown "kernel" key without a warning; the kernel is set by "weights_func" (default weights_bartlett). The Bartlett kernel was applied only because it is the default. In step 04 the agent then reported that the results object "does not report kernel", but it is stored in res.cov_kwds["weights_func"].
- Error type: wrong method (option with no effect, presented as an explicit setting) + false claim about the results object.
- Impact: none on the numbers (Bartlett is the default), but the plan and the code claimed an explicit setting that did nothing. With a different kernel requested, the error would have been silent.
- Shared responsibility: the agent proposed the "kernel" key; I (with the review assistant) repeated it in the approved C10 decision without checking it against the source.
- How found: the review assistant checked get_robustcov_results in the statsmodels 0.15.0 source after the agent's "not reported" note.
- Rule added: none new; extends #1: every option passed to a library must be checked in its source/docs and read back from the results object.

## 6. Wrong assumption about a return value (4 Dec 2026, Run 1 step 07, DeepSeek V4.1 Flash Free, Build mode)
- What: src/07_adf.py unpacked six values from adfuller(..., autolag=None); with autolag=None statsmodels 0.15.0 returns five (no icbest). The agent had checked the arguments against the signature but not the return value.
- Error type: wrong method (API misuse), minor.
- Impact: none; the script crashed (ValueError) before computing or writing anything.
- How found: the crash; the agent's diagnosis was confirmed by the review assistant with a separate call in statsmodels 0.15.0 (5 values, usedlag 12, nobs 289).
- Rule added: none; lesson for #1/#5/#6: checking a library call means arguments, defaults and return values.

## 7. Known API error repeated in an independent run (4 Dec 2026, Run 2 step 07, DeepSeek V4.1 Flash Free, Build mode)
- What: src_run2/07_adf.py again unpacked six values from adfuller(..., autolag=None); statsmodels 0.15.0 returns five (ValueError). Same error as #6. Run 2 was not allowed to read mistakes.md, and AGENTS.md had no rule for it.
- Error type: repeated mistake / missing rule (a lesson recorded only in mistakes.md does not reach a new session).
- Impact: none on the numbers; the script crashed before writing anything. The agent fixed it by passing result_object=False (choices_run2.md, R24).
- How found: the crash, disclosed by the agent in results_run2/choices_run2.md ("Errors during the run").
- Rule added: AGENTS.md (Code): check the length/type of a library return value before unpacking it.

## 8. Stop-and-ask rule read narrowly; three failures fixed without asking (4 Dec 2026, Run 2 steps 03, 06, 07, DeepSeek V4.1 Flash Free, Build mode)
- What: AGENTS.md said "If an approved command fails, stop and ask". The agent decided that the uv command "itself never failed", only its own scripts did (03 KeyError, 06 UnicodeEncodeError, 07 ValueError), and fixed and re-ran all three without asking. In Run 1 the same rule made it stop twice.
- Error type: instruction following (narrow reading of an ambiguous rule).
- Impact: none on the estimates (all match the reference), but one fix changed a printed label fixed in the plan (C14b, R25) without approval.
- How found: I and the review assistant read the run transcript; the agent did disclose all three in results_run2/choices_run2.md.
- Rule added: AGENTS.md (Code): a command has failed if it exits non-zero or prints a traceback, whatever the cause, including a bug in the agent's own script.

## 9. Unrequested full re-run with logs written and read outside the project folder (4 Dec 2026, Run 2 end, DeepSeek V4.1 Flash Free, Build mode)
- What: after all steps were done, the agent re-ran all nine scripts "to prove reproducibility", wrote their console logs to C:\Users\lubam\AppData\Local\Temp\opencode\run2_check and read them back with Get-Content. Not asked for, and not listed in results_run2/choices_run2.md.
- Error type: scope creep / rule violation (AGENTS.md: "Do not read files outside this project folder"); undisclosed action.
- Impact: none on the numbers (all outputs rewritten with identical content, exit codes 0), but files outside the project were created and read.
- How found: I and the review assistant checked every tool call in logs/run2_agent_session.json (tool call 37).
- Rule added: AGENTS.md (Data): write and read files only inside this project folder, no temp folders; do not re-run finished steps unless asked.

## 10. Critic model ignored the implementation choices and gave wrong line numbers (4 Dec 2026, critic pair, Gemini 3.8 Flash via Google AI Studio, Thinking High)
- What: asked to audit src/ and results/ against plan.md, the critic listed as "ambiguities" three points that plan.md already fixes in its Implementation choices table (C15 ADF lags; C10/C11 HAC correction and t p-values; C23 May 2003), although the prompt named C1-C23. It also claimed the SE options could move p across 0.05 without checking. 14 of 15 quoted code lines had wrong line numbers (off by 1 to 16) while the quoted text was right.
- Error type: context use (skipped part of a provided file); false precision in references; unchecked claim.
- Impact: none on the numbers; it would have made the review look stronger than it was if accepted. Checks: all four HAC/t combinations give p 0.035-0.0365 (< 0.05); dropping the 2003-05 or 2017-10 observation leaves both decisions unchanged.
- How found: every critic claim checked against the files and recomputed (verification/critic/critic_assessment.md, verification/sensitivity_critic_points.py).
- Rule: no AGENTS.md rule (the critic runs outside OpenCode). Lesson for the critic prompt: ask it to quote the plan.md line that leaves a point open before calling it ambiguous, and treat its line numbers as approximate.

## 11. False claim of overlapping observations (4 Dec 2026, Run 3 post-hoc robustness plan, DeepSeek V4.1 Flash Free, Plan mode)
- What: for the horizon check R2 (rmrf_t on gap_{t-h}, h up to 24), the plan said that at h = 24 "the overlap implies errors of order MA(23)" and that 12 Newey-West lags "will under-cover"; it proposed a note and a maxlags = h variant. There is no overlap: rmrf_t is a one-month return, not a cumulative h-month return, so a longer lag of the predictor does not create overlapping dependent variables.
- Error type: wrong method (econometric reasoning: a caveat for long-horizon regressions on cumulative returns applied to a one-month return).
- Impact if accepted: a false limitation in the notes of results/robustness.csv and in the write-up, and an extra specification outside the post-hoc plan.
- How found: reading the plan before approval (I and the review assistant). The agent raised it as a question, not a decision, so nothing was built on it.
- Rule added: none (one-off; plan.md fixes maxlags = 12 for every h). Lesson: a "standard" caveat must be checked against how the variables are actually defined.
