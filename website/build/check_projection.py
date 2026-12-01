"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
POLICY = {"predictive": "oracle", "reactive": "history"}
ARMS = {"full": "cori", "prefix": "cori-prefix"}


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, claims.json has {len(claims)}")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"] or data["labels"][c["id"]] != src["label"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    secondary = {(u["trace"], u["policy"]): u for u in load("results/extension-secondary.json")["per_unit"]}
    d_pp = {(u["trace"], u["policy"]): u["d_pp"] for u in load("results/extension/analysis.json")["units"]}
    if len(data["cases"]) != len(secondary):
        problems.append(f"{len(data['cases'])} cases projected, the run has {len(secondary)} units")
    for case in data["cases"]:
        key = (case["trace"], POLICY[case["scheduler"]])
        unit = next(x for x in load(f"results/extension/units/{case['trace']}.json")["units"] if x["policy"] == key[1])
        src = secondary[key]
        if case["n_requests"] != unit["n_requests"] or case["best_period"] != src["best_period"] or case["best_period"] != unit["best_period"]:
            problems.append(f"{case['id']}: trace length or best period differs")
        if case["d_pp"] != d_pp[key] or abs(case["d_pp"] - (src["cori-prefix"]["slowdown_from_best_pct"] - src["cori"]["slowdown_from_best_pct"])) > 1e-9:
            problems.append(f"{case['id']}: difference differs")
        for arm_key, arm in ARMS.items():
            got, want = case["arms"][arm_key], src[arm]
            for field in ("dominant_reuse", "chosen_period"):
                if got[field] != want[field] or got[field] != unit["arms"][arm][field]:
                    problems.append(f"{case['id']} {arm}: {field} differs")
            if got["slowdown"] != want["slowdown_from_best_pct"]:
                problems.append(f"{case['id']} {arm}: slowdown differs")
            if int(got["trials_text"]) != want["trials"] or int(got["num_candidates_text"].replace(",", "")) != want["num_candidates"]:
                problems.append(f"{case['id']} {arm}: trials or candidate count differs")
            if len(got["comb"]) != want["num_candidates"] or got["comb"][want["trials"] - 1] != want["chosen_period"]:
                problems.append(f"{case['id']} {arm}: comb does not match the candidate count or chosen period")
    p, src = data["primary"], load("results/extension/analysis.json")["primary"]
    for field in ("n_traces", "mean_pp", "ci90_low_pp", "ci90_high_pp", "verdict"):
        if p[field] != src[field]:
            problems.append(f"primary {field} differs")
    for p_ in problems:
        print("FAIL", p_)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
