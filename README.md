# Corpus size and undersegmentation in the unigram DP word segmenter

An independent study of "A Bayesian framework for word segmentation: Exploring the effects of context" (Goldwater, Griffiths and Johnson, 2009, Cognition 112(1)). We reimplemented the paper's unigram Dirichlet process segmenter in Python and tested one question against it.

## Question

The paper reports that the unigram model undersegments the 9,790-utterance Bernstein-Ratner corpus: boundary precision (BP) 92.4 against boundary recall (BR) 62.2 in Table 1. With the scored utterances held fixed, does that gap grow when the model trains on more utterances?

## Finding

On utterances 1,001 to 2,000 (1,000 of 9,790), training on 8,790 utterances instead of only the 1,000 scored ones widened BP minus BR by a mean of 18.71 points over 5 seeds (sd 1.38, 95% t interval 17.00 to 20.43). D was above 0 in 5 of 5 seeds. The control, trained on the 1,000 scored utterances only, had a mean gap of 15.23 points; the larger training set had 33.94. The share of hypothesized tokens spanning a true word boundary was higher with more data in 5 of 5 seeds. The sealed target (mean D at least 8, interval above 0) was met.

Main limit: the runs used 2,000 annealing iterations, not the paper's 20,000, and chains of different sizes may mix differently at the same sweep count. The baseline check on utterances 1 to 1,000 failed its own 10-point tolerance (gaps 3.9 to 8.1 over 3 seeds). See FINDINGS.md for the full table and limits.

## What was reproduced, extended and measured

- Reproduced: the unigram DP model and its Gibbs sampler (Appendix A, Eq. 16 and 17) in `src/dpseg.py`, with p# 0.5 and alpha0 20, and the paper's token, boundary and lexicon scoring (unit-tested on the worked example on p. 14 of the preprint).
- Extended: a sealed two-condition comparison of training size on a fixed scored set (PROTOCOL.md, sealed in results/freeze.json).
- Measured: 10 of 10 sealed runs (2 conditions by 5 seeds), an independent validator (107 of 107 checks, 11 of 11 planted corruptions rejected) and a clean rerun (180 of 180 fields equal).
- The site (`website/`) shows the result, the control beside it, a per-seed inspector with a checked JSON export, and the methods and limits.

## Install and run

Python 3.13 and uv:

    cd environment && uv sync && cd ..
    environment/.venv/bin/python -m pytest -q tests

The corpus is br_data.tar from https://homepages.inf.ed.ac.uk/sgwater/software/br_data.tar (sha256 096ddaea164df7155fb90a4f828ac262a6f115e6aee6935aae2ca2908115d3ba). Extract it so `br-phono.txt` sits at `../../cache/datasets/goldwater-dpseg/x/br-phono.txt` from this folder. Then:

    python3 -B validate/validate_main.py --dry        # independent validator on saved outputs
    environment/.venv/bin/python scripts/drive_main.py   # all 10 sealed runs, about 25 minutes of CPU
    environment/.venv/bin/python -B scripts/rerun_clean.py   # clean rerun into a new folder

The run and rerun scripts refuse to overwrite existing outputs.

Site:

    cd website && npm ci && npm run build && npm run check
    npm run preview        # serves on 127.0.0.1

## Evidence labels

Results are labelled `actual local execution`, `locally frozen`, `separately implemented local validation`, `clean rerun` or `locally QA checked`. Deployment is `awaiting deployment`. Work not done is `unrun` (FINDINGS.md lists it).

## Limits

Our reimplementation, not the authors' code; 2,000 iterations; one scored slice of 1,000 utterances; two training sizes only; seed variation only in the interval; no literature search, so no novelty claim.

## Licenses and credits

Our code is MIT (LICENSE). The corpus and paper keep their own terms (DATA_AND_LICENSES.md); the corpus is not included. Credits are in THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
