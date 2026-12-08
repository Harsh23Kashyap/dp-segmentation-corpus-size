# Paper selection

Quick depth (speed first). Shortlist of 2; the first that passes the feasibility gate is taken. Checked 2026-12-05.

## Candidate 1: A Bayesian framework for word segmentation: Exploring the effects of context

- Venue: Cognition 112(1), pp. 21 to 54, 2009 (as listed on her publications page).
- Authors: Sharon Goldwater (first author), Thomas L. Griffiths, Mark Johnson. The preprint title page lists no affiliations, so affiliation at publication is not verified here; authorship is verified from the preprint and her official publications list.
- Open access: author preprint, https://homepages.inf.ed.ac.uk/sgwater/papers/cognition-hdp.pdf (57 pages, sha256 002ac659...1307b14).
- Code: dpseg 1.2.1, C++, https://homepages.inf.ed.ac.uk/sgwater/software/dpseg-1.2.1.tar.gz. No LICENSE file; the README says "This program may be used freely for research purposes" and asks for acknowledgement. Not an open-source license, so it stays in private/ and is not copied into public files. It needs a C++ compile, so it is used only as a reference; the reproduction is a separate Python and numpy implementation of the sampler from the paper's Appendix A.
- Data: Brent's phonemic version of the Bernstein-Ratner corpus (CHILDES), https://homepages.inf.ed.ac.uk/sgwater/software/br_data.tar. No LICENSE file; its README says the files were "redistributed with his permission" (Michael Brent) and lists required citations. 9790 utterances, matching the paper. The CHILDES or TalkBank terms for derived files are not checked yet (open question).
- Feasibility gate:
  - Authorship: pass (first author).
  - Access: pass (official preprint).
  - Artifact: pass with a reimplementation (official code is research-only C++; the mechanism is fully specified in Equations 16 and 17 and the annealing schedule on p. 49).
  - Data: pass (public download, about 0.4 MB; permission noted in its README).
  - Compute fit: conditional pass. The paper runs 20,000 Gibbs iterations over about 23,600 ambiguous boundary positions (33,399 tokens minus 9,790 utterance ends). A pure Python iteration is estimated, not measured, at about 1 second, so 20,000 iterations would take hours. The plan is a shortened schedule (about 1,000 to 2,000 iterations with the same 10-step annealing compressed), a conservative estimate of 15 minutes per run on CPU, or numba if a first timing shows Python is too slow.
  - Scale: the result to reproduce is qualitative and large: undersegmentation shown as boundary precision far above boundary recall (BP 92.4 vs BR 62.2 in Table 1) and token F well below the online baselines. This should show at shortened schedules; the exact F of 53.8 may not.
- Substance scores: scientific value 26/30, centrality 25/25, headroom 14/20, scale invariance 12/15, application and fit 8/10. Total 85/100.

## Candidate 2: Online learning mechanisms for Bayesian models of word segmentation

- Venue: Research on Language and Computation 8(2), pp. 107 to 132, 2010. Authors: Lisa Pearl, Sharon Goldwater, Mark Steyvers (second author).
- Open access: https://homepages.inf.ed.ac.uk/sgwater/papers/ROLC11-online.pdf
- Not gated: candidate 1 passed first, so no time was spent on this one (speed-first rule).

## Chosen paper

Chosen paper: Candidate 1, Goldwater, Griffiths and Johnson (2009), the unigram Dirichlet process (DP) model result in Table 1 and Table 2 (p# = 0.5, alpha0 = 20). It is her central first-author work, it uses a public corpus under 1 MB, and its primary effect (undersegmentation of frequent collocations) is a large gap that a numpy Gibbs sampler on a laptop CPU can test at reduced iterations.
