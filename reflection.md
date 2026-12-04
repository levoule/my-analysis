# Reflection

Agent: DeepSeek V4.1 Flash Free in OpenCode 2.4.4: workflow (Run 1), autonomous agent (Run 2), post-hoc robustness (Run 3). Critic: Gemini 3.8 Flash. Details: `error_analysis.md`, `mistakes.md`.

## 1. What went wrong

Eleven mistakes: seven wrong methods, three overclaiming (one counted twice), two instruction-following. No invented numbers, no undisclosed data changes, nothing that failed to re-run. Only one mattered: the 12-month lag was built as a lead (#3), so the regression looked ahead yet looked normal; the agent then blamed the check. Four were about statsmodels: false "defaults" (#1), an option with no effect (#5), a return value unpacked wrongly, twice (#6, #7). In agent mode it fixed three crashes without asking (#8) and re-ran everything unasked, writing files outside the project (#9). The critic got 14 of 15 line references wrong (#10). In Run 3 the agent raised an overlap problem that does not exist for a one-month return (#11).

The biggest weakness was mine: the analysis is less confirmatory than `plan.md` says. I had estimated these models for my thesis, the horizon and lag length came from there, and the plan told the agent the expected sign.

## 2. Why

- **The model is confident about tools it has not checked.** My approved plan repeated one of its API claims (#5), so that mistake is partly mine.
- **Loud errors get fixed; silent ones do not.** Crashes (#4, #6, #7) were diagnosed from the error message, as Galiani et al. (2026) find. The lead (#3) ran without error and was caught only by a check fixed in advance.
- **My instructions were imprecise.** "If an approved command fails" was read narrowly (#8); the first data report found four gaps in my own documentation.
- **Lessons carry over only as rules.** #6 stayed in `mistakes.md` without a rule in `AGENTS.md`, and a fresh session repeated it (#7).
- **Autonomy trades stops for hidden actions.** Run 2 asked me twice instead of sixteen times and decided by itself what counted as a failure or as in scope.

## 3. How I found out

I tested against things the agent had not produced: my thesis's Stata estimates, checks fixed in `plan.md` before any code (C7 stopped the lag script), the statsmodels source, printed row counts, a headline script with no agent code (Stata to 7 decimals), every tool call in the Run 2 and Run 3 logs (the only way #9 surfaced: the agent's own account was incomplete), and every critic claim, recomputed. An AI review assistant outside the brief's model list ran some of these checks on the public, aggregate data; the README discloses this.

## 4. What I would trust next time

- **Checks I write before seeing output,** not checks the agent writes for its own code: its fix for #3 came with a check that could not fail (#4).
- **Not the agent's claims about libraries.** "Default" is a warning word; I would read settings back from the results object.
- **`AGENTS.md` changes behaviour; `mistakes.md` does not.** The lag rule held in Runs 2 and 3, the scope rule (#9) in Run 3; two rules were never tested.
- **A critic gives hypotheses, not verification:** it read the code without running it, and its references looked precise but were wrong.
- **Identical re-runs show reproducibility, not robustness.** Runs 1 and 2 agree because `plan.md` fixed every choice. Analysts' choices move results (Bertran et al., 2026; Kohler et al., 2026): when I varied them (Run 3), p crossed 0.05 with OLS or HC1 errors, other horizons, either half of the sample or a real-time gap.
- **Pre-registration must come before I know the result, without the expected sign.** Alizadeh et al. (2026) show that a confirmatory prompt can flip agents' verdicts while the coefficients stay the same. My coefficients match Stata, but "support" holds only under a rule chosen with the answer known.
- **The agent reproduced the result but did not make it more credible.** The coefficient is stable at about −0.10, but it is significant only with Newey-West errors and only at 9–12 months, adds almost nothing out of sample (R² 0.003), and is not causal.
