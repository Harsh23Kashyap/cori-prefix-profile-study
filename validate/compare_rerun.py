"""Compare the clean rerun folder with the sealed run folder under the PROTOCOL.md rerun rule (exact).

Usage, from the package folder:
  python3 validate/compare_rerun.py [first_dir] [rerun_dir] [out_json]
"""
import glob
import gzip
import hashlib
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMING = {"seconds"}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in TIMING:
                continue
            if k not in a or k not in b:
                out.append(f"{path}.{k}: present in only one run")
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out)
    elif a != b or type(a) is not type(b):
        out.append(f"{path}: {a!r} vs {b!r}")


def receipt(path, run_dir):
    r = json.loads(gzip.open(path).read())
    # Receipts keep the absolute run folder from the machine that ran them; mask it wherever the package now lives.
    recorded = re.compile(r"\S*/results/" + re.escape(os.path.basename(run_dir.rstrip("/"))) + r"(?=/|$)")
    r["cmd"] = [recorded.sub("<run_dir>", c.replace(run_dir, "<run_dir>")) for c in r["cmd"]]
    return r


def main(argv):
    first = os.path.abspath(argv[0] if argv else os.path.join(PKG, "results", "extension"))
    second = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(PKG, "results", "extension-rerun"))
    out = os.path.abspath(argv[2] if len(argv) > 2 else os.path.join(PKG, "results", "rerun.json"))
    differences, compared, byte_identical = [], [], []
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(first, "units", "*.json")))
    if names != sorted(os.path.basename(p) for p in glob.glob(os.path.join(second, "units", "*.json"))):
        differences.append("units/: different file sets")
    for rel in ["run.json", "analysis.json"] + [f"units/{n}" for n in names]:
        a, b = os.path.join(first, rel), os.path.join(second, rel)
        diff(json.load(open(a)), json.load(open(b)), rel, differences)
        compared.append(rel)
        if sha256(a) == sha256(b):
            byte_identical.append(rel)
    pa = [json.loads(x) for x in open(os.path.join(first, "progress.jsonl")) if x.strip()]
    pb = [json.loads(x) for x in open(os.path.join(second, "progress.jsonl")) if x.strip()]
    diff(pa, pb, "progress.jsonl", differences)
    compared.append("progress.jsonl (trace, ok, returncode)")
    for n in names:
        rel = f"receipts/{n}.gz"
        diff(receipt(os.path.join(first, rel), first), receipt(os.path.join(second, rel), second), rel, differences)
    compared.append("receipts/*.json.gz (cmd with the run folder masked, cwd, returncode, timed_out, stdout, stderr, input_sha256)")
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    traces = os.path.join(PKG, "private", "code", "cori-sim", "traces", "pin_traces")
    toolkit = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
    nopyc = os.path.join(PKG, "private", "no-pycache-rerun")
    record = {
        "label": "clean rerun",
        "environment": ("the locked environment/.venv (Python 3.12.13, numpy 2.5.5, uv.lock sha256 "
                        f"{sha256(os.path.join(PKG, 'environment', 'uv.lock'))}), not rebuilt; PYTHONDONTWRITEBYTECODE=1 and "
                        "PYTHONPYCACHEPREFIX set to a folder that does not exist, so no __pycache__ file was read or written"),
        "commands": [
            f"cd {toolkit} && PYTHONDONTWRITEBYTECODE=1 "
            f"PYTHONPYCACHEPREFIX={nopyc} "
            f"python3 -m prt heavy -- {py} {os.path.join(PKG, 'scripts', 'run_extension.py')} {traces} {second}",
            f"cd {PKG} && PYTHONDONTWRITEBYTECODE=1 "
            f"PYTHONPYCACHEPREFIX={nopyc} "
            "environment/.venv/bin/python scripts/analyze_extension.py results/extension-rerun",
            f"cd {PKG} && python3 validate/compare_rerun.py",
        ],
        "first_run": os.path.relpath(first, PKG), "rerun": os.path.relpath(second, PKG),
        "methods_rerun": ["cori (control)", "cori-prefix (treatment)", "base-right", "base-left", "base-random seeds 0 to 9"],
        "units_compared": 2 * len(names),
        "compared": compared, "byte_identical": byte_identical,
        "excluded_fields": ["seconds in progress.jsonl and receipts (timings)", "the run folder path inside receipt cmd"],
        "tolerances": {"all unit fields, runtimes included": "exact (PROTOCOL.md, Rerun tolerance: deterministic)",
                       "primary mean": "0.1 points only for a different numpy build; not used, the build is the same"},
        "matched": not differences, "differences": differences,
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    print(f"matched={record['matched']}; {len(compared)} comparisons; {len(byte_identical)} of {2 + len(names)} JSON files byte identical; "
          f"{len(differences)} differences")
    for d in differences[:20]:
        print("DIFF", d)
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
