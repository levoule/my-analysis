# AGENTS.md

## Project
Research question, theory and decision rule are in plan.md. Data description (columns, units, rules) is in data/README.md. Read data/README.md before reading any data.

## Data
- Never modify anything in data/raw/. The only dataset is data/raw/sentiment_monthly.csv.
- Do not read or write files outside this project folder (no temp folders, including for logs).
- Do not re-run steps that are already done unless asked.
- After every filter, merge, lag or drop, print the number of rows and the reason.
- Every lag is checked against the data, not against its own construction: print, for some rows, the lagged value next to the source value at t-k, and the months that drop out (for a lag they must be the first k months).

## Code
- Scripts go directly in src/, numbered in run order: src/01_name.py, src/02_name.py, ... Do not use src/my_analysis/.
- Run scripts with: uv run python src/NN_name.py
- Each script writes its outputs only to data/derived/ or results/. Every file in results/ is made by exactly one script.
- Use only pandas, statsmodels, matplotlib and the standard library. Ask before installing anything.
- The shell is Windows PowerShell 5.1. If an approved command fails, stop and ask before trying a different method.
- A command has failed if it exits non-zero or prints a traceback, whatever the cause, including a bug in a script you wrote. Then stop, show the error and ask before fixing.
- Before unpacking a library function's return value into several variables, check its length and type once (print len()/type()) or use a named result object. Example: statsmodels adfuller returns 5 values when autolag=None.

## Reporting
- Every number in a write-up comes from a file in results/; name the script that made it.
- Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
- Fix random seeds, and log the prompt, output and model name of every model call.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.
- "Done" means printed evidence (command + output), not a statement.
