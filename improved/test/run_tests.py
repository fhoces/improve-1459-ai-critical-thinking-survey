"""All tests, on made-up files kept in a temporary folder. Writes test/RESULT.txt: names and passed or failed, no number of a made-up file.
Usage: python3 test/run_tests.py (from the folder that holds code/, inputs/ and test/)"""
import csv, json, os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
T = tempfile.mkdtemp(); res = []
def ok(name, cond): res.append((name, bool(cond))); print("passed" if cond else "FAILED", name)
def R(script, *a): return subprocess.run(["Rscript", f"code/{script}", *a], capture_output=True, text=True)
def py(script, *a): subprocess.run([sys.executable, "-I", f"test/{script}", *map(str, a)], check=True)
def cells(d): return pd.read_csv(f"{d}/table4_cells.csv").set_index(["term", "model"]).sort_index()
def counts(d): return pd.read_csv(f"{d}/counts.csv").set_index("what").value
# 1. large file: end to end, planted effects, second calculation
b = f"{T}/big"; os.mkdir(b); py("make_files.py", b, 1200, 1); f = (f"{b}/participants.csv", f"{b}/examples.csv")
r = R("run.R", *f, f"{b}/o", "nagq=25"); ok("the chain runs from the two files to Table 4", r.returncode == 0)
c = cells(f"{b}/o"); pl = json.load(open(f"{b}/plant.json"))
ok("planted effects of the logistic model come back (within 3 standard errors)", all(abs(c.loc[(k, "enaction"), "estimate"] - v) < 3 * c.loc[(k, "enaction"), "se"] for k, v in pl.items()))
py("second_calculation.py", *f, f"{b}/second.csv"); s = pd.read_csv(f"{b}/second.csv").set_index(["term", "model"]).sort_index()
ok("second calculation in Python: 98 coefficients equal to 0.002", np.abs(c.estimate - s.estimate).max() < .002)
ok("second calculation: 98 standard errors equal to 1 percent", np.abs(c.se / s.se - 1).max() < .01)
ok("second calculation: 98 corrected p-values equal to 0.01", np.abs(c.p_corrected - s.p_corrected).max() < .01)
hd = pd.read_csv(f"{b}/o/table4_header.csv").set_index("model"); ok("second calculation: same number of examples in the 7 models", all(hd.n[m] == g.iloc[0] for m, g in s.groupby("model").n))
# 2. every switch changes the output, each against the default
R("run.R", *f, f"{b}/d"); d0 = cells(f"{b}/d")
for w in ("trust_d=as_is", "z_over=examples", "nagq=9", "linear=ml", "p=lrt"):
    r = R("run.R", *f, f"{b}/s", w); ok(f"switch {w} runs and changes the output", r.returncode == 0 and np.abs(cells(f"{b}/s")[["estimate", "se", "p_raw"]] - d0[["estimate", "se", "p_raw"]]).to_numpy().max() > 1e-9)
# 3. file built so that every rule can be counted by hand, on top of a small random file
h = f"{T}/hand"; os.mkdir(h); py("make_files.py", h, 150, 2)
def load(p): L = list(csv.reader(open(p))); return L[1], L[2:]
def save(p, H, B): f = open(p, "w", newline=""); f.write("MADE UP, FOR EXECUTION ONLY\n"); csv.writer(f).writerows([H] + B); f.close()
Hp, P = load(f"{h}/participants.csv"); He, E = load(f"{h}/examples.csv"); ip = {k: i for i, k in enumerate(Hp)}; ie = {k: i for i, k in enumerate(He)}
for p in P: p[ip["low_quality"]] = "0"; p[ip["gender"]] = {"d": "a"}.get(p[ip["gender"]], p[ip["gender"]]); p[ip["age"]] = {"f": "b"}.get(p[ip["age"]], p[ip["age"]])
for e in E: e[ie["insufficient_detail"]] = e[ie["duplicate_or_not_genai"]] = "0"
P[0][ip["low_quality"]] = P[1][ip["low_quality"]] = "1"                      # 2 respondents out: 148 left, 444 examples
E[6][ie["insufficient_detail"]] = "1"; E[9][ie["duplicate_or_not_genai"]] = "1"; E[10][ie["duplicate_or_not_genai"]] = "1"   # 3 out: 441
P[5][ip["gender"]] = "d"; P[6][ip["age"]] = "f"                             # 6 examples out of the models: 435
P[7][ip["occupation"]] = "x"; P[7][ip["occupation_hand"]] = "high"; P[8][ip["occupation"]] = "x"
for n, e in enumerate(E): e[ie["task_option"]] = "abcdefghijk"[n % 11]; e[ie["task_type_hand"]] = "information" if n % 11 == 10 else ""
save(f"{h}/participants.csv", Hp, P); save(f"{h}/examples.csv", He, E); g = (f"{h}/participants.csv", f"{h}/examples.csv")
r = R("run.R", *g, f"{h}/o"); k = counts(f"{h}/o") if r.returncode == 0 else None
want = {"responses received": 150, "respondents kept": 148, "examples shared": 444, "removed: insufficient detail": 1, "removed: duplicated or not generative AI": 2,
        "examples kept": 441, "examples dropped: gender or age 'prefer not to say'": 6, "examples in the main model": 435}
