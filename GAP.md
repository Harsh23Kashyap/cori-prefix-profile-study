# Gap: study-021

Paper: Doudali, Zahka and Gavrilovska, "Tuning the Frequency of Periodic Data Movements over Hybrid Memory Systems", arXiv 2101.07200v1 (IPDPS 2021 as "Cori").

## Demonstrated

- In a request-count simulation of DRAM plus PMEM (latency 1:3, bandwidth 1:0.37, capacity 20%:80%), the period lengths used by 6 published page schedulers sit 10% to 100% from the best period on average across 9 Pin traces, and no single period is best for every trace and scheduler (Fig. 1).
- Cori picks candidate periods at multiples of a dominant reuse distance taken from a full-trace reuse histogram. Across the 9 traces and 2 schedulers it needs 5 trials on average to reach its best, against 25 for step-function baselines, and lands 3% from the best period on average (Fig. 5a, Fig. 1).
- Assumptions: full memory traces are available before tuning; one trial is one complete run; the scheduler is either reactive (last period's counts) or predictive (next period's true counts). Hardware validation covers 4 applications on one Optane server with the reactive scheduler only (Section V.C).

## Reproducible here

- The simulation, on the authors' 9 released traces, CPU only. A fresh numpy reimplementation matches the authors' simulator exactly on 12 of 12 slice cases (`results/fidelity-vs-original.json`).
- The Fig. 5a and Fig. 5b ordering on a 2-trace development slice: reproduced with caveats (BASELINE_FIDELITY.md).
- Not reproducible here: the Optane validation (needs Optane DC PMEM and the kernel module), and Fig. 1's comparison against the 6 published periods in seconds, because the simulation counts requests, not seconds, and the paper does not give its seconds-to-requests mapping.

## Weakness

- The Reuse Collector needs a full trace. The paper says this "cannot be generally achieved for arbitrary applications" and its hardware study used manual loop instrumentation instead (Section IV.A). Whether a partial profile is enough is not tested.
- The stopping rule is left open (Section IV.C), so the reported trial counts depend on a rule the reader cannot see.
- The baseline timestep and the sweep that defines "best" are not stated, and the code's dominant-reuse weighting differs from Equation 1 (READ_COVERAGE.json open questions).
- Development slice: candidates are multiples of the dominant reuse, so a dominant reuse above the best period skips it (predictive backprop: 9,003 against a best of 7,000, 8.51% slowdown).

## Prior work

The paper states that recommendations are "sensitive to the granularity at which the data reuse information is collected and aggregated" (Section IV.D), which names the sensitivity but tests only the 1,000-request bin. I did not search later work (quick depth), so I cannot say whether a citing paper tested partial profiles.

## Outcomes

- Useful: a profile of the first 10% of requests keeps Cori's slowdown from the best within 5 percentage points of the full-trace profile on the held-out traces (a tie or better), which would remove the full-trace requirement for the simulated setting.
- Also useful: the prefix profile is worse by more than 5 points, which confirms that the full trace matters and by how much.
- Failure: the cohort cannot resolve the difference (inconclusive), or the sealed run does not complete on at least 6 traces.
