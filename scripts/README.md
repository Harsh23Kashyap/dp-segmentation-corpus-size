# scripts

- `run_baseline.py`, `drive_baseline.py`: baseline fidelity runs on utterances 1 to 1,000.
- `run_main.py`, `drive_main.py`: the 10 sealed runs (conditions S and L, seeds 11 to 15) with one receipt each. Sealed.
- `analyze_main.py`: writes results/main-summary.json (written after the seal).
- `rerun_clean.py`: clean rerun into results/rerun-main/.

Run heavy scripts with environment/.venv/bin/python. They refuse to overwrite outputs.
