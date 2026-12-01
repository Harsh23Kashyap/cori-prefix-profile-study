"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SCHEDULER = {"oracle": "predictive", "history": "reactive"}
ARMS = {"full": "cori", "prefix": "cori-prefix"}
SAVED_CASE = "cpd_10000-oracle"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def count(v):
    return f"{int(v):,}"


def points(v):
    return f"{abs(v):.2f}"


def candidates(n_requests, dominant_reuse):
    """The protocol's candidate rule: multiples of the dominant reuse up to half the trace, one length per period count."""
    seen, out, k = set(), [], 1
    while k * dominant_reuse <= n_requests / 2:
        length = k * dominant_reuse
        periods = math.ceil(n_requests / length)
        if periods not in seen:
            seen.add(periods)
            out.append(length)
        k += 1
    return out


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"


def cases(claims):
    shown = set(claims["C16"]["display_values"])
    secondary = load("results/extension-secondary.json")["per_unit"]
    d_pp = {(u["trace"], u["policy"]): u["d_pp"] for u in load("results/extension/analysis.json")["units"]}
    out = []
    for u in secondary:
        unit = next(x for x in load(f"results/extension/units/{u['trace']}.json")["units"] if x["policy"] == u["policy"])
        n = unit["n_requests"]
        d = d_pp[(u["trace"], u["policy"])]
        case = {"id": f"{u['trace']}-{u['policy']}", "trace": u["trace"], "scheduler": SCHEDULER[u["policy"]],
                "n_requests": n, "n_requests_text": count(n), "best_period": u["best_period"], "best_period_text": count(u["best_period"]),
                "d_pp": d, "d_text": points(d), "d_sign": "minus" if d < 0 else "plus", "arms": {}}
        for key, arm in ARMS.items():
            a = u[arm]
            comb = candidates(n, a["dominant_reuse"])
            assert len(comb) == a["num_candidates"], f"{case['id']} {arm}: candidate rule gives {len(comb)}, run has {a['num_candidates']}"
            assert comb[a["trials"] - 1] == a["chosen_period"], f"{case['id']} {arm}: chosen period is not candidate {a['trials']}"
            s = a["slowdown_from_best_pct"]
            case["arms"][key] = {"dominant_reuse": a["dominant_reuse"], "dominant_reuse_text": count(a["dominant_reuse"]),
                                 "num_candidates_text": count(a["num_candidates"]), "trials_text": count(a["trials"]),
                                 "chosen_period": a["chosen_period"], "chosen_period_text": count(a["chosen_period"]),
                                 "slowdown": s, "slowdown_text": points(s), "slowdown_sign": "minus" if s < 0 else "",
                                 "comb": comb}
        texts = [case["n_requests_text"], case["best_period_text"], case["d_text"]]
        texts += [v for arm in case["arms"].values() for k, v in arm.items() if k.endswith("_text")]
        missing = [t for t in texts if t not in shown]
        assert not missing, f"{case['id']}: {missing} not in C16 display_values"
        out.append(case)
    assert any(c["id"] == SAVED_CASE for c in out)
    return out


def primary(claims):
    p = load("results/extension/analysis.json")["primary"]
    row = {"n_traces": p["n_traces"], "mean_pp": p["mean_pp"], "ci90_low_pp": p["ci90_low_pp"], "ci90_high_pp": p["ci90_high_pp"],
           "verdict": p["verdict"], "margin_pp": 5, "mean_text": points(p["mean_pp"]), "low_text": points(p["ci90_low_pp"]),
           "high_text": points(p["ci90_high_pp"]), "margin_text": "5"}
    for k in ("mean_text", "low_text", "high_text", "margin_text"):
        assert row[k] in claims["C1"]["display_values"], f"primary {k} {row[k]} not in C1"
    return row


def build():
    check_validations()
    claims_list = load("claims.json")["claims"]
    claims = {c["id"]: c for c in claims_list}
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims_list]}
    data["labels"] = {c["id"]: c["label"] for c in claims_list}
    data["cases"] = cases(claims)
    data["saved_case"] = SAVED_CASE
    data["primary"] = primary(claims)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
