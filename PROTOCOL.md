# Protocol: corpus size and undersegmentation in the unigram DP segmenter

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. No run of scripts/run_main.py has been made. Development runs used utterances 1 to 1,000 only (results/exposure-ledger.md).

## Question

Does the undersegmentation reported by Goldwater, Griffiths and Johnson (2009) for the unigram DP model (BP 92.4 against BR 62.2, Table 1) grow with the amount of training data, when the scored utterances are held fixed?

## Hypothesis

Under Eq. 16 and 17 the probability of keeping a frequent collocation as one word rises with its count n_l, while the novel-word term alpha0 P0 is fixed. Training on more utterances therefore raises BP minus BR on a fixed scored set, and raises the share of hypothesized tokens that span a gold word boundary.

## Data

br-phono.txt, Brent's phonemic Bernstein-Ratner corpus, 9,790 utterances (br_data.tar, sha256 096ddaea164df7155fb90a4f828ac262a6f115e6aee6935aae2ca2908115d3ba). Utterances 1 to 1,000 are the development slice and are not used below.

## Evaluation cohort

Rule fixed now: the scored set is utterances 1,001 to 2,000 (1,000 utterances, 0-based slice [1000, 2000)). Condition S trains on exactly those utterances. Condition L trains on utterances 1,001 to 9,790 (8,790 utterances) and is scored on its first 1,000, the same utterances as S. Seeds 11, 12, 13, 14, 15 (5 seeds), the smallest number whose minimum detectable effect clears the 8-point precision floor (Analysis plan). The development slice (utterances 1 to 1,000, seeds 0 to 2) was used before the seal and is excluded.

## Methods

src/dpseg.py, our reimplementation of the paper's Gibbs sampler (Appendix A, Eq. 16 and 17): p# = 0.5, alpha0 = 20, rho = 2, uniform phoneme probabilities, utterance-level initialization, 2,000 iterations in 10 blocks of 200 with exponents 0.1 to 1.0, one final sample scored. Runner: scripts/run_main.py (one condition and seed per process, refuses to run if the seal does not match, refuses to overwrite a result), driven by scripts/drive_main.py through `prt heavy`, one gzip receipt per run.

## Control

Condition S: same model, hyperparameters, schedule, seeds and scored utterances, trained only on the scored 1,000 utterances. It is the strongest equally informed control because the only difference from L is the extra 7,790 unscored utterances.

## Primary endpoint

Per seed, D = (BP minus BR in L) minus (BP minus BR in S), on utterances 1,001 to 2,000, in percentage points. Target for support: mean D at least 8 points with a 95% interval above 0.

## Analysis plan

- Independent unit: seed (an independent chain). S and L share a seed, so D is paired by seed; there is no further clustering because every run scores the same 1,000 utterances.
- Method: mean of D over 5 seeds with a two-sided 95% t interval (4 degrees of freedom, t = 2.776).
- Minimum detectable effect: the development slice gave seed-to-seed sd of BP minus BR of 2.29 (1,000 utterances) and 3.69 (500 utterances); treating the conditions as unpaired gives sd of D about 4.34. With 5 seeds, alpha 0.05 two-sided and power 0.8, MDE = (2.776 + 0.84) x 4.34 / sqrt(5) = 7.0 points; 4 seeds give 8.7, above the 8-point floor, so 5 is the smallest cohort that clears it. The paper's full-corpus gap (30.2) minus our 1,000-utterance gap (5.45) suggests an effect near 25 points, well above the MDE.
- Discordant-pair floor: at least 4 of 5 seeds must have D greater than 0 for support.
- Equivalence margin for a tie: plus or minus 3 points; a tie is declared if the 95% interval of D lies inside it.
- Fidelity precondition: mean BP minus BR in L must be at least 10 points. If not, the result is inconclusive as a fidelity failure.
- Inconclusive otherwise: any outcome that is neither support, tie nor fidelity failure.

## Secondary measures

- Mechanism check: the multiword token rate (share of hypothesized tokens whose span contains at least one gold internal boundary) on the scored set; the hypothesis predicts it is higher in L than in S in at least 4 of 5 seeds.
- Token F, BF, LF and BR per condition, reported descriptively.

## Costs

About 0.136 s per sweep over 8,790 to 9,790 utterances and 0.013 s over 1,000 (one timing each), so about 4.5 min per L run and 22 s per S run; 10 runs total, about 25 min CPU. No network, no GPU.

## Rerun tolerance

A clean rerun of any (condition, seed) must reproduce its JSON exactly, since the sampler uses a seeded standard-library generator; any difference is a defect to investigate, not noise.

## Failure handling

A crashed or timed-out run keeps its receipt and log; the fix goes in AMENDMENT-1.md and runs into a new results directory. No result file is overwritten. If the fidelity precondition fails, no size claim is made.

## Validation scope

This tests our reimplementation at a shortened schedule (2,000 of 20,000 iterations) and one scored set of 1,000 utterances. It does not test the authors' code, the full annealing schedule, the MAP approximation or other corpora.

## Unrun

- The sealed experiment: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/drive_main.py`
- A full-corpus run at the paper's 20,000 iterations (about 45 min at 0.136 s per sweep).
- A literature search for prior corpus-size studies of this model.
