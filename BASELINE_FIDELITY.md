# Baseline fidelity: study-021

Reported, Ours and Tolerance were written at 13:28 on 2026-12-01, before the development-slice baseline ran. Verdict was added after it ran.

## Reported

Doudali, Zahka and Gavrilovska, arXiv 2101.07200v1, Section V.B, Fig. 5a and Fig. 5b (simulation, 9 Pin traces, DRAM:PMEM capacity 20%:80%, platform Fast:NearSlow).

- Fig. 5a, trials to the best period: Cori averages 5 trials across both schedulers and 2 with the predictive scheduler; the step baselines average 25. By bar: base-random about 30, base-left about 25, base-right about 26.
- Fig. 5a printed Cori labels, predictive scheduler: backprop 1, hotspot 3. Reactive scheduler: backprop 3, hotspot 5.
- Fig. 5b, slowdown from the best when each baseline gets Cori's trial count, averaged over schedulers (by bar): Cori about 5%, base-random about 8%, base-left about 14%, base-right about 24%. Fig. 1 and the text give Cori's average as 3% from the best.
- The authors release code and traces but no outputs, logs or checkpoints, so no released output can be replayed.

## Ours

- Simulator: a fresh numpy reimplementation in `src/cori_repro/` (the original repository has no license). Before this baseline it was checked against a private Python 3 port of the authors' simulator on the first 60,000 requests of 2 traces, 3 period lengths and 2 schedulers: 12 of 12 cases gave identical fast hits, migrations and runtime, and the reuse histogram, dominant reuse and candidate list matched on 2 of 2 slices (`results/fidelity-vs-original.json`, receipt `results/receipts/fidelity-vs-original.json.gz`).
- Development slice: backprop and hotspot, full traces (605,491 and 647,149 requests), predictive ('oracle') and reactive ('history') schedulers: 4 units. The other 7 traces are not opened by this baseline.
- Settings the paper does not state, fixed by me:
  - Baseline step: timestep = 10,000 requests, so Equation 3 gives 10,000, 20,000, ... up to half the trace.
  - Best period: the lowest simulated runtime over the step grid and every Cori candidate for that trace and scheduler.
  - Cori's trial count: the position of the lowest-runtime candidate in Cori's own order (short to long), as if the tuner stopped at its best. The paper leaves the stopping rule open.
  - A baseline's trial count: the first trial, in its own order, whose runtime is within 1% of Cori's best runtime; if it never gets there, the full grid length, flagged as not reached.
  - base-random: mean over 10 seeded shuffles (seeds 0 to 9).
  - Fig. 5b analogue: for each method, the best runtime among its first T trials, where T is Cori's trial count for that unit.

## Tolerance

Stated before running. The baseline reproduces the paper's ordering if all three hold on the 4 development units:

1. Mean Cori trials is lower than the mean trials of each of base-left, base-right and base-random.
2. Mean slowdown at Cori's trial count is lowest for Cori among the 4 methods.
3. Cori's mean slowdown from the best is at most 10% (the paper reports 3% to 5%).

Absolute trial counts are not expected to match, because they depend on the unstated timestep and stopping rule. A miss on 1 or 2 is a discrepancy to report, not something to tune away.

## Verdict

Added at 13:33 after the run (actual local execution, 7.4 s, receipt `results/receipts/dev-baseline.json.gz`, outputs in `results/dev-baseline/`). Within tolerance on all 3 conditions, with two caveats that limit what the ordering means.

| Mean over 4 units | Cori | base-right | base-random (10 seeds) | base-left |
|---|---|---|---|---|
| Trials | 3.75 | 18.5 | 23.05 | 28.0 |
| Slowdown at Cori's trial count | 2.69% | 9.40% | 14.66% | 30.62% |

1. Trials: Cori is lowest on the mean. Cori's predictive counts match the paper's printed labels on 2 of 2 units (backprop 1, hotspot 3). Reactive counts do not: backprop 8 (paper 3), hotspot 3 (paper 5).
2. Slowdown at Cori's trial count: Cori is lowest on the mean. The order among the baselines differs from the paper's bars, where base-right is worst; here base-left is worst.
3. Cori's mean slowdown from the best is 2.69%, inside the 10% bound. The paper reports 3% to 5%.

Caveats:
- On the 2 predictive units, no step baseline came within 1% of Cori's best on the 10,000-request grid, so their trial counts (30 and 32) are the full grid length and only lower bounds. On backprop the best period is 7,000 requests, below the first grid point. These 2 units carry most of the baselines' mean trial counts.
- On the 2 reactive units alone, Cori averages 5.5 trials and base-right 6.0, and base-right beats Cori on backprop (7 against 8). The large gap in the table comes from the predictive scheduler.
- Cori's worst unit is predictive backprop at 8.51% from the best: its dominant reuse of 9,003 requests makes every candidate a multiple of 9,003, which skips the best period of 7,000.

Decision: the reproduction of the ordering is accepted for the development slice, labelled actual local execution on 2 of 9 traces, with the caveats above. The timestep stays at 10,000 for the sealed run; the grid-length lower bound is reported as a secondary measure and not hidden.
