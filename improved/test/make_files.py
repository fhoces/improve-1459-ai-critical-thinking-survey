"""Made-up answers for the tests. Usage: python3 -I make_files.py <folder> <respondents> <seed>. The effects planted are in PLANT."""
import csv, json, sys
import numpy as np
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
g = np.random.default_rng(seed); L = "abcdefghijklmnopqrstuvwxyz"; tag = "MADE UP, FOR EXECUTION ONLY\n"
PLANT = {"conf_self": .4, "conf_ai": -.8, "conf_eval": .3, "reflect_z": .5, "trust_z": -.4}
P, E = [], []
for i in range(n):
    r, t = g.normal(size=2)
    five = lambda x, k: np.clip(np.round(3 + x + g.normal(size=k) * .7), 1, 5).astype(int)
    R, T = five(r, 4), five(t, 6); T[3] = 6 - T[3]
    P.append([f"R{i:04d}", int(g.random() < .04), g.choice(list("abcdef"), p=[.25, .4, .2, .08, .06, .01]),
              g.choice(list("abcd"), p=[.48, .46, .05, .01]), L[g.integers(24)], "", *R, *T])
Rm = np.array([p[6:10] for p in P], float).mean(1); Tq = np.array([p[10:16] for p in P], float); Tq[:, 3] = 6 - Tq[:, 3]; Tm = Tq.mean(1)
keep = np.array([p[1] == 0 for p in P]); zs = lambda x: (x - x[keep].mean()) / x[keep].std(ddof=1)
rz, tz = zs(Rm), zs(Tm)
for i in range(n):
    u = g.normal() * .8; ue = g.normal(size=6) * .5
    for j in range(3):
        c = g.integers(1, 6, 3); o = L[g.integers(11)]
        eta = PLANT["conf_self"] * c[0] + PLANT["conf_ai"] * c[1] + PLANT["conf_eval"] * c[2] + PLANT["reflect_z"] * rz[i] + PLANT["trust_z"] * tz[i] + .6 + u
        ef = [("" if g.random() < .15 else int(np.clip(np.round(3.2 - .15 * c[1] + .1 * c[0] - .2 * tz[i] + ue[k] + g.normal() * .8), 1, 5))) for k in range(6)]
        E.append([P[i][0], j + 1, int(g.random() < .015), int(g.random() < .015), o, "advice" if o == "k" else "", *ef,
                  "yes" if g.random() < 1 / (1 + np.exp(-eta)) else "no", *c])
def save(name, head, rows):
    with open(f"{out}/{name}", "w", newline="") as f: f.write(tag); w = csv.writer(f); w.writerow(head); w.writerows(rows)
save("participants.csv", ["participant_id", "low_quality", "age", "gender", "occupation", "occupation_hand", *["reflect_" + x for x in "abcd"], *["trust_" + x for x in "abcdef"]], P)
save("examples.csv", ["participant_id", "example", "insufficient_detail", "duplicate_or_not_genai", "task_option", "task_type_hand", *["effort_" + x for x in "abcdef"], "critical_thinking", "conf_self", "conf_ai", "conf_eval"], E)
json.dump(PLANT, open(f"{out}/plant.json", "w"))
