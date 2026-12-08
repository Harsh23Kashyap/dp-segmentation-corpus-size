import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.dpseg import Sampler, score, words_from_bounds  # noqa: E402


def test_score_worked_example_p14():
    gold = [["look", "at", "the", "big", "dog", "there"]]
    hyp = [["look", "at", "the", "bigdo", "g", "the", "re"]]
    s = score(gold, hyp)
    assert round(s["P"], 1) == 42.9 and round(s["R"], 1) == 50.0 and round(s["F"], 1) == 46.2
    assert round(s["BP"], 1) == 66.7 and round(s["BR"], 1) == 80.0 and round(s["BF"], 1) == 72.7
    assert round(s["LP"], 1) == 50.0 and round(s["LR"], 1) == 50.0


def test_words_from_bounds():
    assert words_from_bounds("abcd", [0, 1, 0]) == ["ab", "cd"]
    assert words_from_bounds("abcd", [0, 0, 0]) == ["abcd"]


def test_counts_stay_consistent():
    utts = [["yu", "want", "tu"], ["si", "D6", "bUk"], ["lUk"]] * 5
    s = Sampler(utts, seed=3)
    for p in (0.2, 1.0):
        s.sweep(p)
    segs = s.segmentation()
    assert sum(len(u) for u in segs) == s.n
    assert s.n_final == len(utts)
    assert sum(s.counts.values()) == s.n
    assert math.isfinite(s.log_prob())


def test_seed_determinism():
    utts = [["yu", "want", "tu"], ["si", "D6", "bUk"]] * 4
    a, b = Sampler(utts, seed=7), Sampler(utts, seed=7)
    a.run(20)
    b.run(20)
    assert a.bounds == b.bounds
