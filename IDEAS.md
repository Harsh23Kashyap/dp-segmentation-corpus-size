# Ideas

## Candidates

1. Corpus size and undersegmentation. Hold the scored utterances fixed (utterances 1,001 to 2,000) and train on either those 1,000 utterances or on utterances 1,001 to 9,790. Mechanism: the count term n_l in Eq. 16 grows with data for frequent collocations while the novel-word cost alpha0 P0 does not, so storing a collocation whole should win more often in the larger corpus. Cost: about 4.5 min per large run, 22 s per small run.
2. Phoneme base distribution. Replace uniform phoneme probabilities in P0 with corpus phoneme frequencies. Mechanism: frequent phonemes make long frequent strings cheaper, which may raise collocation rate. Cost similar, but the paper's p# sweep (Figure 2) already probes the length term of P0, so the expected information is lower.
3. Annealing length. Compare 500 and 2,000 iterations on the same corpus to test whether the shortened schedule itself changes BP minus BR. Useful as a check on our own setup but it tests the sampler, not the model.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Pearl, Goldwater and Steyvers (2010), Online learning mechanisms for Bayesian models of word segmentation, Research on Language and Computation 8(2):107 to 132, which studies inference constraints rather than corpus size for the batch learner. Whether any later paper varies corpus size for the unigram DP segmenter is unknown here.

## Chosen hypothesis

Candidate 1. With the model, hyperparameters (p# = 0.5, alpha0 = 20, rho = 2), schedule (2,000 annealed iterations) and scored utterances held fixed, training on 8,790 utterances gives a larger BP minus BR on the scored 1,000 utterances than training on those 1,000 alone, and the multiword token rate rises with it. The outcomes are told apart in PROTOCOL.md: a rise of at least 8 points supports it, a difference inside plus or minus 3 points is a tie (size-independent bias), and a large-corpus gap under 10 points means the reproduction failed and the test is inconclusive.
