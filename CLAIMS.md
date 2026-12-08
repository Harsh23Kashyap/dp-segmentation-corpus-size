# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Values are in claims.json.

## C1

On utterances 1,001 to 2,000 of the Bernstein-Ratner corpus (1,000 of 9,790 utterances), training on 8,790 utterances instead of only the 1,000 scored ones widened BP minus BR by a mean of 18.71 points over 5 seeds (sd 1.38, 95% t interval 17.00 to 20.43).

- Label: actual local execution
- Evidence: results/main-summary.json#/primary/mean_D, results/main-summary.json#/primary/sd_D, results/main-summary.json#/primary/ci95, PROTOCOL.md

## C2

D was above 0 in 5 of 5 seeds: 19.86, 20.30, 18.13, 18.39 and 16.89 points for seeds 11 to 15.

- Label: actual local execution
- Evidence: results/main-summary.json#/primary/seeds_D_positive, results/main-summary.json#/per_seed

## C3

The sealed target was a mean D of at least 8 points with the interval above 0, so by the protocol rule the hypothesis is supported.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, results/main-summary.json#/verdict

## C4

Mean BP minus BR on the same 1,000 scored utterances was 15.23 points in the 1,000-utterance control and 33.94 points with 8,790 training utterances.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed, results/main-summary.json#/fidelity/mean_L_gap

## C5

Over 5 seeds, BP ranged 86.58 to 88.88 in the control and 91.87 to 94.06 with more data; BR ranged 71.00 to 74.23 and 57.60 to 59.55.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed

## C6

Token F ranged 60.45 to 65.42 in the control and 49.78 to 52.23 with more data, a drop of 9.56 to 13.31 points per seed; lexicon F ranged 59.74 to 63.28 and 59.62 to 63.43.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed

## C7

The share of hypothesized tokens spanning a gold word boundary was higher with more data in 5 of 5 seeds (18.55 to 21.47 percent in the control, 33.51 to 34.42 percent with more data); the protocol needed 4 of 5.

- Label: actual local execution
- Evidence: results/main-summary.json#/mechanism, results/main-summary.json#/per_seed

## C8

The fidelity precondition was met: mean BP minus BR with 8,790 training utterances was 33.94 points against a threshold of 10; the paper reports 30.2 points (BP 92.4, BR 62.2, Table 1) on all 9,790 utterances at 20,000 iterations.

- Label: actual local execution
- Evidence: results/main-summary.json#/fidelity, BASELINE_FIDELITY.md

## C9

An independent validator recomputed the gold counts (3,262 tokens, 2,262 internal boundaries, 353 types), the primary statistics and the verdict; 107 of 107 checks passed and 11 of 11 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/main-validation.json#/gold_counts, results/main-validation.json#/checks, results/main-validation.json#/corruption_tests, results/main-validation.json#/passed

## C10

A clean rerun of 10 of 10 runs in the same locked environment reproduced 180 of 180 compared fields exactly, excluding wall-clock seconds.

- Label: clean rerun
- Evidence: results/rerun.json#/compared, results/rerun.json#/runs

## C11

On the development slice (utterances 1 to 1,000, 2,000 iterations), BP exceeded BR in 3 of 3 seeds but by only 3.9 to 8.1 points, under the stated 10-point tolerance.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline

## C12

This tests our Python reimplementation at 2,000 of the paper's 20,000 iterations on one scored set of 1,000 utterances and two training sizes; it does not test the authors' code.

- Label: locally frozen
- Evidence: PROTOCOL.md

## C13

Not run: a full-corpus run at 20,000 iterations, intermediate training sizes, a second scored slice, and a literature search for prior corpus-size studies of this model.

- Label: unrun
- Evidence: PROTOCOL.md

## C14

Per seed (11, 12, 13, 14 and 15), BP minus BR on utterances 1,001 to 2,000 was 14.66, 13.71, 15.58, 16.16 and 16.05 points in the 1,000-utterance control and 34.52, 34.01, 33.71, 34.55 and 32.94 points with 8,790 training utterances.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed

## C15

Per seed (11 to 15), BP was 88.88, 86.61, 86.58, 88.70 and 88.11 and BR was 74.23, 72.90, 71.00, 72.55 and 72.06 in the control; with more data BP was 94.06, 93.25, 93.21, 92.15 and 91.87 and BR was 59.55, 59.24, 59.50, 57.60 and 58.93.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed

## C16

Per seed (11 to 15), the multiword token rate was 18.55, 19.63, 21.47, 20.53 and 20.00 percent in the control and 33.51, 33.98, 33.84, 34.42 and 34.23 percent with more data; token F was 65.42, 62.08, 60.45, 63.09 and 63.09 and 52.23, 51.20, 50.89, 49.89 and 49.78.

- Label: actual local execution
- Evidence: results/main-summary.json#/per_seed
