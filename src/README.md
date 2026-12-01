# src/cori_repro

The simulator, written fresh for this study (the authors' cori-sim has no license and is not used here).

- `sim.py`: the two-tier memory model with periodic page scheduling and its runtime model, written from the paper's Section II.B.
- `tuning.py`: the reuse histogram, the dominant reuse, Cori's candidate periods and the step-function baselines.
- `experiment.py`: one unit (trace and scheduler): the exhaustive step grid, full-trace Cori, prefix-profile Cori and the trial counts.

Tests: `tests/test_cori_repro.py`. Fidelity against a private Python 3 port of the authors' code: 12 of 12 slice cases identical (`results/fidelity-vs-original.json`).
