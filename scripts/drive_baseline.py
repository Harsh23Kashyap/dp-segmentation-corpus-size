import json, os, sys
sys.path.insert(0, "../../toolkit")
from prt import integrity
pkg = "."
py = pkg + "/environment/.venv/bin/python"
corpus = os.path.realpath(pkg + "/../../cache/datasets/goldwater-dpseg/x/br-phono.txt")
n_utt = sys.argv[1] if len(sys.argv) > 1 else "1000"
tag = "" if n_utt == "1000" else f"-n{n_utt}"
for seed in (0, 1, 2):
    r = integrity.run_with_receipt([py, pkg + "/scripts/run_baseline.py", str(seed), "2000", n_utt], pkg + f"/results/baseline/receipt-seed{seed}{tag}.json.gz", cwd=pkg, timeout=900, inputs=(corpus,))
    line = r["stdout"].strip()
    integrity.append_progress(pkg + "/results/baseline/progress.jsonl", json.loads(line) if r["returncode"] == 0 else {"seed": seed, "error": r["stderr"][-500:]})
    print(line or r["stderr"][-500:])
