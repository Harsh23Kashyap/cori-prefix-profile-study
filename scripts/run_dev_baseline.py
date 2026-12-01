"""Development-slice baseline (before the seal): 2 of the 9 traces, both schedulers.

Usage: python3 scripts/run_dev_baseline.py <trace_dir> <out_dir>
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import append_progress, open_new  # noqa: E402
from cori_repro import experiment, sim  # noqa: E402

DEV_TRACES = ("backprop_10000", "hotspot_256")

trace_dir, out_dir = sys.argv[1], sys.argv[2]
if os.path.exists(out_dir):
    sys.exit(f"refusing to overwrite {out_dir}")
os.makedirs(out_dir)
progress = os.path.join(out_dir, "progress.jsonl")
units = []
for name in DEV_TRACES:
    ids = sim.load_trace(os.path.join(trace_dir, f"trace_{name}.txt"))
    for policy in ("oracle", "history"):
        t0 = time.time()
        u = experiment.run_unit(ids, policy, progress=lambda r: append_progress(progress, {"trace": name, **r}))
        u["trace"], u["seconds"] = name, round(time.time() - t0, 2)
        units.append(u)
        print(name, policy, "cori trials", u["arms"]["cori"]["trials"], "slowdown", round(u["arms"]["cori"]["slowdown_from_best_pct"], 2), f"{u['seconds']} s", flush=True)
with open_new(os.path.join(out_dir, "units.json")) as f:
    json.dump(units, f, indent=1)
