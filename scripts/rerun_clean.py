"""Clean rerun of every sealed (condition, seed) into results/rerun-main/, bytecode off, all runs in parallel.

Usage (through prt heavy): python -B scripts/rerun_clean.py            drives all 10 runs
                           python -B scripts/rerun_clean.py S 11       one run (used by the driver)
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
sys.dont_write_bytecode = True
from prt import integrity  # noqa: E402
from scripts.run_main import CONDITIONS, CORPUS, SEEDS, check_ready, run_one  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun-main")


def one(condition, seed):
    check_ready()
    with integrity.open_new(os.path.join(OUT, f"{condition}-seed{seed}.json")) as f:
        json.dump(run_one(condition, seed), f, indent=1)


def drive():
    check_ready()
    os.makedirs(OUT, exist_ok=True)
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHONPYCACHE")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    jobs = [(c, s) for s in SEEDS for c in CONDITIONS]

    def go(job):
        c, s = job
        r = integrity.run_with_receipt([py, "-B", os.path.abspath(__file__), c, str(s)],
                                       os.path.join(OUT, f"receipt-{c}-seed{s}.json.gz"), cwd=PKG,
                                       timeout=1800, env=env, inputs=(os.path.realpath(CORPUS),))
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                  {"condition": c, "seed": s, "returncode": r["returncode"], "seconds": r["seconds"]})
        return r["returncode"]

    with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        codes = list(ex.map(go, jobs))
    sys.exit(0 if all(c == 0 for c in codes) else 1)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        one(sys.argv[1], int(sys.argv[2]))
    else:
        drive()
