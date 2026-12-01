# Protocol: study-021, prefix-profile Cori

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal`, which hashes this file, the runner, the analysis script, the source modules, the tests and the lockfile into `results/freeze.json`. Nothing in the evaluation cohort has been simulated.

## Question

Cori builds its reuse histogram from the full memory trace. If it sees only the first 10% of the requests, does it still land as close to the best period length, and what does it cost in tuning trials?

## Hypothesis

A 10% prefix lowers the dominant reuse (it cannot hold long reuses), which gives a finer candidate grid. Prediction: slowdown from the best ties with full-trace Cori within plus or minus 5 percentage points, while trials rise. Development slice, 2 traces by 2 schedulers: mean difference minus 1.54 points; dominant reuse 1,000 against 9,003 (backprop) and 6,233 against 8,384 (hotspot); mean trials 13.0 against 3.75.

## Data

The authors' 9 Intel Pin traces, GTkernel/cori-sim commit ca2ef928b3e0706a64527ccf104510d85ec71415, `traces/pin_traces/`, sha256 per file in FEASIBILITY.md. No license: used locally, never redistributed. The runner records each trace's sha256 next to its results.

## Evaluation cohort

- Rule, fixed now: the 7 traces not opened during development, in alphabetical order, first 6 used: bfs_128k, bptree_100k, cpd_10000, kmeans_5000, lud_512, pennant_leblanc. Both schedulers per trace: 12 units in 6 clusters.
- Why 6: it is the smallest cohort whose minimum detectable effect fits inside the 5-point margin (Analysis plan).
- Reserve: quicksilver_500, run only if a cohort trace fails (Failure handling).
- Development slice, used before the seal: backprop_10000 and hotspot_256 (results/exposure-ledger.md). They are not in the cohort.

## Methods

- Simulator: `src/cori_repro/sim.py`, a fresh reimplementation of the paper's model (capacity 20%:80%, latency 1:3, bandwidth 1:0.37, 3 us per period, 1 us per migration, counts binned by 20). It matched the authors' simulator in 12 of 12 slice cases.
- Schedulers: predictive (next period's counts, 'oracle') and reactive (last period's counts, 'history').
- Full-trace Cori (control): reuse histogram over all requests in 1,000-request buckets, dominant reuse with the released code's weights, candidates at multiples of it up to half the trace, one length per distinct period count, tried short to long.
- Prefix Cori (treatment): the same, except the histogram uses only the first int(0.10 n) requests. Candidates still run on the full trace.
- Trial count: position of the lowest-runtime candidate in the arm's own order.
- Reference best: the lowest runtime on the fixed grid of 1,000, 2,000, ... requests up to half the trace. Neither arm can change it.
- Step baselines (secondary): timestep 10,000 requests, base-right (short first), base-left (long first), base-random (seeds 0 to 9).
- Run: `scripts/run_extension.py <trace_dir>`, then `scripts/analyze_extension.py`. Both check the seal first; both refuse to overwrite.

## Control

Full-trace Cori with the same simulator, schedulers, candidate rule, trial rule and reference grid. It sees strictly more information than the treatment, so it is the strongest equally configured comparison.

## Primary endpoint

Per trace, the mean over the 2 schedulers of (prefix slowdown from the reference best) minus (full-trace slowdown from the reference best), in percentage points. Target for "tie": the 90% interval of the cohort mean lies inside minus 5 to plus 5.

## Analysis plan

- Independent unit: the trace. The 2 schedulers share a trace, so they are averaged into one value per trace (clustering).
- Method: mean and two-sided 90% t interval over the 6 trace values (5 degrees of freedom), in `scripts/analyze_extension.py`.
- Verdicts: prefix worse if the lower bound is above 5; prefix better if the upper bound is below 0; tie if the interval is inside minus 5 to plus 5; non-inferior if the upper bound is below 5 but the lower bound is at or below minus 5; inconclusive otherwise.
- Equivalence margin: 5 points. It is smaller than the 6.71-point development gap between Cori (2.69%) and the best step baseline (base-right, 9.40%) at Cori's trial count, so a prefix result inside the margin would still beat that baseline on those numbers.
- Discriminating-power check, done on the development slice before the seal: the first design (unit-level, margin 2 points) could not resolve the endpoint. The unit-level SD was 5.01 points, the 90% half-width at 7 traces 3.68 points, and no cohort of up to 8 traces fits in 2 points (`results/dev-baseline/summary-and-power.json`). The design was changed to trace-level clusters, a 5-point margin and an arm-independent reference grid. With the trace-level SD of 3.81 points (from only 2 traces), the minimum detectable effect at 80% power and one-sided 5% is 5.24 points at 5 traces and 4.57 at 6 traces, with a 90% half-width of 3.14 at 6 (`results/dev-baseline/redesign-power.json`). Hence 6 traces.
- The ordering check passed on the development slice (BASELINE_FIDELITY.md), so the design can show the paper's ordering.
- Discordant-pair floor: a unit is discordant when exactly one arm is within 2% of the reference best. The discordant count is reported; with fewer than 2 discordant units it is not interpreted.
- Seeds: the simulation is deterministic. base-random uses seeds 0 to 9.
- Inconclusive: any interval not covered by the verdicts above, a cohort under 6 completed traces after the reserve, or a broken seal.
- Mechanism check: passes if the prefix dominant reuse is lower than the full-trace one on more than half the units and the Spearman correlation between the trial ratio (prefix over full) and the inverse dominant-reuse ratio is above 0. A tie with a failed mechanism check is reported as a tie whose cause is not the finer grid.

## Secondary measures

Trials per arm; dominant reuse and chosen period per arm; page pairs moved as a percentage of footprint; step-baseline trials to reach within 1% of full-trace Cori's best, with a flag where a baseline never reaches it (development: 2 of 4 units); slowdown of each method at full-trace Cori's trial count.

## Costs

About 1 to 3 minutes of CPU for the 6 traces, estimated from the development timings (3.7 s and 5.5 s per unit on backprop with the reference grid); not yet measured on the cohort. Under 5 MB of outputs. No network.

## Rerun tolerance

Deterministic. A clean rerun with the locked environment must reproduce every runtime exactly. With a different numpy build, the tie order of numpy's default argsort may change which equal-count pages move; then the primary mean must agree within 0.1 points and the verdict must not change, or the difference is reported.

## Failure handling

- A trace that raises an error or runs past 1,800 s keeps its receipt and progress line; the reserve trace takes its place once. If 2 cohort traces fail, the run stops short and the primary is inconclusive.
- A trace whose prefix keeps fewer than 2 reuse buckets has no prefix recommendation. That is a result, not a failure: it is listed, and 2 or more such traces make the verdict "prefix worse".
- Corrections go in AMENDMENT-1.md with a new run folder; the first run folder is never edited.

## Validation scope

What this can show: whether a 10% prefix profile is enough for Cori in the paper's own simulation, on 6 of its 9 traces, at one capacity split and one platform. What it cannot show: hardware behaviour, other prefix lengths, other applications, or a general claim about partial profiling.

## Unrun

- The sealed evaluation itself (6 traces by 2 schedulers): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py ./private/code/cori-sim/traces/pin_traces`
- The analysis: `cd . && environment/.venv/bin/python scripts/analyze_extension.py`
- The novelty search (quick depth), the other prefix lengths, and the Optane validation.
