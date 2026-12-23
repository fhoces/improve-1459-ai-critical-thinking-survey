"""Read Table 4 of the paper from its text (PDF page 10) into inputs/printed_table4.csv and printed_table4_header.csv.
Usage: python3 -I code/parse_table4.py <text of the paper> <output folder>"""
import csv, re, sys
raw = open(sys.argv[1], encoding="utf-8").read()
t = raw[raw.index("Table 4: Non-standardised"):]
t = t[:t.index("Significance: *p<.05")]
t = t.replace("\u2212", "-").replace("\U0001d45d", "p")
MODELS = ["enaction", "knowledge", "comprehension", "application", "analysis", "synthesis", "evaluation"]
ROWS = [("task_advice", r"Task type:\s+Advice"), ("task_information", r"Task type:\s+Information"),
        ("conf_self", r"Confidence\s+in self"), ("conf_ai", r"Confidence\s+in AI"),
        ("conf_eval", r"Confidence\s+in evaluation"), ("gender_woman", r"Gender: Woman"),
        ("gender_nonbinary", r"Gender: Non-binary"), ("age_18_24", r"Age group: 18-24"),
        ("age_35_44", r"Age group: 35-44"), ("age_45_54", r"Age group: 45-54"), ("age_55", r"Age group: 55\+"),
        ("risk_high", r"of automation: High"), ("reflect_z", r"Tendency to reflect"), ("trust_z", r"Trust in GenAI")]
CELL = re.compile(r"\s*(-?\d+\.\d+)(\*{0,3})\s*\(p\s*([=<])\s*(\d\.\d+)\)")
out = []
for name, pat in ROWS:
    m = re.search(pat, t); pos = m.end()
    for mod in MODELS:
        c = CELL.match(t, pos)
        if not c: sys.exit(f"cell not read: {name} {mod}: {t[pos:pos+60]!r}")
        out.append([name, mod, c[1], c[2], c[3], c[4]]); pos = c.end()
with open(sys.argv[2] + "/printed_table4.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["term", "model", "estimate", "stars", "p_sign", "p_printed"]); w.writerows(out)
ns = re.findall(r"\(N=(\d+)\)", t)
d = t[t.index("5-Likert"):]; d = d[d.index("\n"):d.index("(Pseudo)")]
nums = [int(x) for x in re.findall(r"\d+", d)]
r2 = re.findall(r"0\.\d\d", t[t.index("conditional r square"):t.index("Task Factors")])
rows = [["enaction", ns[0], "/".join(map(str, nums[:2])), r2[0]]]
for k, mod in enumerate(MODELS[1:]):
    rows.append([mod, ns[k + 1], "/".join(map(str, nums[2 + 5 * k: 7 + 5 * k])), r2[k + 1]])
assert len(nums) == 32 and len(ns) == 7 and len(r2) == 7
with open(sys.argv[2] + "/printed_table4_header.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["model", "n", "distribution", "r2"]); w.writerows(rows)
print(len(out), "cells")
