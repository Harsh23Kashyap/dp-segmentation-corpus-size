# Feasibility

## Tools

- Python 3.13.14 (uv-managed venv in environment/.venv), uv 0.11.31, pytest 8.3.4 pinned in environment/pyproject.toml and locked in environment/uv.lock. The sampler uses only the standard library (random, math, collections).
- Install commands actually used: `cd environment && uv lock && uv sync`.

## Inputs

- br-phono.txt from br_data.tar, sha256 of the tar 096ddaea164df7155fb90a4f828ac262a6f115e6aee6935aae2ca2908115d3ba (SOURCES.md), extracted in the shared cache at cache/datasets/goldwater-dpseg/x/. 9,790 utterances, 33,399 tokens (counted locally).
- No third-party code is used; the official C++ release is not compiled or copied.

## Preflight

- Tests: 8 of 8 pass (`environment/.venv/bin/python -m pytest -q tests`), including the scorer against the worked example on p. 14 of the preprint.
- Timing, one sweep each: 0.136 s over 9,790 utterances, 0.013 s over 1,000 (actual local execution).
- Development-slice baseline: 3 runs of 1,000 utterances at about 22 s each, 3 runs of 500 utterances (results/baseline/).
- Planned cost of the sealed experiment: 5 seeds x (one L run of about 4 to 5 min plus one S run of about 22 s), about 25 min CPU, unrun.
