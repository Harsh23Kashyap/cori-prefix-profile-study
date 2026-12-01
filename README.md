# Cori tuned from a 10% reuse profile

An independent simulation study of Cori ("Tuning the Frequency of Periodic Data Movements over Hybrid Memory Systems", arXiv 2101.07200v1; published at IPDPS 2021 as "Cori: Dancing to the Right Beat of Periodic Data Movements over Hybrid Memory Systems"). Cori picks the period of data movement between fast and slow memory from a reuse histogram of the whole memory trace. This study asks whether a histogram of the first 10% of the requests is enough.

## Question

With the trace's first 10% of requests as the profile, does Cori end within 5 points of full-trace Cori's slowdown from the best period? The test was sealed in `PROTOCOL.md` before the run (`results/freeze.json`).

## Finding

- Tie, as the sealed protocol defines it. Over 6 traces, the prefix arm's slowdown from the reference best was 2.16 points lower than full-trace Cori's on average (SD 3.32). The 90% t interval runs from minus 4.89 to plus 0.57 points, inside the margin of minus 5 to plus 5. The lower bound sits 0.11 points inside the margin.
- 2 of 12 trace and scheduler units carry the negative mean, both with the predictive scheduler: cpd_10000 (minus 14.79 points) and pennant_leblanc (minus 10.31 points). The other 10 units differ by at most 0.85 points.
- Control: full-trace Cori, same simulator, schedulers, candidate rule and reference grid. Over 12 units it ended a mean 2.77% above the reference best, the prefix arm 0.60%. The prefix needed more trials, a mean of 10.67 against 7.83.

Full results, failures and limits: `FINDINGS.md`. Every claim with its label and evidence: `CLAIMS.md` and `claims.json`.

## What was reproduced, extended and measured

- Reproduced: a simulator written fresh in `src/cori_repro/` matched a Python 3 port of the authors' simulator in 12 of 12 slice cases. On a 2-trace development slice (4 units) the paper's ordering held: mean trials Cori 3.75 against base-right 18.5, base-random 23.05 and base-left 28.0 (`BASELINE_FIDELITY.md`).
- Extended: the prefix profile, run on 6 held-out traces with the reactive and predictive schedulers (12 units), at a 20% fast-memory capacity split on the Fast:NearSlow platform.
- Measured: slowdown from the best period on an arm-independent 1,000-request reference grid, trials, pages moved and the dominant reuse of each histogram.

## The site

`website/` is a static page with the question, the primary result, the control, one chart of the 12 paired differences and a case bench: pick any of the 12 units, see both arms' candidate periods against the reference best, compare two units and export the comparison with its provenance.

## Install and run

The Pin traces come from https://github.com/GTkernel/cori-sim at commit ca2ef928b3e0706a64527ccf104510d85ec71415, folder `traces/pin_traces/`. That repository has no license, so the traces are not included here. Clone it yourself; `FEASIBILITY.md` lists the sha256 of every trace.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 validate/validate_extension.py results/extension /tmp/validation.json
python3 validate/compare_rerun.py results/extension results/extension-rerun /tmp/rerun.json
```

Expected: `14 passed`; `200 of 200 checks ok; 13 of 13 corruptions rejected; passed=True`; `matched=True` with 0 differences.

A fresh run into a new folder (the runner refuses to overwrite a folder):

```
environment/.venv/bin/python scripts/run_extension.py <cori-sim>/traces/pin_traces results/extension-new
environment/.venv/bin/python scripts/analyze_extension.py results/extension-new
python3 validate/compare_rerun.py results/extension results/extension-new /tmp/rerun-new.json
```

The run and analysis scripts check the seal and write receipts through the `prt` module, which they import from `../../toolkit` relative to this folder; set `PYTHONPATH` to its folder if it sits elsewhere. The validator and the rerun comparison use the Python standard library only.

Site, from `website/`:

```
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the path the site is served under (default `./`).

## Evidence labels

- "actual local execution": the sealed extension ran on this machine, 6 of 6 cohort traces, exit 0.
- "separately implemented local validation": `validate/validate_extension.py`, written from the raw outputs and the protocol without importing the simulator.
- "clean rerun": the sealed runner into a second folder in the same locked environment; 8 of 8 JSON files byte identical.
- "locally QA checked": the site passed 40 of 40 local checks (`qa/qa-report.json`).

## Limits

- Simulation only, on 6 of the paper's 9 traces, one capacity split, one platform and one prefix length (10%).
- The tie is narrow and the negative mean rests on 2 of 12 units.
- On 4 of 12 units the prefix dominant reuse equals the 1,000-request bucket width, so the prefix candidates land on the reference grid itself.
- With the reactive scheduler, base-right reached full-trace Cori's best in fewer trials than Cori (7.17 against 13.67 over 6 units). The two counts are defined differently here and the 10,000-request baseline step is this study's choice, so this is a difference in setup, not a test of the paper.
- The rerun used the same locked environment, not a new build. No hardware validation was run.

## Licenses and credits

Our code and text: MIT (`LICENSE`). Data, the paper and dependencies: `DATA_AND_LICENSES.md`. Credits: `THIRD_PARTY_NOTICES.md`.

## Assistance and affiliation

Built by Harsh Kashyap. Every number comes from the recorded runs in `results/`.

An independent study of the Cori paper (arXiv 2101.07200v1); not affiliated with or endorsed by its authors.
