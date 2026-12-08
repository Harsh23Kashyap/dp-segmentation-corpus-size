# validate

- `validate_main.py`: independent validator. Imports no module from src/ or scripts/; recomputes gold counts from the corpus and checks every reported score, the splits, receipts, hashes and the verdict, then runs 11 planted corruptions. `--dry` prints without writing.
- `compare_rerun.py`: compares results/rerun-main/ with results/main/ field by field (wall-clock seconds excluded) and writes results/rerun.json once.
