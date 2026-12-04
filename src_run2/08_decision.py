"""08: apply the fixed decision rule and write results_run2/decision.csv (C18).

Reads results_run2/model1.csv and results_run2/model2.csv.
Model 1 is the headline decision, Model 2 the second question.
"""

import sys
from pathlib import Path

import pandas as pd
import statsmodels

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS = PROJECT_ROOT / "results_run2"
MODEL1 = RESULTS / "model1.csv"
MODEL2 = RESULTS / "model2.csv"
OUT = RESULTS / "decision.csv"

TERM = "gap_L12"


def judge(coef: float, p: float) -> tuple[bool, bool, str, str]:
    sign_ok = bool(coef < 0)
    p_ok = bool(p < 0.05)
    if sign_ok and p_ok:
        decision = "support"
        conclusion = (
            f"SUPPORT: b = {coef:.6f} < 0 and p = {p:.6f} < 0.05. "
            "The sentiment gap predicts lower market excess returns 12 months ahead "
            "in this sample (in-sample prediction, not a causal effect)."
        )
    else:
        decision = "not_supported"
        reasons = []
        if not sign_ok:
            reasons.append(f"b = {coef:.6f} >= 0")
        if not p_ok:
            reasons.append(f"p = {p:.6f} >= 0.05")
        conclusion = (
            "NOT SUPPORTED - this is the result that proves the claim wrong: "
            + " and ".join(reasons)
            + ". The gap does not predict the market excess return in this sample, "
            "and that is the conclusion."
        )
    return sign_ok, p_ok, decision, conclusion


def main() -> int:
    print("=== 08_decision.py ===")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"pandas: {pd.__version__}")
    print(f"statsmodels: {statsmodels.__version__}")
    print("randomness: none - arithmetic on saved estimates, no seed needed")
    print(f"inputs: {MODEL1}")
    print(f"        {MODEL2}")
    print(f"output: {OUT}")

    for p in (MODEL1, MODEL2):
        if not p.exists():
            print(f"STOP: missing input file {p}")
            return 1

    m1 = pd.read_csv(MODEL1)
    m2 = pd.read_csv(MODEL2)
    print("")
    print("--- rows used (term == gap_L12) ---")
    print(f"model1.csv rows: {len(m1)}, model2.csv rows: {len(m2)}")
    r1 = m1.loc[m1["term"] == TERM].iloc[0]
    r2 = m2.loc[m2["term"] == TERM].iloc[0]
    print(f"Model 1: coef = {r1['coef']:.6f}, Newey-West std_err = {r1['std_err']:.6f}, "
          f"p = {r1['p_value']:.6f}, N = {int(r1['nobs'])}")
    print(f"Model 2: coef = {r2['coef']:.6f}, Newey-West std_err = {r2['std_err']:.6f}, "
          f"p = {r2['p_value']:.6f}, N = {int(r2['nobs'])}")

    print("")
    print("--- decision rule (plan.md, fixed before the run) ---")
    print("support if b < 0 and the two-sided Newey-West p-value < 0.05;")
    print("otherwise b >= 0 or p >= 0.05 and the gap does not predict the return in this sample.")

    rows = []
    for label, model_name, r in (
        ("headline", "Model 1: rmrf ~ const + gap_L12", r1),
        ("second question", "Model 2: rmrf ~ const + gap_L12 + sent_o_L12", r2),
    ):
        coef = float(r["coef"])
        p = float(r["p_value"])
        sign_ok, p_ok, decision, conclusion = judge(coef, p)
        print("")
        print(f"{label.upper()} - {model_name}")
        print(f"  b < 0: {sign_ok}   (b = {coef:.6f})")
        print(f"  p < 0.05: {p_ok}   (p = {p:.6f})")
        print(f"  decision: {decision}")
        print(f"  {conclusion}")
        rows.append(
            {
                "model": model_name,
                "label": label,
                "term": TERM,
                "coef": coef,
                "std_err": float(r["std_err"]),
                "p_value": p,
                "sign_ok": sign_ok,
                "p_ok": p_ok,
                "decision": decision,
                "conclusion": conclusion,
                "nobs": int(r["nobs"]),
                "r2": float(r["r2"]),
                "adj_r2": float(r["adj_r2"]),
                "sample_first_month": r["sample_first_month"],
                "sample_last_month": r["sample_last_month"],
                "cov_type": r["cov_type"],
                "maxlags": r["maxlags"],
            }
        )

    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print("")
    print("--- output ---")
    print(f"rows written: {len(table)} -> {OUT.name}")
    print(table[["label", "term", "coef", "std_err", "p_value", "sign_ok", "p_ok", "decision"]]
          .round({"coef": 4, "std_err": 4, "p_value": 6}).to_string(index=False))
    print("")
    print("--- limits to state in any write-up (plan.md) ---")
    print("  in-sample prediction (the first stage uses the full sample); not an out-of-sample")
    print("  forecast and not a causal effect. Monthly returns are noisy; a low R2 is expected.")
    print("  b = change in the monthly excess return 12 months later, in percentage points, per")
    print("  one index point of gap. The first stage for the gap excludes employment, while sent_o")
    print("  was orthogonalised with employment included. Known data issues: interpolated May 2003")
    print("  sentiment; sent_o equal to sent in October 2017.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
