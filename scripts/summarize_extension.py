"""Secondary measures (PROTOCOL.md, Secondary measures) from the sealed run's unit files.

Descriptive only, written after the run and not sealed. Where a step baseline never reaches full-trace
Cori's best, the unit file records the length of its order, so means that include it are lower bounds.

Usage, from the package folder: python3 scripts/summarize_extension.py [results/extension] [results/extension-secondary.json]
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import open_new  # noqa: E402

BUCKET = 1000
ARM_KEYS = ("trials", "num_candidates", "dominant_reuse", "chosen_period", "slowdown_from_best_pct", "page_pairs_moved_pct")
STEP_KEYS = ("trials_to_reach_cori", "reached", "slowdown_at_cori_trials_pct")


def mean(v):
    return sum(v) / len(v)


def unit_row(name, u):
    arms = u["arms"]
    rand = [v for k, v in arms.items() if k.startswith("base-random-")]
    row = {"trace": name, "policy": u["policy"], "best_period": u["best_period"]}
    for arm in ("cori", "cori-prefix"):
        row[arm] = {k: arms[arm][k] for k in ARM_KEYS}
    for arm in ("base-right", "base-left"):
        row[arm] = {k: arms[arm][k] for k in STEP_KEYS}
    row["base-random"] = {
        "trials_to_reach_cori": mean([v["trials_to_reach_cori"] for v in rand]),
        "seeds_not_reached": sum(not v["reached"] for v in rand), "seeds": len(rand),
        "slowdown_at_cori_trials_pct": mean([v["slowdown_at_cori_trials_pct"] for v in rand]),
    }
    return row


def trials_of(row, method):
    return row[method]["trials"] if method.startswith("cori") else row[method]["trials_to_reach_cori"]


def main(run_dir, out_path):
    run = json.load(open(os.path.join(run_dir, "run.json")))
    rows = []
    for name in run["completed"]:
        rec = json.load(open(os.path.join(run_dir, "units", f"{name}.json")))
        rows += [unit_row(name, u) for u in rec["units"] if not u.get("prefix_error")]
    methods = ("cori", "cori-prefix", "base-right", "base-left", "base-random")
    by_policy = {}
    for policy in ("oracle", "history"):
        sel = [r for r in rows if r["policy"] == policy]
        by_policy[policy] = {"units": len(sel), "mean_trials": {m: mean([trials_of(r, m) for r in sel]) for m in methods}}
    summary = {
        "units": len(rows),
        "mean_trials": {m: mean([trials_of(r, m) for r in rows]) for m in methods},
        "mean_trials_by_policy": by_policy,
        "prefix_trials_vs_full": {
            "more": sum(r["cori-prefix"]["trials"] > r["cori"]["trials"] for r in rows),
            "equal": sum(r["cori-prefix"]["trials"] == r["cori"]["trials"] for r in rows),
            "fewer": sum(r["cori-prefix"]["trials"] < r["cori"]["trials"] for r in rows),
        },
        "mean_slowdown_from_best_pct": {m: mean([r[m]["slowdown_from_best_pct"] for r in rows]) for m in ("cori", "cori-prefix")},
        "mean_slowdown_at_cori_trials_pct": {m: mean([r[m]["slowdown_at_cori_trials_pct"] for r in rows])
                                             for m in ("base-right", "base-left", "base-random")},
        "mean_page_pairs_moved_pct": {m: mean([r[m]["page_pairs_moved_pct"] for r in rows]) for m in ("cori", "cori-prefix")},
        "step_baseline_never_reached": {
            "base-right": [f"{r['trace']}/{r['policy']}" for r in rows if not r["base-right"]["reached"]],
            "base-left": [f"{r['trace']}/{r['policy']}" for r in rows if not r["base-left"]["reached"]],
            "base-random_seed_runs": sum(r["base-random"]["seeds_not_reached"] for r in rows),
            "base-random_seed_runs_total": sum(r["base-random"]["seeds"] for r in rows),
        },
        "negative_slowdown_from_best": [
            {"unit": f"{r['trace']}/{r['policy']}", "arm": m, "chosen_period": r[m]["chosen_period"],
             "pct": r[m]["slowdown_from_best_pct"]}
            for r in rows for m in ("cori", "cori-prefix") if r[m]["slowdown_from_best_pct"] < 0
        ],
        "prefix_dominant_reuse_at_bucket_width": [f"{r['trace']}/{r['policy']}" for r in rows
                                                  if r["cori-prefix"]["dominant_reuse"] <= BUCKET],
        "per_unit": rows,
    }
    with open_new(out_path) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "per_unit"}, indent=1))
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    run_dir = args[0] if args else os.path.join(PKG, "results", "extension")
    out = args[1] if len(args) > 1 else os.path.join(PKG, "results", "extension-secondary.json")
    sys.exit(main(run_dir, out))