kept = [n for n in range(450) if n >= 6 and n not in (6, 9, 10)]
want["examples: creation"] = sum(n % 11 < 3 for n in kept); want["examples: information"] = sum(n % 11 in (3, 4, 5, 6, 10) for n in kept); want["examples: advice"] = sum(n % 11 in (7, 8, 9) for n in kept)
ok("exclusions, task types and dropped examples counted by hand", k is not None and all(k[a] == v for a, v in want.items()))
probe = subprocess.run(["Rscript", "-e", f'source("code/prepare.R"); D <- prepare("{g[0]}","{g[1]}",list(trust_d="reversed",z_over="respondents"))$data; write.csv(D,"{h}/D.csv",row.names=FALSE)'], capture_output=True, text=True)
D = pd.read_csv(f"{h}/D.csv", keep_default_na=False); first = D.drop_duplicates("participant_id").set_index("participant_id")
occ = {p[0]: p[ip["occupation"]] for p in P}; ok("high-risk occupations: the five groups, plus 'Other' only when coded by hand", all((first.risk_high[i] == 1) == (occ[i] in "ghouv" or i == "R0007") for i in first.index))
raw = {(e[0], e[1]): e for e in E}; ok("effort answers 1 to 5 become -2 to 2, empty stays empty", all((str(x.knowledge) in ("", "NA")) if raw[(x.participant_id, str(x.example))][ie["effort_a"]] == "" else float(x.knowledge) == int(raw[(x.participant_id, str(x.example))][ie["effort_a"]]) - 3 for x in D.itertuples()))
pt = {p[0]: (sum(int(p[ip["trust_" + q]]) for q in "abcef") + 6 - int(p[ip["trust_d"]])) / 6 for p in P}; ok("trust score by hand, item d reversed", all(abs(first.trust[i] - pt[i]) < 1e-9 for i in first.index))
# 4. wrong input stops the run
def broken(name, which, row, col, val):
    q = f"{T}/x"; shutil.rmtree(q, ignore_errors=True); os.mkdir(q); PP = [x[:] for x in P]; EE = [x[:] for x in E]
    if which == "p": PP[row][ip[col]] = val
    else: EE[row][ie[col]] = val
    save(f"{q}/participants.csv", Hp, PP); save(f"{q}/examples.csv", He, EE); r = R("run.R", f"{q}/participants.csv", f"{q}/examples.csv", f"{q}/o")
    ok(f"stops on: {name}", r.returncode != 0 and not os.path.exists(f"{q}/o/table4.csv"))
broken("a confidence of 6", "e", 30, "conf_ai", "6"); broken("a missing confidence", "e", 30, "conf_ai", ""); broken("option k with no hand code", "e", 10 + 11 * 3, "task_type_hand", "")
broken("a respondent twice", "p", 30, "participant_id", P[31][0]); broken("an example of an unknown respondent", "e", 30, "participant_id", "nobody"); broken("an occupation outside the list", "p", 30, "occupation", "z")
broken("a hand code for an occupation other than 'Other'", "p", next(i for i in range(20, 150) if P[i][ip["occupation"]] != "x"), "occupation_hand", "high")
ok("stops on: an unknown switch", R("run.R", *g, f"{h}/o2", "trust_d=no").returncode != 0)
EE = [x[:] for x in E]; EE[33][ie["task_type_hand"]] = "advice"; q = f"{T}/type"; os.mkdir(q); save(f"{q}/examples.csv", He, EE)     # row 33: option a, creation
r = R("run.R", g[0], f"{q}/examples.csv", f"{q}/o"); k2 = counts(f"{q}/o") if r.returncode == 0 else None; dk = "examples whose hand-coded type differs from the option picked"
ok("a hand-coded task type replaces the option picked, and is counted", k2 is not None and k2.get(dk) == 1 and k.get(dk) == 0 and k2["examples: creation"] == k["examples: creation"] - 1 and k2["examples: advice"] == k["examples: advice"] + 1)
# 5. comparison script: the printed table against itself, then five moved values
q = f"{T}/cmp"; os.mkdir(q); p = pd.read_csv("inputs/printed_table4.csv"); hh = pd.read_csv("inputs/printed_table4_header.csv")
o = p[["term", "model", "estimate"]].copy(); o["p_corrected"] = np.where(p.p_sign == "<", .0005, p.p_printed); o.to_csv(f"{q}/table4_cells.csv", index=False)
hh.rename(columns={"r2": "r2_conditional"}).to_csv(f"{q}/table4_header.csv", index=False); t = R("compare.R", q, "inputs").stdout
ok("comparison: the printed table agrees with itself", all(x in t for x in ("value: yes", "agree: 7 of 7", "digits: 7 of 7")) and t.count("98 of 98") == 2)
o.loc[[1, 20, 40, 60, 80], "estimate"] += .02; m = (o.term == "conf_ai") & (o.model == "enaction"); o.loc[m, "estimate"] = -.65; o.to_csv(f"{q}/table4_cells.csv", index=False); t = R("compare.R", q, "inputs").stdout
ok("comparison: five moved values and a moved main output are found", "value: NO" in t and "92 of 98" in t)
shutil.rmtree(T)
open("test/RESULT.txt", "w").write("Tests on made-up files. They show that the code runs and does what it says, and nothing about the paper.\n" + "".join(f"{'passed' if c else 'FAILED'}\t{n}\n" for n, c in res))
sys.exit(not all(c for _, c in res))
