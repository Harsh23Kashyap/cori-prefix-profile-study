# Feasibility: study-021

Checked 2026-12-01 on an Apple M4 Pro (14 cores), macOS 26.7.3.

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 inside the environment (system Python 3.14.6 runs only the toolkit).
- numpy 2.5.5 and pytest 9.2.0, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 1c84014951335ffbdb77b4a8f6eccfc1e93cc2c1dd4d72b0da38df450ef53713).
- No npm and no release binaries are needed.

## Install commands used

```
cd environment
uv lock -q
uv sync -q --frozen
```

Both finished in 4.2 s from the shared uv wheel cache.

## Inputs (pinned)

GTkernel/cori-sim at commit ca2ef928b3e0706a64527ccf104510d85ec71415, `traces/pin_traces/`. No license, so the traces stay in `private/code/cori-sim/` and only derived numbers leave it.

| Trace | Requests | sha256 |
|---|---|---|
| backprop_10000 | 605,491 | ae15def64a4094a1a73365e0808e4b6190936e7752bdbf609881393eff5d1a78 |
| bfs_128k | 666,043 | 65ecaa5842013cc4ab54eb7cf5eff3f3bc9bf00484610b9aaf96899dbc8dc4ee |
| bptree_100k | 578,931 | 0a4064687dda233cf624b12184d1f40308ac1b02fa61022adf0d171305b7f2a2 |
| cpd_10000 | 921,231 | c97a1adb8d44bf006fdaf3928e37cdee03b044e3b18765de10dd3223b82ddd3d |
| hotspot_256 | 647,149 | b2d174ba750cff89fcb3295335ca55e597a8cd0984c29ee8541936c6865f19e8 |
| kmeans_5000 | 519,614 | 138a7e34930c208b1eaf508c458e7455867c424c785b676361df9ec2a74850d7 |
| lud_512 | 718,910 | 97298740e679f73971ef9a53a9799295790ee0b4533c53b1a566f408878abe18 |
| pennant_leblanc | 523,976 | 0d2b500986acacf6d6a018e7196ef3e219a1f442c9ce446fb380c9c90c00c8ac |
| quicksilver_500 | 1,116,986 | 83238c312e5ecc6691db4e7f32027988cc2107bfc380ca46ff0ab7dff2d2f41d |

## Preflight results

- Python 3 port of the authors' simulator (private, `private/code/cori-sim-py3/`): 3 print statements converted and `from profile import *` changed to `from .profile import *`. It ran on 2 slices of 60,000 requests.
- Reimplementation against that port: 12 of 12 cases identical in fast hits, migrations and runtime; reuse histogram, dominant reuse and candidates identical on 2 of 2 slices (9.7 s including the original's slow LRU scan).
- Package tests: 14 of 14 pass in 0.25 s (`environment/.venv/bin/python -m pytest -q tests`).
- Development baseline, 2 full traces by 2 schedulers: 7.4 s. One trace with the 1,000-request reference grid: 3.7 s (predictive) and 5.5 s (reactive) with 316 period lengths simulated per unit.
- Disk: 48 GB free on the volume; this package uses 198 MB in `private/` and 34 MB in `environment/.venv`.

## Verdict

Feasible on this laptop. The sealed run (6 traces, 2 schedulers, 3 arms plus the reference grid) is estimated at 1 to 3 minutes of CPU from the development timings; that is an estimate, not a measurement on the cohort.
