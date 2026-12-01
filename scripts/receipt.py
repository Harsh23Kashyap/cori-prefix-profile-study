"""Run one command and keep a gzip receipt of it: python3 scripts/receipt.py <receipt.json.gz> -- <command ...>"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import run_with_receipt  # noqa: E402

receipt, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
r = run_with_receipt(cmd, receipt, cwd=PKG, timeout=3600)
sys.stdout.write(r["stdout"][-3000:])
sys.stderr.write(r["stderr"][-3000:])
print(f"receipt {receipt}: returncode {r['returncode']}, {r['seconds']} s")
sys.exit(0 if r["returncode"] == 0 else 1)
