"""Independent headline check: numpy/scipy only, no statsmodels, no agent code.
Rebuilds gap and the 12-month lag from data/raw, fits Model 1 and Model 2 with
Newey-West (Bartlett, 12 lags, small-sample factor n/(n-k), t with n-k df), and
compares the lag columns in data/derived_run2/model_panel.csv with the rebuild."""
import csv, sys
import numpy as np
from scipy import stats

root = sys.argv[1]
rows = list(csv.DictReader(open(f"{root}/data/raw/sentiment_monthly.csv")))
f = lambda k: np.array([float(r[k]) for r in rows])
dates = [r["dateofsurvey"] for r in rows]
topno = f("sentiment_topthird") - f("sentiment_nostock")
X1 = np.column_stack([np.ones(len(rows))] + [f(k) for k in ["indprod","consdur","consnon","consserv","recession"]])
b1, *_ = np.linalg.lstsq(X1, topno, rcond=None)
gap = topno - X1 @ b1
r2 = 1 - gap.var() / topno.var()
print("first stage N", len(rows), "R2 %.4f" % r2, "coefs", np.round(b1, 7))

L = 12
rmrf, sent_o = f("rmrf"), f("sent_o")
y, gL, sL = rmrf[L:], gap[:-L], sent_o[:-L]
print("estimation sample", dates[L], "to", dates[-1], "N", len(y))

def nw(X, y, lags=12):
    n, k = X.shape
    b = np.linalg.solve(X.T @ X, X.T @ y); e = y - X @ b
    u = X * e[:, None]; S = u.T @ u
    for j in range(1, lags + 1):
        w = 1 - j / (lags + 1); G = u[j:].T @ u[:-j]; S += w * (G + G.T)
    XXi = np.linalg.inv(X.T @ X)
    V = XXi @ S @ XXi * n / (n - k)
    se = np.sqrt(np.diag(V)); t = b / se
    p = 2 * stats.t.sf(np.abs(t), n - k)
    ols_se = np.sqrt(np.diag(XXi) * (e @ e) / (n - k))
    return b, se, t, p, ols_se, 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))

for name, X in [("Model 1", np.column_stack([np.ones(len(y)), gL])),
                ("Model 2", np.column_stack([np.ones(len(y)), gL, sL]))]:
    b, se, t, p, ose, R2 = nw(X, y)
    print(name, "b", np.round(b, 7), "NW SE", np.round(se, 7), "p", np.round(p, 6), "R2 %.4f" % R2)
    if name == "Model 1":
        print("  plain OLS SE gap %.7f p %.4f" % (ose[1], 2 * stats.t.sf(abs(b[1] / ose[1]), len(y) - 2)))

# compare with agent's run-2 panel
mp = list(csv.DictReader(open(f"{root}/data/derived_run2/model_panel.csv")))
assert [r["date"] for r in mp] == dates
nan_months = [r["date"] for r in mp if r["gap_L12"] == ""]
dg = max(abs(float(r["gap_L12"]) - gap[i - L]) for i, r in enumerate(mp) if r["gap_L12"] != "")
ds = max(abs(float(r["sent_o_L12"]) - sent_o[i - L]) for i, r in enumerate(mp) if r["sent_o_L12"] != "")
print("run2 panel: NaN lag months", nan_months[0], "..", nan_months[-1], "count", len(nan_months))
print("run2 panel: max|gap_L12 - my gap(t-12)| %.2e ; max|sent_o_L12 - raw sent_o(t-12)| %.2e" % (dg, ds))
