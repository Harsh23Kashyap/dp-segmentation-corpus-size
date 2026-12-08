"""Computes the PROTOCOL.md primary endpoint from results/main/*.json. Writes results/main-summary.json once."""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

MAIN = os.path.join(PKG, "results", "main")
SEEDS = (11, 12, 13, 14, 15)
T4 = 2.776
TARGET = 8.0
MARGIN = 3.0
FIDELITY = 10.0


def load(cond, seed):
    with open(os.path.join(MAIN, f"{cond}-seed{seed}.json")) as f:
        return json.load(f)


def main():
    rows = []
    for seed in SEEDS:
        s, l = load("S", seed), load("L", seed)
        rows.append({"seed": seed, "S_gap": s["BP_minus_BR"], "L_gap": l["BP_minus_BR"],
                     "D": l["BP_minus_BR"] - s["BP_minus_BR"],
                     "S_multiword": s["multiword_token_rate"], "L_multiword": l["multiword_token_rate"],
                     "S": {k: s[k] for k in ("F", "BF", "LF", "BP", "BR")},
                     "L": {k: l[k] for k in ("F", "BF", "LF", "BP", "BR")}})
    d = [r["D"] for r in rows]
    n = len(d)
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
    half = T4 * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    positive = sum(1 for x in d if x > 0)
    l_gap = sum(r["L_gap"] for r in rows) / n
    mech = sum(1 for r in rows if r["L_multiword"] > r["S_multiword"])
    if l_gap < FIDELITY:
        verdict = "inconclusive: fidelity failure"
    elif mean >= TARGET and lo > 0 and positive >= 4:
        verdict = "supported"
    elif lo > -MARGIN and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    out = {"seeds": n, "per_seed": rows,
           "primary": {"mean_D": mean, "sd_D": sd, "ci95": [lo, hi], "seeds_D_positive": positive,
                       "target": TARGET, "target_met": mean >= TARGET and lo > 0},
           "fidelity": {"mean_L_gap": l_gap, "threshold": FIDELITY, "met": l_gap >= FIDELITY},
           "mechanism": {"seeds_L_multiword_higher": mech, "needed": 4},
           "verdict": verdict}
    with integrity.open_new(os.path.join(PKG, "results", "main-summary.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["primary"]), out["fidelity"], out["mechanism"], verdict)


if __name__ == "__main__":
    main()
