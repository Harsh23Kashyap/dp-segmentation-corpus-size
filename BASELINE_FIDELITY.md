# Baseline fidelity

Written 2026-12-05 before any baseline run. The Verdict section is filled after the run.

## Reported

Goldwater, Griffiths and Johnson (2009), Cognition 112(1), Table 1 (preprint p. 16): unigram DP model, p# = 0.5, alpha0 = 20, one sample after 20,000 annealed Gibbs iterations on all 9,790 utterances: P 61.9, R 47.6, F 53.8, BP 92.4, BR 62.2, BF 74.3, LP 57.0, LR 57.5, LF 57.2. The ordering we check is undersegmentation: BP exceeds BR by 30.2 points. Table 2 gives a run-to-run sd of 0.32 F points over 10 independent runs.

## Ours

- No released outputs, logs or checkpoints exist for this table, so this is a run of the smallest baseline, not a replay.
- Sampler: our own Python reimplementation of Eq. 16 and 17 (src/dpseg.py), uniform phoneme probabilities, rho = 2, utterance-level initialization (no internal boundaries).
- Development slice only: utterances 1 to 1,000 of br-phono.txt (1,000 of 9,790), scored against the same 1,000 gold utterances.
- Schedule: 2,000 iterations in 10 blocks of 200 with exponents 0.1, 0.2, ..., 1.0, against the paper's 20,000 in 10 blocks of 2,000.
- 3 seeds (0, 1, 2).

## Tolerance

Stated before running. Pass if BP exceeds BR by at least 10 points in 3 of 3 seeds. Exact values are not expected to match because the slice is about one tenth of the corpus and the schedule one tenth of the iterations; absolute F, BP and BR are reported but not tested.

## Verdict

Outside tolerance. Development slice, 2,000 iterations (actual local execution, receipts in results/baseline/):

| Utterances | Seed | F | BP | BR | BP minus BR |
|---|---|---|---|---|---|
| 1,000 | 0 | 67.7 | 84.8 | 80.5 | 4.3 |
| 1,000 | 1 | 69.7 | 85.1 | 81.2 | 3.9 |
| 1,000 | 2 | 69.5 | 87.1 | 79.0 | 8.1 |
| 500 | 0 | 69.5 | 84.8 | 80.6 | 4.2 |
| 500 | 1 | 67.6 | 79.7 | 82.0 | -2.3 |
| 500 | 2 | 71.2 | 82.5 | 84.6 | -2.1 |

BP exceeded BR in 3 of 3 seeds at 1,000 utterances, the reported direction, but by 3.9 to 8.1 points, under the 10-point threshold, against 30.2 reported on the full corpus. Two explanations remain open: the slice is one tenth of the corpus, and at 500 utterances the gap was smaller still (mean -0.04 over 3 seeds against 5.45 at 1,000), which points to corpus size; or the reimplementation or the shortened schedule differs from the paper. Decision: the sealed protocol includes a large-corpus condition (8,790 utterances) whose BP minus BR must reach 10 points before the size comparison is interpreted; if it does not, the result is reported as a fidelity failure, not as evidence about corpus size. The 500-utterance runs were added after the 1,000-utterance verdict, not planned in advance.
