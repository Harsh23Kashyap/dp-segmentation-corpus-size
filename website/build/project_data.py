"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def two(x):
    return f"{x:.2f}"


def project_summary(summary):
    """Per-seed values rounded to two decimals, the same rounding the claims use."""
    seeds = []
    for row in summary["per_seed"]:
        cond = {}
        for c in ("S", "L"):
            cond[c] = {"gap": two(row[f"{c}_gap"]), "BP": two(row[c]["BP"]), "BR": two(row[c]["BR"]),
                       "multiword": two(row[f"{c}_multiword"]), "F": two(row[c]["F"])}
        seeds.append({"seed": str(row["seed"]), "D": two(row["D"]), **cond})
    n = len(summary["per_seed"])
    return {
        "seeds": seeds,
        "primary": {"mean_D": two(summary["primary"]["mean_D"]), "sd_D": two(summary["primary"]["sd_D"]),
                    "ci95": [two(v) for v in summary["primary"]["ci95"]], "seeds_D_positive": str(summary["primary"]["seeds_D_positive"]),
                    "n": str(n), "mean_S_gap": two(sum(r["S_gap"] for r in summary["per_seed"]) / n),
                    "mean_L_gap": two(summary["fidelity"]["mean_L_gap"])},
        "paper": {"BP": "92.4", "BR": "62.2", "gap": "30.2"},
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_summary(json.load(open(os.path.join(PKG, "results", "main-summary.json")))))
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
