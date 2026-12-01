"""Sealed evaluation run (PROTOCOL.md). Refuses to start if the seal is broken or the output folder exists.

Usage, from the package folder:
  python3 scripts/run_extension.py <trace_dir> [results/extension]
One gzip receipt per trace in <out>/receipts/, progress in <out>/progress.jsonl, one JSON per trace in <out>/units/.
"""
import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt, sha256_file  # noqa: E402

COHORT = ("bfs_128k", "bptree_100k", "cpd_10000", "kmeans_5000", "lud_512", "pennant_leblanc")
RESERVE = ("quicksilver_500",)
REFERENCE_STEP = 1000


def preflight(pkg, out_dir):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    problems = check_seal(pkg)
    if os.path.exists(out_dir):
        problems.append(f"refusing to overwrite {out_dir}")
    return problems


def run_one(trace_path, out_json):
    from cori_repro import experiment, sim
    ids = sim.load_trace(trace_path)
    units = [experiment.run_unit(ids, policy, reference_step=REFERENCE_STEP) for policy in ("oracle", "history")]
    with open_new(out_json) as f:
        json.dump({"trace_sha256": sha256_file(trace_path), "units": units}, f, indent=1)


def main(argv):
    if argv[:1] == ["--one"]:
        run_one(argv[1], argv[2])
        return 0
    trace_dir = argv[0]
    out_dir = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(PKG, "results", "extension"))
    problems = preflight(PKG, out_dir)
    if problems:
        print("not starting:", *problems, sep="\n  ")
        return 2
    os.makedirs(os.path.join(out_dir, "units"))
    os.makedirs(os.path.join(out_dir, "receipts"))
    progress = os.path.join(out_dir, "progress.jsonl")
    queue, reserve, done = list(COHORT), list(RESERVE), []
    while queue and len(done) < len(COHORT):
        name = queue.pop(0)
        path = os.path.join(trace_dir, f"trace_{name}.txt")
        out_json = os.path.join(out_dir, "units", f"{name}.json")
        r = run_with_receipt([sys.executable, os.path.abspath(__file__), "--one", path, out_json],
                             os.path.join(out_dir, "receipts", f"{name}.json.gz"), cwd=PKG, timeout=1800, inputs=(path,))
        ok = r["returncode"] == 0 and os.path.exists(out_json)
        append_progress(progress, {"trace": name, "ok": ok, "returncode": r["returncode"], "seconds": r["seconds"]})
        if ok:
            done.append(name)
        elif reserve:
            queue.append(reserve.pop(0))
    with open_new(os.path.join(out_dir, "run.json")) as f:
        json.dump({"cohort": list(COHORT), "completed": done, "complete": len(done) == len(COHORT)}, f, indent=1)
    return 0 if len(done) == len(COHORT) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
