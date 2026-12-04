"""08_decision_rule.py -- apply the fixed decision rule to Model 1 and Model 2.

Implements plan.md §Decision rule. The rule text below is copied verbatim from
plan.md (the script reads no file other than the two model result files, so the
text cannot be loaded from plan.md at run time; if plan.md changes, this copy
must change with it).
Approved choices: C18 (this script applies the rule and writes
results/decision.csv; Model 1 is the headline decision, Model 2 the second
question), C12 (long-format results file), C20, C21.

Inputs (read only):  results/model1.csv, results/model2.csv
Output:              results/decision.csv
"""

from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL1 = PROJECT_ROOT / "results" / "model1.csv"
MODEL2 = PROJECT_ROOT / "results" / "model2.csv"
OUT = PROJECT_ROOT / "results" / "decision.csv"

TERM = "gap_L12"

# plan.md §Decision rule, verbatim.
RULE_TEXT = [
    "Support: in Model 1, b < 0 and the two-sided Newey-West p-value < 0.05.",
    "The result that proves me wrong: b >= 0, or p >= 0.05. Then the gap does "
    "not predict the market excess return in this sample, and that is the "
    "conclusion.",
    "Model 2 answers a second question: does the gap add information beyond "
    "the Baker-Wurgler index? Same rule applied to b in Model 2.",
]


def stop(msg: str) -> None:
    raise SystemExit(f"STOP: {msg}")


def read_model(path: Path) -> pd.Series:
    if not path.exists():
        stop(f"input not found: {path}")
    df = pd.read_csv(path)
    row = df.loc[df["term"] == TERM]
    if len(row) != 1:
        stop(f"{path.name}: expected exactly one row for term {TERM!r}, "
             f"found {len(row)}")
    r = row.iloc[0]
    if r["cov_type"] != "HAC":
        stop(f"{path.name}: cov_type is {r['cov_type']!r}, but the rule is "
             f"defined on the Newey-West p-value")
    return r


def apply_rule(r: pd.Series) -> tuple[bool, bool, bool]:
    b = float(r["coef"])
    p = float(r["p_value"])
    cond_b = bool(b < 0)
    cond_p = bool(p < 0.05)
    return b, p, (cond_b and cond_p)


def main() -> None:
    print(f"pandas {pd.__version__}, statsmodels {statsmodels.__version__}")
    print("no randomness in this script, no seed needed")

    print("\nplan.md §Decision rule (quoted):")
    for line in RULE_TEXT:
        print(f"  {line}")

    results = []
    for label, path in [
        ("headline decision", MODEL1),
        ("second question", MODEL2),
    ]:
        r = read_model(path)
        b, p, support = apply_rule(r)
        cond_b = bool(b < 0)
        cond_p = bool(p < 0.05)
        print(f"\n{path.name} -> Model {path.stem[-1]} ({label})")
        print(f"  source: {path.name}, term={TERM}, N={int(r['nobs'])}, "
              f"sample {r['sample_first_month']} .. {r['sample_last_month']}, "
              f"cov_type={r['cov_type']!r}, maxlags={int(r['maxlags'])}")
        print(f"  b = {b:.6f}")
        print(f"  p (two-sided Newey-West) = {p:.6f}")
        print(f"  condition b < 0: {cond_b}")
        print(f"  condition p < 0.05: {cond_p}")
        if support:
            outcome = "SUPPORT"
            print(f"  OUTCOME: {outcome} (b < 0 and p < 0.05)")
        else:
            outcome = "PROVE ME WRONG"
            print(f"  OUTCOME: {outcome} (b >= 0 or p >= 0.05); then the gap "
                  f"does not predict the market excess return in this sample, "
                  f"and that is the conclusion")
        results.append({
            "question": label,
            "model": path.stem,
            "term": TERM,
            "b": b,
            "p_value": p,
            "condition_b_lt_0": cond_b,
            "condition_p_lt_0.05": cond_p,
            "outcome": outcome,
            "source_file": path.name,
            "nobs": int(r["nobs"]),
            "r2": float(r["r2"]),
            "adj_r2": float(r["adj_r2"]),
            "sample_first_month": r["sample_first_month"],
            "sample_last_month": r["sample_last_month"],
            "cov_type": r["cov_type"],
            "maxlags": int(r["maxlags"]),
        })

    out = pd.DataFrame(results)
    out.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"\nrows written: {len(out)} -> {OUT.relative_to(PROJECT_ROOT)}")
    print(f"columns written: {list(out.columns)}")


if __name__ == "__main__":
    main()
