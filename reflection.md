# Reflection

Agent: DeepSeek V4.1 Flash Free in OpenCode 2.4.4, run as a step-by-step workflow (Run 1) and as an autonomous agent (Run 2). Critic: Gemini 3.8 Flash. Details: `error_analysis.md`, `mistakes.md`.

## 1. What went wrong

Ten mistakes: six wrong methods, three overclaiming, two instruction-following. No invented numbers, no undisclosed data changes, and nothing that failed to re-run. Only one mistake mattered for the results. The 12-month lag was built as a lead (#3), which would have made every estimate a look-ahead regression that still looked normal. The agent then misread its own evidence and blamed the check. Four mistakes were about statsmodels: false "defaults" (#1), an option with no effect (#5) and a return value unpacked wrongly, twice (#6, #7). In agent mode it fixed three crashes without asking (#8), and it re-ran everything unasked, writing logs outside the project without telling me (#9). The critic called fixed choices "ambiguous" and got 14 of 15 line references wrong (#10).

## 2. Why

- **The model is confident about tools it has not checked.** My approved plan repeated one of its API claims (#5), so that mistake is partly mine.
- **My own instructions and documentation were imprecise.** "If an approved command fails" was read narrowly (#8). The first data report found four gaps in my `data/README.md` and `plan.md`.
- **Lessons carry over only as rules.** #6 stayed in `mistakes.md` without a rule in `AGENTS.md`, and a fresh session repeated it (#7).
- **Autonomy trades stops for hidden actions.** Run 2 asked me twice instead of sixteen times, and decided by itself what counted as a failure and what was in scope.
- **A second model shares the first one's weaknesses:** partial use of its context and references that look precise but are wrong.

## 3. How I found out

I always tested against something the agent had not produced:
- a Stata reference from my thesis;
- checks fixed in `plan.md` before any code existed (C7 stopped the lag script before it wrote anything);
- the statsmodels source;
- printed row counts and output;
- a headline script written without agent code, which matches Stata to 7 decimals;
- an audit of every tool call in the Run 2 log (the only way #9 surfaced);
- every critic claim, recomputed.

Run 1, Run 2 (a fresh session) and my own script give identical numbers.

## 4. What I would trust next time

- **I would trust checks I write before seeing output,** not checks the agent writes for its own code: its fix for #3 came with a check that could not fail (#4).
- **I would not trust the agent's claims about libraries.** "Default" is a warning word. I would check arguments, defaults and return values, and read the settings back from the results object.
- **I would not trust its account of an agent-mode run without the log.** Disclosure was good but incomplete.
- **`AGENTS.md` changes behaviour; `mistakes.md` does not.** The lag rule worked in Run 2. The three newer rules are untested.
- **A critic gives hypotheses, not verification.** Its "no code errors" verdict is weak evidence: it read the corrected code without running it.
- **The agent reproduced the result but did not make it more credible.** It holds with Newey-West errors (p ≈ 0.037), not with plain OLS (p = 0.105), and it is not causal.
