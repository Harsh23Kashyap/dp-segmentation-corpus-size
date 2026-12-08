"""Compares the clean rerun (results/rerun-main/) with the sealed run (results/main/) field by field.

Rule from PROTOCOL.md (Rerun tolerance): every field must match exactly. The wall-clock field
"seconds" is a timing, not a result, and is excluded. Writes results/rerun.json once.
Run: python3 -B validate/compare_rerun.py
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = os.path.join(PKG, "results", "main"), os.path.join(PKG, "results", "rerun-main")
RUNS = [f"{c}-seed{s}.json" for s in (11, 12, 13, 14, 15) for c in ("S", "L")]
EXCLUDED = ["seconds"]


def main():
    diffs, compared = [], []
    for name in RUNS:
        pa, pb = os.path.join(A, name), os.path.join(B, name)
        if not os.path.exists(pb):
            diffs.append({"run": name, "field": "(file)", "sealed": "present", "rerun": "missing"})
            continue
        a, b = json.load(open(pa)), json.load(open(pb))
        with gzip.open(os.path.join(B, f"receipt-{name[:-5]}.json.gz")) as g:
            rc = json.load(g)
        if rc["returncode"] != 0:
            diffs.append({"run": name, "field": "returncode", "sealed": 0, "rerun": rc["returncode"]})
        for k in sorted(set(a) | set(b)):
            if k in EXCLUDED:
                continue
            compared.append(f"results/main/{name}#/{k}")
            if a.get(k) != b.get(k):
                diffs.append({"run": name, "field": k, "sealed": a.get(k), "rerun": b.get(k)})
    py = "environment/.venv/bin/python"
    out = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); "
                          "PYTHONDONTWRITEBYTECODE=1 and python -B, sys.dont_write_bytecode; new output directory "
                          "results/rerun-main; the sampler reads no cache",
           "commands": ["cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
                        "python3 -m prt heavy -- " + os.path.join(PKG, py) + " -B " + os.path.join(PKG, "scripts", "rerun_clean.py"),
                        "python3 -B validate/compare_rerun.py"],
           "runs": RUNS, "compared": compared, "excluded_fields": EXCLUDED,
           "tolerances": {"all result fields": "exact equality (PROTOCOL.md, Rerun tolerance)"},
           "matched": not diffs, "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(f"runs {len(RUNS)}, fields compared {len(compared)}, differences {len(diffs)}, matched {not diffs}")
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
