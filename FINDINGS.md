# Findings

Paper: Goldwater, Griffiths and Johnson (2009), "A Bayesian framework for word segmentation: Exploring the effects of context", Cognition 112(1). Model tested: the unigram Dirichlet process segmenter, in our own Python reimplementation of the Gibbs sampler in Appendix A (Eq. 16 and 17), with p# = 0.5 and alpha0 = 20.

## Primary result

Question: with the scored utterances held fixed, does the model's undersegmentation (boundary precision BP above boundary recall BR) grow when it trains on more utterances?

On utterances 1,001 to 2,000 of the Bernstein-Ratner corpus (1,000 of 9,790 utterances), training on 8,790 utterances (condition L) instead of only the 1,000 scored ones (condition S) widened BP minus BR by a mean of 18.71 points over 5 seeds (sd 1.38, 95% t interval 17.00 to 20.43). D was above 0 in 5 of 5 seeds: 19.86, 20.30, 18.13, 18.39 and 16.89 points for seeds 11 to 15. The sealed target was a mean D of at least 8 points with the interval above 0, so by the protocol rule the hypothesis is supported (actual local execution, locally frozen protocol).

## Control beside it

Condition S used the same model, hyperparameters, annealing schedule, seeds and scored utterances, and differed from L only in leaving out 7,790 unscored training utterances.

| Measure on utterances 1,001 to 2,000 | S (1,000 trained) | L (8,790 trained) |
|---|---|---|
| BP minus BR, mean of 5 seeds | 15.23 | 33.94 |
| BP, range over 5 seeds | 86.58 to 88.88 | 91.87 to 94.06 |
| BR, range over 5 seeds | 71.00 to 74.23 | 57.60 to 59.55 |
| Token F, range over 5 seeds | 60.45 to 65.42 | 49.78 to 52.23 |
| Lexicon F, range over 5 seeds | 59.74 to 63.28 | 59.62 to 63.43 |
| Multiword token rate, range over 5 seeds | 18.55 to 21.47 | 33.51 to 34.42 |

The mechanism check went the predicted way. The multiword token rate is the share of hypothesized tokens that span at least one gold word boundary. It was higher in L than in S in 5 of 5 seeds (the protocol needed 4 of 5). More data made the model merge more true words into single units on the same utterances, and token F fell by 9.56 to 13.31 points per seed.

The fidelity precondition was met. Mean BP minus BR in L was 33.94 points against a threshold of 10. The paper reports 30.2 points (BP 92.4, BR 62.2, Table 1) on all 9,790 utterances at 20,000 iterations.

## Checks on the result

- An independent validator that imports none of the run code recomputed the gold counts from the corpus (3,262 tokens, 2,262 internal boundaries, 353 types on the scored slice), then the primary statistics and the verdict. 107 of 107 checks passed. It rejected 11 of 11 planted corruptions (separately implemented local validation).
- A clean rerun of all 10 of 10 runs in the same locked environment reproduced 180 of 180 compared fields exactly. Wall-clock seconds were excluded from the comparison (clean rerun).

## What failed

- The baseline fidelity check failed its own tolerance. On the development slice (utterances 1 to 1,000, 2,000 iterations), BP exceeded BR in 3 of 3 seeds, but by only 3.9 to 8.1 points against the stated 10-point threshold. That failure is the reason the size comparison was designed. Extra 500-utterance runs, added after that verdict and not planned in advance, gave a mean gap of -0.04 over 3 seeds.
- No sealed run crashed: 10 of 10 exited 0, and no amendment was needed.

## Limits

- This tests our reimplementation, not the authors' C++ code, which carries no license and was used only as a reference.
- The schedule ran 2,000 iterations in 10 annealing blocks. The paper used 20,000, so absolute scores may differ from a full-length run.
- Only one scored set of 1,000 utterances and one corpus were used, with 5 seeds. The interval reflects seed-to-seed variation only, not variation across scored sets.
- Only two training sizes were compared (1,000 and 8,790 utterances), so the shape of the trend in between is unknown.
- No literature search for prior corpus-size studies of this model was done, so we make no novelty claim.

## Unrun

- A full-corpus run at the paper's 20,000 iterations (about 45 minutes at 0.136 s per sweep).
- Intermediate training sizes and a second scored slice.
- A literature search for prior corpus-size studies of this model.
