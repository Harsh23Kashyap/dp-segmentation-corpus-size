# Gap

## Demonstrated

Goldwater, Griffiths and Johnson (2009) show that a unigram Dirichlet process segmenter (p# = 0.5, alpha0 = 20), run as an annealed Gibbs sampler over Brent's 9,790-utterance phonemic Bernstein-Ratner corpus, undersegments: boundary precision 92.4 against boundary recall 62.2 (Table 1, p. 16), and about 30% of proposed types are multiword collocations (p. 16). The paper attributes this to the unigram independence assumption: frequent word pairs are better explained as single lexical items when words are assumed independent. Assumptions: idealized phonemic input with no acoustic variation, batch inference with all data in memory, uniform phoneme probabilities in the base distribution.

## Reproducible here

The sampler is fully specified by Eq. 16 and 17 and the annealing schedule (pp. 46 to 49), so a Python reimplementation runs here: one sweep over all 9,790 utterances took 0.136 s, and over 1,000 utterances 0.013 s (actual local execution, one timing each). On the development slice (utterances 1 to 1,000, 2,000 iterations, 3 seeds) BP exceeded BR in 3 of 3 seeds, but by only 3.9 to 8.1 points against the reported 30.2 (BASELINE_FIDELITY.md).

## Weakness

The paper reports the undersegmentation effect at one corpus size, the full 9,790 utterances. The explanation it gives (word independence makes frequent collocations cheaper to store whole) implies the effect depends on how often collocations recur, and so on corpus size, but the paper does not vary corpus size for the unigram model. Our development slice gave a mean BP minus BR of 5.45 at 1,000 utterances and -0.04 at 500 utterances (3 seeds each), which suggests that the 30.2 point gap may be partly a property of the full corpus size rather than of the model alone. This is a development-slice observation, not a result.

## Prior work

The paper itself fixes the bias with a bigram hierarchical DP (Section 5), so a model change is not new. The closest prior work met in the reading is the paper's own discussion of incremental and online learners (pp. 13, 32) and the shortlisted follow-up, Pearl, Goldwater and Steyvers (2010), on online learning mechanisms, which changes inference, not corpus size. No literature search was run (quick depth).

## Outcomes

- Useful: the corpus-size gap difference (L minus S, PROTOCOL.md) is at least 8 points with a 95% interval above zero, which shows the reported undersegmentation grows with data for a fixed scored set.
- Tie: the difference lies within plus or minus 3 points with a 95% interval inside that margin; the undersegmentation would then be a size-independent model property, as the paper's framing implies.
- Failure: the L condition does not reach BP minus BR of at least 10 points, which means our reimplementation or the shortened schedule does not reproduce the paper's effect, and the size question cannot be answered here.
