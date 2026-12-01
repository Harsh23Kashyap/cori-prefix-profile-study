"""Summarise the development slice and run the discriminating-power calculation.

Usage: python3 scripts/dev_power_check.py <dev_dir>
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import open_new  # noqa: E402
from cori_repro import experiment  # noqa: E402

# one-sided 95% t quantiles (90% two-sided interval) by degrees of freedom
T95 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860}
MARGIN = 2.0

dev = sys.argv[1]
units = json.load(open(os.path.join(dev, "units.json")))


def mean(xs):
    return sum(xs) / len(xs)


rows = {}
for u in units:
    a = u["arms"]
    rows[(u["trace"], u["policy"])] = {
        "cori_trials": a["cori"]["trials"],
        "base-left_trials": a["base-left"]["trials_to_reach_cori"],
        "base-right_trials": a["base-right"]["trials_to_reach_cori"],
        "base-random_trials": experiment.random_mean(u, "trials_to_reach_cori"),
        "cori_slowdown": a["cori"]["slowdown_from_best_pct"],
        "base-left_slowdown": a["base-left"]["slowdown_at_cori_trials_pct"],
        "base-right_slowdown": a["base-right"]["slowdown_at_cori_trials_pct"],
        "base-random_slowdown": experiment.random_mean(u, "slowdown_at_cori_trials_pct"),
        "prefix_minus_full_pp": a["cori-prefix"]["slowdown_from_best_pct"] - a["cori"]["slowdown_from_best_pct"],
        "dr_full": a["cori"]["dominant_reuse"], "dr_prefix": a["cori-prefix"]["dominant_reuse"],
        "prefix_trials": a["cori-prefix"]["trials"],
        "unreached": [k for k, v in a.items() if k.startswith("base") and not v["reached"]],
    }
keys = [k for k in next(iter(rows.values())) if k not in ("unreached",)]
means = {k: mean([r[k] for r in rows.values()]) for k in keys}
ordering = {
    "trials_cori_lowest": all(means["cori_trials"] < means[f"{b}_trials"] for b in ("base-left", "base-right", "base-random")),
    "slowdown_cori_lowest": all(means["cori_slowdown"] <= means[f"{b}_slowdown"] for b in ("base-left", "base-right", "base-random")),
    "cori_slowdown_at_most_10pct": means["cori_slowdown"] <= 10.0,
}
d = [r["prefix_minus_full_pp"] for r in rows.values()]
sd = math.sqrt(sum((x - mean(d)) ** 2 for x in d) / (len(d) - 1))
need = next((n for n in range(2, 9) if T95[n - 1] * sd / math.sqrt(n) <= MARGIN), None)
trial_gap = [rows[k]["base-right_trials"] - rows[k]["cori_trials"] for k in rows]
power = {
    "endpoint": "per-unit slowdown difference, prefix-profile Cori minus full-trace Cori, percentage points",
    "dev_values_pp": d, "dev_sd_pp": sd, "equivalence_margin_pp": MARGIN,
    "smallest_n_with_90pct_ci_halfwidth_within_margin": need,
    "halfwidth_at_n_7_pp": T95[6] * sd / math.sqrt(7),
    "dev_trial_gap_base_right_minus_cori": trial_gap,
}
out = {"units": {f"{t}/{p}": r for (t, p), r in rows.items()}, "means": means, "ordering": ordering, "power": power}
with open_new(os.path.join(dev, "summary-and-power.json")) as f:
    json.dump(out, f, indent=1)
print(json.dumps({"means": means, "ordering": ordering, "power": power}, indent=1))
