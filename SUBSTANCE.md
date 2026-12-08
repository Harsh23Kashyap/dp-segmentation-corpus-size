# Substance

## What an expert learns

In a reimplementation of the unigram DP segmenter, the undersegmentation gap on a fixed set of 1,000 scored utterances rose from 15.23 to 33.94 points of BP minus BR (mean D 18.71, 95% interval 17.00 to 20.43, 5 of 5 seeds) when training grew from 1,000 to 8,790 utterances, with more multiword tokens in 5 of 5 seeds, which suggests the 30.2-point gap in Table 1 reflects corpus size and not only the model.

## Strongest objection

The runs used 2,000 annealing iterations instead of 20,000, and a 1,000-utterance chain may mix differently from an 8,790-utterance chain at the same sweep count. A sampler that has not converged could produce a difference in gap that reflects convergence, not the posterior. The full-length schedule and intermediate training sizes are unrun, so this cannot be ruled out.

## Auditor verdict

Accept. All 16 claims in claims.json trace to existing evidence (results/main-summary.json, results/main-validation.json, results/rerun.json, BASELINE_FIDELITY.md, PROTOCOL.md), and every display value appears on the built site. The independent validator passed 107 of 107 checks and rejected 11 of 11 planted corruptions, and the clean rerun matched on 180 of 180 fields. The finding is stated with its control (15.23 against 33.94) and its main limit (2,000 against 20,000 iterations, and the baseline slice missing its 10-point tolerance at 3.9 to 8.1). The objection above is real and is disclosed on the site and in the email; it limits the interpretation but does not make the result thin.

