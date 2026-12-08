"""Accept a seed export only if its hash, claim ids and every value match the site's data.json. Exit 1 otherwise."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REQUIRED_CLAIMS = {"C2", "C8", "C14", "C15", "C16"}


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data.get("data_sha256"):
        problems.append("data.json does not match its own data_sha256")
    if exp.get("data_sha256") != data.get("data_sha256"):
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data.get("package_version"):
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    ids = set(exp.get("claim_ids", []))
    if not REQUIRED_CLAIMS <= ids or not ids <= known:
        problems.append(f"claim ids {sorted(ids)} do not cover {sorted(REQUIRED_CLAIMS)} or name unknown claims")
    if exp.get("kind") != "seed-case":
        problems.append("kind is not seed-case")
    case = exp.get("case") or {}
    saved = next((s for s in data["seeds"] if s["seed"] == case.get("seed")), None)
    if saved is None:
        problems.append(f"seed {case.get('seed')} is not a saved seed")
    elif case != saved:
        problems.append(f"seed {case['seed']} values differ from data.json")
    else:
        for cond in ("S", "L"):
            run = case[cond]
            if abs(float(run["BP"]) - float(run["BR"]) - float(run["gap"])) > 0.016:
                problems.append(f"{cond}: BP minus BR does not equal gap")
        if abs(float(case["L"]["gap"]) - float(case["S"]["gap"]) - float(case["D"])) > 0.016:
            problems.append("D does not equal the large-corpus gap minus the control gap")
    if exp.get("paper") != data.get("paper"):
        problems.append("paper values differ from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"seed {case.get('seed')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
