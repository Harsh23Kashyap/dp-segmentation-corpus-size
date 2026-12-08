"""Independent validator for the sealed corpus-size experiment (PROTOCOL.md).

Reads only raw outputs (results/main/*.json and receipts), the corpus and PROTOCOL.md.
Does not import src/ or scripts/. Metric definitions follow the paper: token P, R, F; boundary
P, R, F on utterance-internal boundaries; lexicon P, R, F on types; F = 2PR/(P+R).
Writes results/main-validation.json. Run: python3 -B validate/validate_main.py
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys
import tarfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(PKG, "..", "..", "cache", "datasets", "goldwater-dpseg")
CORPUS = os.path.join(CACHE, "x", "br-phono.txt")
TAR = os.path.join(CACHE, "br_data.tar")
TAR_SHA = "096ddaea164df7155fb90a4f828ac262a6f115e6aee6935aae2ca2908115d3ba"
MAIN = os.path.join(PKG, "results", "main")
SUMMARY = os.path.join(PKG, "results", "main-summary.json")
OUT = os.path.join(PKG, "results", "main-validation.json")

# Fixed by PROTOCOL.md
SEEDS = (11, 12, 13, 14, 15)
TRAIN = {"S": (1000, 2000), "L": (1000, 9790)}
SCORED = (1000, 2000)
ITERATIONS = 2000
T_CRIT = 2.776
TARGET_MEAN, FLOOR_POS, FIDELITY, TIE = 8.0, 4, 10.0, 3.0
TOL = 1e-6


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def gold_counts(path):
    with open(path) as f:
        lines = [ln.split() for ln in f.read().splitlines()]
    scored = lines[SCORED[0]:SCORED[1]]
    tokens = sum(len(u) for u in scored)
    return {"n_lines": len(lines), "utts": len(scored), "empty": sum(1 for u in scored if not u),
            "tokens": tokens, "boundaries": tokens - len(scored),
            "types": len({w for u in scored for w in u})}


def is_int(x):
    return abs(x - round(x)) < 1e-6


def f1(p, r):
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def validate(recs, receipts, summary, gold, corpus_sha):
    checks = []

    def ok(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})

    want = {f"{c}-seed{s}.json" for c in TRAIN for s in SEEDS}
    ok("membership: exactly S and L for seeds 11 to 15", set(recs) == want,
       f"{len(set(recs) & want)} of {len(want)} expected, extra {sorted(set(recs) - want)}")
    ok("corpus has 9,790 utterances, scored slice 1,000 non-empty", gold["n_lines"] == 9790 and gold["utts"] == 1000
       and gold["empty"] == 0, json.dumps(gold))

    for name in sorted(want):
        r = recs.get(name)
        cond, seed = name.split("-seed")[0], int(name.split("-seed")[1][:-5])
        if r is None:
            ok(f"{name}: present", False)
            continue
        ok(f"{name}: labels match file name", r.get("condition") == cond and r.get("seed") == seed,
           f"condition {r.get('condition')}, seed {r.get('seed')}")
        ok(f"{name}: split", r.get("train_utterances") == TRAIN[cond][1] - TRAIN[cond][0]
           and r.get("scored_utterances") == SCORED[1] - SCORED[0] and r.get("iterations") == ITERATIONS,
           f"train {r.get('train_utterances')}, scored {r.get('scored_utterances')}, iterations {r.get('iterations')}")
        ok(f"{name}: gold token count", r.get("gold_tokens") == gold["tokens"], f"{r.get('gold_tokens')} vs {gold['tokens']}")
        h = r["hyp_tokens"]
        ct = r["R"] * gold["tokens"] / 100
        ok(f"{name}: token counts integral and consistent", is_int(ct) and is_int(r["P"] * h / 100)
           and round(ct) == round(r["P"] * h / 100), f"correct tokens {ct:.4f} from R, {r['P'] * h / 100:.4f} from P")
        cb = r["BR"] * gold["boundaries"] / 100
        hb = h - gold["utts"]
        ok(f"{name}: boundary counts integral and consistent", is_int(cb) and is_int(r["BP"] * hb / 100)
           and round(cb) == round(r["BP"] * hb / 100), f"correct boundaries {cb:.4f} of {gold['boundaries']} gold, {hb} hyp")
        cl = r["LR"] * gold["types"] / 100
        hl = cl * 100 / r["LP"] if r["LP"] else float("nan")
        ok(f"{name}: lexicon counts integral", is_int(cl) and is_int(hl), f"correct types {cl:.4f} of {gold['types']}, hyp types {hl:.4f}")
        ok(f"{name}: multiword count integral", is_int(r["multiword_token_rate"] * h / 100),
           f"{r['multiword_token_rate'] * h / 100:.4f} of {h}")
        ok(f"{name}: F identities", all(abs(r[k + "F"] - f1(r[k + "P"], r[k + "R"])) < TOL for k in ("", "B", "L")))
        ok(f"{name}: BP_minus_BR identity", abs(r["BP_minus_BR"] - (r["BP"] - r["BR"])) < TOL)
        rc = receipts.get(name)
        ok(f"{name}: receipt exit 0, args and corpus hash", rc is not None and rc["returncode"] == 0 and not rc["timed_out"]
           and rc["cmd"][-2:] == [cond, str(seed)] and list(rc["input_sha256"].values()) == [corpus_sha],
           "receipt missing" if rc is None else f"rc {rc['returncode']}, args {rc['cmd'][-2:]}")

    rec = {}
    if all(k in recs for k in want):
        D, sg, lg, mw_up = [], [], [], 0
        for s in SEEDS:
            S, L = recs[f"S-seed{s}.json"], recs[f"L-seed{s}.json"]
            sgap, lgap = S["BP"] - S["BR"], L["BP"] - L["BR"]
            D.append(lgap - sgap)
            sg.append(sgap)
            lg.append(lgap)
            mw_up += L["multiword_token_rate"] > S["multiword_token_rate"]
        mean, sd = statistics.mean(D), statistics.stdev(D)
        half = T_CRIT * sd / math.sqrt(len(D))
        lo, hi = mean - half, mean + half
        fidelity = statistics.mean(lg) >= FIDELITY
        pos = sum(d > 0 for d in D)
        if not fidelity:
            verdict = "inconclusive (fidelity failure)"
        elif mean >= TARGET_MEAN and lo > 0 and pos >= FLOOR_POS:
            verdict = "supported"
        elif -TIE <= lo and hi <= TIE:
            verdict = "tie"
        else:
            verdict = "inconclusive"
        rec = {"primary_endpoint": mean, "D_per_seed": dict(zip(map(str, SEEDS), D)), "sd": sd, "ci95": [lo, hi],
               "seeds_D_positive": pos, "n_seeds": len(D), "mean_L_gap": statistics.mean(lg),
               "mechanism_seeds_L_above_S": mw_up, "verdict": verdict}
        ps = {p["seed"]: p for p in summary.get("per_seed", [])}
        ok("summary per-seed D matches recomputation", set(ps) == set(SEEDS)
           and all(abs(ps[s]["D"] - d) < TOL and abs(ps[s]["S_gap"] - a) < TOL and abs(ps[s]["L_gap"] - b) < TOL
                   for s, d, a, b in zip(SEEDS, D, sg, lg)))
        ok("reported mean D 18.71 and interval 17.00 to 20.43 match", round(mean, 2) == 18.71
           and round(lo, 2) == 17.00 and round(hi, 2) == 20.43, f"mean {mean:.4f}, ci {lo:.4f} to {hi:.4f}")
        ok("reported verdict supported, 5 of 5 seeds D above 0, mechanism 5 of 5", verdict == "supported" and pos == 5
           and mw_up == 5, f"verdict {verdict}, positive {pos}, mechanism {mw_up}")
    return checks, rec


def load():
    recs = {f: json.load(open(os.path.join(MAIN, f))) for f in os.listdir(MAIN)
            if f.endswith(".json") and f[0] in "SL" and "-seed" in f}
    receipts = {}
    for f in os.listdir(MAIN):
        if f.startswith("receipt-") and f.endswith(".json.gz"):
            with gzip.open(os.path.join(MAIN, f)) as g:
                receipts[f[len("receipt-"):-3]] = json.load(g)
    return recs, receipts, json.load(open(SUMMARY))


def corruptions(recs, receipts, summary, gold, csha):
    tests = []

    def run(name, r, rc=receipts, sm=summary, g=gold, h=csha):
        checks, _ = validate(r, rc, sm, g, h)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in checks),
                      "failed_checks": [c["name"] for c in checks if not c["ok"]][:4]})

    r = copy.deepcopy(recs)
    r["S-seed11.json"], r["S-seed12.json"] = r["S-seed12.json"], r["S-seed11.json"]
    run("reorder: swap S seed 11 and seed 12 result files", r)
    r = copy.deepcopy(recs)
    for k in ("seed",):
        r["S-seed11.json"][k], r["S-seed12.json"][k] = 11, 12
    a, b = r["S-seed11.json"], r["S-seed12.json"]
    for k in a:
        if k != "seed":
            a[k], b[k] = b[k], a[k]
    run("reorder: swap S seed 11 and 12 metrics with seed labels kept", r)
    r = copy.deepcopy(recs)
    r["L-seed13.json"]["BR"] -= 0.5
    r["L-seed13.json"]["BP_minus_BR"] += 0.5
    run("score change: L seed 13 BR lowered by 0.5 points (gap kept consistent)", r)
    r = copy.deepcopy(recs)
    r["L-seed13.json"]["hyp_tokens"] += 1
    run("score change: L seed 13 hyp_tokens plus 1", r)
    sm = copy.deepcopy(summary)
    sm["per_seed"][2]["D"] += 0.01
    run("score change: summary D for seed 13 plus 0.01", recs, sm=sm)
    r = copy.deepcopy(recs)
    del r["L-seed15.json"]
    run("membership change: drop L seed 15", r)
    r = copy.deepcopy(recs)
    r["L-seed16.json"] = dict(r["L-seed15.json"], seed=16)
    run("membership change: add an extra seed 16", r)
    run("membership change: scored slice shifted to utterances 1 to 1,000",
        recs, g=gold_counts_shift())
    r = copy.deepcopy(recs)
    r["S-seed14.json"], r["L-seed14.json"] = (dict(r["L-seed14.json"], condition="S"),
                                              dict(r["S-seed14.json"], condition="L"))
    run("label flip: S and L contents swapped for seed 14 with labels rewritten", r)
    r = copy.deepcopy(recs)
    r["S-seed14.json"]["condition"] = "L"
    run("label flip: S seed 14 relabelled L", r)
    run("hash change: corpus sha256 differs from the receipts", recs, h="0" * 64)
    return tests


def gold_counts_shift():
    global SCORED
    keep = SCORED
    SCORED = (0, 1000)
    try:
        return gold_counts(CORPUS)
    finally:
        SCORED = keep


def main():
    recs, receipts, summary = load()
    gold = gold_counts(CORPUS)
    csha = sha(os.path.realpath(CORPUS))
    tar_ok = sha(TAR) == TAR_SHA
    with tarfile.open(TAR) as t:
        member = next(m for m in t.getmembers() if m.name.endswith("br-phono.txt"))
        tar_member = hashlib.sha256(t.extractfile(member).read()).hexdigest()
    checks, rec = validate(recs, receipts, summary, gold, csha)
    checks.insert(0, {"name": "br_data.tar sha256 matches PROTOCOL.md", "ok": tar_ok, "detail": TAR_SHA})
    checks.insert(1, {"name": "extracted br-phono.txt equals the tar member", "ok": tar_member == csha, "detail": csha})
    tests = corruptions(recs, receipts, summary, gold, csha)
    inputs = {os.path.relpath(os.path.join(MAIN, f), PKG): sha(os.path.join(MAIN, f)) for f in sorted(os.listdir(MAIN))
              if f.endswith(".json") or f.endswith(".json.gz")}
    inputs["results/main-summary.json"] = sha(SUMMARY)
    inputs["PROTOCOL.md"] = sha(os.path.join(PKG, "PROTOCOL.md"))
    out = {"validator": "validate/validate_main.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": rec, "gold_counts": gold}
    if "--dry" not in sys.argv:
        with open(OUT, "x") as f:
            json.dump(out, f, indent=1)
    print(f"checks {sum(c['ok'] for c in checks)} of {len(checks)} ok; corruptions rejected "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)}; passed {out['passed']}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for t in tests:
        if not t["rejected"]:
            print("NOT REJECTED", t["name"])
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
