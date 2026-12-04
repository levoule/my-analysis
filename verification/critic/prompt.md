# Critic pair: prompt (Google AI Studio)

Model: Gemini 3.8 Flash (gemini-3.8-flash), release date Sep 2, 2026, Google AI Studio free tier (no "Paid" tag); chosen over the alias "Gemini Flash Latest" because aliases are re-routed
Settings: Thinking level High (default was Medium; raised for a line-by-line audit); no temperature control shown in Run settings for this model; System instructions empty; all Tools OFF (Structured outputs, Code execution, Function calling, Grounding with Google Search, Grounding with Google Maps, URL context). Screenshots: settings_model.png, settings_tools.png (taken before the change to High)
Date/time: 4 Dec 2026, ~20:56 CET (approximate, filled in afterwards from critic_assessment.md)
Files uploaded (only these): plan.md, data/README.md, src/01_build_panel.py ... src/08_decision_rule.py, results/first_stage.csv, results/model1.csv, results/model2.csv, results/model1_ols.csv, results/adf.csv, results/decision.csv

---

You are a critical reviewer of a small empirical finance analysis written by a coding agent. You did not write this code and have no reason to defend it.

Current state: the attached plan.md fixes the question, the variables, the tests, the implementation choices (C1-C23) and the decision rule before any result was seen. data/README.md describes every column of the only dataset. src/01-08 are the scripts the agent wrote, run in order. results/ holds every output file. You do not have the raw data and cannot run code.

Target state: an audit of src/ and results/ against plan.md and data/README.md.

Task:
1. Read plan.md and data/README.md first, then every script in src/ in run order, then every file in results/.
2. For each step in plan.md (variables 1-4, Model 1, Model 2, robustness, ADF diagnostic, decision rule), check that the code does exactly what plan.md says. Pay most attention to: which columns are used and how they are combined, sample and row counts, the direction and size of every lag and which months drop out, the standard-error settings and the options actually passed to the library, whether each number in results/ is the one the code computes, and whether the decision in results/decision.csv follows the rule in plan.md from the numbers in results/.
3. Report only problems that could change a number or a conclusion, or a place where the code deviates from plan.md. Do not report style.

Constraints:
- Base every finding on a quoted line of code or a quoted value from a file. Do not guess what the raw data contains.
- If you cannot check something without the data or without running code, say "cannot verify" and say what would be needed to check it.
- Do not state library defaults from memory as facts; if a finding depends on a library default or behaviour, mark it "depends on library version, please check".
- Do not judge whether the economic result is plausible; judge only whether the code and outputs match the plan.

Output, in this order:
A. A table with one row per plan.md step: step | file | verdict (matches plan / deviates / cannot verify) | evidence (quoted line or value).
B. A numbered list of findings. For each: file and line, what is wrong, why it matters (which number or conclusion it could change), how to check it, and your confidence (high / medium / low).
C. A short list of anything in plan.md itself that is ambiguous and could lead two analysts to different numbers.

Done when: every script in src/ and every file in results/ appears at least once in table A, and every finding in B has a quoted line or value as evidence. Then stop.
