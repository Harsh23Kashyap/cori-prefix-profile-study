"""Check a case-comparison export from the site against the built data.json and claims.json.

Usage, from the package folder: python3 website/tools/check_export.py <export.json>
Exit 0 and "PASS export check" when every value and the provenance match; exit 1 otherwise.
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def signed(sign, value):
    return f"-{value}" if sign == "minus" and value != "0.00" else value


def expected(case):
    def arm(a):
        return {"dominant_reuse": a["dominant_reuse_text"], "candidates": a["num_candidates_text"], "trials": a["trials_text"],
                "chosen_period": a["chosen_period_text"], "slowdown_from_best_pct": signed(a["slowdown_sign"], a["slowdown_text"])}
    return {"id": case["id"], "trace": case["trace"], "scheduler": case["scheduler"], "best_period": case["best_period_text"],
            "n_requests": case["n_requests_text"], "difference_points": signed(case["d_sign"], case["d_text"]),
            "full_trace": arm(case["arms"]["full"]), "first_10_percent": arm(case["arms"]["prefix"])}


def main(path):
    export = json.load(open(path))
    data_path = os.path.join(PKG, "website", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(PKG, "website", "public", "data.json")
    data = json.load(open(data_path))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if export.get("schema") != 1 or export.get("kind") != "case-comparison":
        problems.append("not a schema 1 case-comparison export")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the site's data.json")
    ids = export.get("claim_ids", [])
    if not ids or any(i not in claims for i in ids):
        problems.append(f"claim ids {ids} are missing or not in claims.json")
    cases = {c["id"]: c for c in data["cases"]}
    exported = export.get("cases", [])
    if len(exported) != 2 or len({c.get("id") for c in exported}) != 2:
        problems.append("an export holds exactly 2 different cases")
    shown = set(claims["C16"]["display_values"])
    for c in exported:
        src = cases.get(c.get("id"))
        if not src:
            problems.append(f"case {c.get('id')} is not in data.json")
            continue
        if c != expected(src):
            problems.append(f"case {c['id']} differs from data.json")
        values = [c["best_period"], c["n_requests"], c["difference_points"].lstrip("-")]
        values += [v.lstrip("-") for arm in ("full_trace", "first_10_percent") for k, v in c[arm].items()]
        missing = [v for v in values if v not in shown]
        if missing:
            problems.append(f"case {c['id']}: {missing} not in claim C16")
    for p in problems:
        print("FAIL", p)
    print("FAIL export check" if problems else f"PASS export check: {len(exported)} cases, data {export.get('data_sha256', '')[:12]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
