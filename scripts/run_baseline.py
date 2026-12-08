"""Development-slice baseline: utterances 1 to 1,000, 3 seeds, 2,000 annealed iterations."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src.dpseg import Sampler, read_corpus, score  # noqa: E402

CORPUS = os.path.join(PKG, "..", "..", "cache", "datasets", "goldwater-dpseg", "x", "br-phono.txt")


def main():
    seed, iters = int(sys.argv[1]), int(sys.argv[2])
    n_utt = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    gold = read_corpus(CORPUS, 0, n_utt)
    t = time.time()
    s = Sampler(gold, seed=seed)
    s.run(iters)
    res = score(gold, s.segmentation())
    res.update(seed=seed, iterations=iters, utterances=len(gold), seconds=round(time.time() - t, 1),
               neg_log_prob=round(s.log_prob(), 1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
