"""Primary endpoint and mechanism check for the sealed run (PROTOCOL.md, Analysis plan).

Usage: python3 scripts/analyze_extension.py [results/extension]
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import check_seal, open_new  # noqa: E402

MARGIN_PP = 5.0
T95 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860}


def verdict(trace_d):
    n = len(trace_d)
    m = sum(trace_d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in trace_d) / (n - 1))
    half = T95[n - 1] * sd / math.sqrt(n)
    lo, hi = m - half, m + half
    if lo > MARGIN_PP:
        v = "prefix worse"
    elif hi < 0:
        v = "prefix better"
    elif lo > -MARGIN_PP and hi < MARGIN_PP:
        v = "tie"
    elif hi < MARGIN_PP:
        v = "non-inferior"
    else:
        v = "inconclusive"
    return {"n_traces": n, "mean_pp": m, "sd_pp": sd, "ci90_low_pp": lo, "ci90_high_pp": hi, "verdict": v}


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2.0
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else float("nan")


def main(out_dir):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        print("no seal at results/freeze.json")
        return 2
    problems = check_seal(PKG)
    if problems:
        print("seal broken:", problems)
        return 2
    run = json.load(open(os.path.join(out_dir, "run.json")))
    trace_d, units, no_prefix = [], [], []
    for name in run["completed"]:
        rec = json.load(open(os.path.join(out_dir, "units", f"{name}.json")))
        if any(u.get("prefix_error") for u in rec["units"]):
            no_prefix.append(name)
            continue
        ds = []
        for u in rec["units"]:
            full, pre = u["arms"]["cori"], u["arms"]["cori-prefix"]
            d = pre["slowdown_from_best_pct"] - full["slowdown_from_best_pct"]
            ds.append(d)
            units.append({"trace": name, "policy": u["policy"], "d_pp": d,
                          "discordant": (full["slowdown_from_best_pct"] <= 2.0) != (pre["slowdown_from_best_pct"] <= 2.0),
                          "dr_ratio_prefix_over_full": pre["dominant_reuse"] / full["dominant_reuse"],
                          "trials_full": full["trials"], "trials_prefix": pre["trials"]})
        trace_d.append(sum(ds) / len(ds))
    if not run["complete"]:
        primary = {"verdict": "inconclusive", "reason": f"{len(run['completed'])} of {len(run['cohort'])} cohort traces completed"}
    elif len(no_prefix) >= 2:
        primary = {"verdict": "prefix worse", "reason": f"prefix profile gave no recommendation on {len(no_prefix)} traces"}
    elif len(trace_d) >= 2:
        primary = verdict(trace_d)
    else:
        primary = {"verdict": "inconclusive", "reason": "fewer than 2 traces with both arms"}
    primary["traces_without_prefix_recommendation"] = no_prefix
    n_disc = sum(u["discordant"] for u in units)
    primary["discordant_units"] = n_disc
    primary["discordant_interpreted"] = n_disc >= 2
    dr = [u["dr_ratio_prefix_over_full"] for u in units]
    trial_ratio = [u["trials_prefix"] / u["trials_full"] for u in units]
    if len(units) < 3:
        mechanism = {"passes": False, "reason": f"{len(units)} units with both arms"}
    else:
        mechanism = {
            "units_with_lower_prefix_dr": sum(r < 1 for r in dr), "units": len(dr),
            "spearman_trial_ratio_vs_inverse_dr_ratio": spearman(trial_ratio, [1 / r for r in dr]),
        }
        mechanism["passes"] = mechanism["units_with_lower_prefix_dr"] > len(dr) / 2 and mechanism["spearman_trial_ratio_vs_inverse_dr_ratio"] > 0
    out = {"primary": primary, "mechanism_check": mechanism, "units": units, "complete": run["complete"]}
    with open_new(os.path.join(out_dir, "analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"primary": primary, "mechanism_check": mechanism}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")))
