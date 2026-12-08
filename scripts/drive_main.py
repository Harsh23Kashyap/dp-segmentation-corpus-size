"""Runs every (condition, seed) of the sealed protocol with one receipt each. Start through prt heavy."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
from scripts.run_main import CONDITIONS, CORPUS, OUT, SEEDS, check_ready  # noqa: E402


def main():
    check_ready()
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    for seed in SEEDS:
        for cond in CONDITIONS:
            r = integrity.run_with_receipt([py, os.path.join(PKG, "scripts", "run_main.py"), cond, str(seed)],
                                           os.path.join(OUT, f"receipt-{cond}-seed{seed}.json.gz"), cwd=PKG,
                                           timeout=1800, inputs=(os.path.realpath(CORPUS),))
            integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                      {"condition": cond, "seed": seed, "returncode": r["returncode"], "seconds": r["seconds"]})


if __name__ == "__main__":
    main()
