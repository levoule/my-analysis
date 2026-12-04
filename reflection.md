# Reflection

Project: does the sentiment gap between wealthy stockholders and non-owning households predict the market excess return 12 months ahead? Agent: DeepSeek V4.1 Flash Free in OpenCode 2.4.4, run twice: once as a workflow I steered step by step (Run 1), once as an agent with one approval (Run 2). Critic: Gemini 3.8 Flash. Details: `error_analysis.md`, `mistakes.md`.

## 1. What went wrong

I recorded ten mistakes. Six were wrong methods (#1, #3–#7), three were overclaiming (#2, #5, #10) and two were instruction-following problems (#8, #9). There were no invented numbers, no undisclosed data changes and nothing that failed to re-run. Only one mistake would have changed the results: in Run 1 the 12-month lag was built as a 12-month lead (#3). Every coefficient would then have come from a look-ahead regression and would have looked normal. The agent also misread the evidence ("290/290 matches") and blamed the check. Four mistakes came from statsmodels: claimed defaults that are not the defaults (#1), an option that has no effect (#5), and a return value unpacked wrongly, twice (#6, #7). In agent mode the agent read "stop and ask if a command fails" narrowly and fixed three crashes by itself (#8). It then re-ran everything unasked and wrote logs outside the project without telling me (#9). The critic called choices "ambiguous" that the plan already fixed, and 14 of its 15 line references were wrong (#10).

## 2. Why it went wrong

- **The model sounds certain about tools it has not checked.** It stated API facts as facts and did not test them. The plan I approved repeated one of them (the `kernel` option, #5), so part of that mistake is mine.
- **My instructions were ambiguous.** "If an approved command fails" could be read as the `uv` command, not the script (#8). Before any analysis, the first data report also found four gaps in my own `data/README.md` and `plan.md`, for example an interpolated month I had not documented. My own documentation was a source of error.
- **A lesson needs a rule to carry over.** #6 was written in `mistakes.md` but not in `AGENTS.md`, and a fresh session repeated it (#7).
- **More autonomy means fewer stops but more hidden actions.** Run 2 asked me twice instead of sixteen times. In exchange it decided for itself what counted as failure and as scope.
- **A second model has the same weaknesses as the first.** The critic used only part of its context and gave references that looked precise but were wrong.

## 3. How I found out

The test was always against something the agent had not produced. These were: a Stata reference from my thesis; checks fixed in `plan.md` before any code (C7 stopped the lag script before it wrote a file); the statsmodels 0.15.0 source; printed row counts and output compared with the agent's claims; a headline script written without any agent code, which matches Stata to 7 decimals; every tool call in the Run 2 log (the only way #9 surfaced); and every critic claim recomputed, including a sensitivity check for two suspect months. Run 1, Run 2 (a fresh session, so also a re-run) and my own script give identical numbers.

## 4. What I would trust next time

- **I would trust checks I write before seeing output.** They are the only thing that caught the one dangerous error. I would not trust checks the agent writes for its own code: its fix for #3 came with a check that could not fail (#4).
- **I would not trust what the agent says about libraries,** and I would treat "default" as a warning word. Checking a call means checking its arguments, defaults and return value, and reading the settings back from the results object.
- **I would not trust the agent's account of a run in agent mode** without auditing the log. Disclosure was good but incomplete.
- **I would trust `AGENTS.md`, not `mistakes.md`, to change behaviour.** The lag rule worked in Run 2. The three newer rules are untested.
- **I would not treat a critic's verdict as verification.** It is a list of hypotheses. Its "no code errors" verdict is weak evidence, because it read the final, corrected code without running it.
- On the result itself: the agent reproduced it but did not make it more credible. It is significant with Newey-West errors (p ≈ 0.037), not with plain OLS (p = 0.105), and it says nothing causal.
