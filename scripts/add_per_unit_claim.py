"""Add claim C16, the per-unit table the site's case bench shows, to claims.json and CLAIMS.md.

Values come from the validated run: results/extension-secondary.json (per_unit), results/extension/analysis.json
(units, d_pp) and results/extension/units/*.json (n_requests). Running it again replaces C16.
"""
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLAIM_ID = "C16"
TEXT = ("Per-unit results for the 12 units (6 traces, each with the predictive and the reactive scheduler): the trace length "
        "in requests, the reference best period on the 1,000-request grid, and for full-trace Cori and the prefix arm the "
        "dominant reuse, number of candidates, trials, chosen period and slowdown from the reference best, with the prefix "
        "minus full-trace difference in points.")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def count(v):
    return f"{int(v):,}"


def points(v):
    return f"{abs(v):.2f}"


def unit_rows():
    secondary = load("results/extension-secondary.json")["per_unit"]
    d_pp = {(u["trace"], u["policy"]): u["d_pp"] for u in load("results/extension/analysis.json")["units"]}
    rows = []
    for u in secondary:
        n = next(x["n_requests"] for x in load(f"results/extension/units/{u['trace']}.json")["units"] if x["policy"] == u["policy"])
        rows.append({"trace": u["trace"], "policy": u["policy"], "n_requests": n, "best_period": u["best_period"],
                     "cori": u["cori"], "cori-prefix": u["cori-prefix"], "d_pp": d_pp[(u["trace"], u["policy"])]})
    return rows


def display_values(rows):
    values = ["12", "6", "1,000", "1000"]
    for r in rows:
        values += [count(r["n_requests"]), count(r["best_period"]), points(r["d_pp"])]
        for arm in ("cori", "cori-prefix"):
            a = r[arm]
            values += [count(a["dominant_reuse"]), count(a["num_candidates"]), count(a["trials"]), count(a["chosen_period"]),
                       points(a["slowdown_from_best_pct"])]
    plain = [v.replace(",", "") for v in values if "," in v]
    return sorted(set(values + plain), key=lambda v: (float(v.replace(",", "")), v))


def main():
    rows = unit_rows()
    assert len(rows) == 12, len(rows)
    evidence = ["results/extension-secondary.json#/per_unit", "results/extension/analysis.json#/units",
                "results/extension-validation.json#/checks"] + [f"results/extension/units/{t}.json" for t in sorted({r['trace'] for r in rows})]
    claim = {"id": CLAIM_ID, "text": TEXT, "label": "separately implemented local validation", "evidence": evidence,
             "display_values": display_values(rows)}
    path = os.path.join(PKG, "claims.json")
    data = load("claims.json")
    data["claims"] = [c for c in data["claims"] if c["id"] != CLAIM_ID] + [claim]
    with open(path, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    md_path = os.path.join(PKG, "CLAIMS.md")
    md = open(md_path).read()
    md = md.split(f"\n## {CLAIM_ID}\n")[0].rstrip("\n") + "\n"
    md += (f"\n## {CLAIM_ID}\n\n{TEXT}\n\n- Label: {claim['label']}\n- Evidence: " + ", ".join(f"`{e}`" for e in evidence)
           + "\n- Display values: " + ", ".join(claim["display_values"]) + "\n")
    with open(md_path, "w") as f:
        f.write(md)
    print(f"{CLAIM_ID}: {len(claim['display_values'])} display values from {len(rows)} units")


if __name__ == "__main__":
    main()
