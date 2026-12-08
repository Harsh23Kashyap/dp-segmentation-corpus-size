"""Sealed runner for the corpus-size experiment in PROTOCOL.md. One process per (condition, seed)."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(PKG, "..", "..", "toolkit")
sys.path.insert(0, PKG)
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402
from src.dpseg import Sampler, read_corpus, score  # noqa: E402

CORPUS = os.path.join(PKG, "..", "..", "cache", "datasets", "goldwater-dpseg", "x", "br-phono.txt")
CONDITIONS = {"S": (1000, 2000), "L": (1000, 9790)}
SCORE_SET = (1000, 2000)
SEEDS = (11, 12, 13, 14, 15)
ITERATIONS = 2000
OUT = os.path.join(PKG, "results", "main")


def check_ready(pkg=PKG):
    problems = integrity.check_seal(pkg) if os.path.exists(os.path.join(pkg, "results", "freeze.json")) else ["no seal"]
    if problems:
        raise SystemExit("seal check failed: " + "; ".join(problems))


def run_one(condition, seed):
    start, stop = CONDITIONS[condition]
    utts = read_corpus(CORPUS, start, stop)
    t = time.time()
    s = Sampler(utts, seed=seed)
    s.run(ITERATIONS)
    k = SCORE_SET[1] - SCORE_SET[0]
    res = score(utts[:k], s.segmentation()[:k])
    res.update(condition=condition, seed=seed, train_utterances=len(utts), scored_utterances=k,
               iterations=ITERATIONS, seconds=round(time.time() - t, 1))
    return res


def main():
    check_ready()
    condition, seed = sys.argv[1], int(sys.argv[2])
    path = os.path.join(OUT, f"{condition}-seed{seed}.json")
    with integrity.open_new(path) as f:
        json.dump(run_one(condition, seed), f, indent=1)


if __name__ == "__main__":
    main()
