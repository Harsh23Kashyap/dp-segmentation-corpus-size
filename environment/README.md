# Environment

On a fresh machine with uv installed:

    cd environment
    uv sync            # creates .venv from uv.lock (Python 3.13, pytest 8.3.4)
    cd ..
    environment/.venv/bin/python -m pytest -q tests

The corpus is br_data.tar from https://homepages.inf.ed.ac.uk/sgwater/software/br_data.tar (sha256 in SOURCES.md). Extract it so that br-phono.txt sits at ../../cache/datasets/goldwater-dpseg/x/br-phono.txt relative to the package root, or edit CORPUS in scripts/run_main.py before sealing.
