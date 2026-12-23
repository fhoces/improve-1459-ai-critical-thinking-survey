"""The seven models again, from the two input files, in Python and sharing no code with the R scripts.
Logistic: own likelihood, 25-point Gauss-Hermite quadrature. Linear: statsmodels MixedLM, REML. Correction: written out.
Usage: python3 -I second_calculation.py <participants> <examples> <output csv>"""
import sys, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.optimize import minimize
from scipy.stats import norm
warnings.filterwarnings("ignore")
P = pd.read_csv(sys.argv[1], skiprows=1, keep_default_na=False); X = pd.read_csv(sys.argv[2], skiprows=1, keep_default_na=False)
P = P[P.low_quality == 0].copy()
P["rf"] = P.filter(like="reflect_").mean(axis=1); T = P.filter(like="trust_").copy(); T["trust_d"] = 6 - T["trust_d"]; P["tr"] = T.mean(axis=1)
P["reflect_z"] = (P.rf - P.rf.mean()) / P.rf.std(); P["trust_z"] = (P.tr - P.tr.mean()) / P.tr.std()
P["risk_high"] = P.occupation.isin(list("ghouv")) * 1.0
X = X[(X.insufficient_detail == 0) & (X.duplicate_or_not_genai == 0)].merge(P, on="participant_id")
X = X[(X.gender != "d") & (X.age != "f")].copy()
tt = np.where(X.task_option.isin(list("abc")), "creation", np.where(X.task_option.isin(list("defg")), "information", np.where(X.task_option.isin(list("hij")), "advice", X.task_type_hand)))
X["task_advice"] = (tt == "advice") * 1.0; X["task_information"] = (tt == "information") * 1.0
X["gender_woman"] = (X.gender == "b") * 1.0; X["gender_nonbinary"] = (X.gender == "c") * 1.0
for a, l in (("18_24", "a"), ("35_44", "c"), ("45_54", "d"), ("55", "e")): X["age_" + a] = (X.age == l) * 1.0
T14 = "task_advice task_information conf_self conf_ai conf_eval gender_woman gender_nonbinary age_18_24 age_35_44 age_45_54 age_55 risk_high reflect_z trust_z".split()
rows = []
def keep(model, b, se, n):
    for t, bb, s in zip(T14, b, se): rows.append([t, model, bb, s, 2 * norm.sf(abs(bb / s)), n])
A = np.column_stack([np.ones(len(X)), X[T14].astype(float)]); y = (X.critical_thinking == "yes").to_numpy() * 1.0
gid = X.participant_id.factorize()[0]; G = gid.max() + 1
gx, gw = np.polynomial.hermite.hermgauss(25); node = np.sqrt(2) * gx; lw = np.log(gw / np.sqrt(np.pi))
def nll(th):
    e = (A @ th[:-1])[:, None] + np.exp(th[-1]) * node[None, :]
    l = y[:, None] * e - np.logaddexp(0, e); s = np.zeros((G, 25)); np.add.at(s, gid, l); s += lw
    m = s.max(1, keepdims=True); w = np.exp(s - m); tot = w.sum(1, keepdims=True); post = (w / tot)[gid]
    r = (y[:, None] - 1 / (1 + np.exp(-e))) * post
    return -(m[:, 0] + np.log(tot[:, 0])).sum(), -np.append(A.T @ r.sum(1), np.exp(th[-1]) * (r * node).sum())
f = minimize(nll, np.zeros(16), jac=True, method="BFGS", options={"gtol": 1e-6, "maxiter": 2000})
H = np.zeros((16, 16))
for k in range(16):
    d = np.zeros(16); d[k] = 1e-4; H[k] = (nll(f.x + d)[1] - nll(f.x - d)[1]) / 2e-4
se = np.sqrt(np.diag(np.linalg.inv((H + H.T) / 2))); keep("enaction", f.x[1:15], se[1:15], len(y))
for l, m in zip("abcdef", "knowledge comprehension application analysis synthesis evaluation".split()):
    d = X[X["effort_" + l] != ""]; r = sm.MixedLM(d["effort_" + l].astype(float) - 3, sm.add_constant(d[T14].astype(float)), groups=d.participant_id).fit(reml=True, method=["lbfgs", "powell"])
    keep(m, r.fe_params.iloc[1:15], r.bse_fe.iloc[1:15], len(d))
D = pd.DataFrame(rows, columns=["term", "model", "estimate", "se", "p_raw", "n"])
o = np.argsort(-D.p_raw.to_numpy()); q = np.empty(98); run = 1.0
for place, i in enumerate(o): run = min(run, D.p_raw[i] * 98 / (98 - place)); q[i] = run
D["p_corrected"] = q; D.to_csv(sys.argv[3], index=False)
