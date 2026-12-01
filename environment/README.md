# Environment: study-021

Python 3.12 with numpy 2.5.5 and pytest 9.2.0, locked in `uv.lock`.

On a fresh machine with uv installed:

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`--frozen` installs exactly what `uv.lock` lists and fails instead of re-resolving.

The scripts import the toolkit from `../../toolkit` relative to the package folder (the `prt` module: seals, receipts, write-once outputs). Keep that layout or set `PYTHONPATH` to the toolkit folder.

Data: the 9 Pin traces from https://github.com/GTkernel/cori-sim at commit ca2ef928b3e0706a64527ccf104510d85ec71415, folder `traces/pin_traces/`. The repository has no license, so the traces are not redistributed here. Clone it yourself and pass that folder to the scripts; FEASIBILITY.md lists the sha256 of every trace.
