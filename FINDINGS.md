# Findings

Study: Cori (arXiv 2101.07200v1, IPDPS 2021) builds its reuse histogram from the whole memory trace. This package asks whether the first 10% of the requests is enough. Simulation only, on the authors' released Pin traces, with a simulator written fresh for this package.

## Primary result

- Tie, as the sealed protocol defines it. Over 6 traces, the prefix arm's slowdown from the reference best was 2.16 points lower than full-trace Cori's on average (SD 3.32). The 90% t interval runs from minus 4.89 to plus 0.57 points, inside the tie margin of minus 5 to plus 5.
- The tie is narrow. The lower bound sits 0.11 points inside the margin. It is not "prefix better", because the upper bound is above 0.
- 2 of 12 units carry the negative mean, both with the predictive scheduler: cpd_10000 (minus 14.79 points) and pennant_leblanc (minus 10.31 points). The other 10 units differ by at most 0.85 points. These 2 are also the only discordant units (2, at the protocol's floor of 2, so they are interpreted), and both favour the prefix.
- On those 2 units the full-trace dominant reuse was long (35,650 and 11,738 requests) and full-trace Cori ended 15.42% and 10.53% above the reference best. The prefix dominant reuse was 2,043 and 1,553 requests, which gives a finer candidate grid.
- Mechanism check passes: the prefix dominant reuse was lower on 10 of 12 units (higher on both bfs_128k units, 3,947 against 2,495 requests), and the Spearman correlation between the trial ratio and the inverse dominant-reuse ratio was 0.67.
- Evidence: `results/extension/analysis.json`. Label: separately implemented local validation (`results/extension-validation.json`, 200 of 200 checks, 13 of 13 planted corruptions rejected) and clean rerun (`results/rerun.json`, 8 of 8 JSON files byte identical, same locked environment).

## Control

- Full-trace Cori, same simulator, schedulers, candidate rule, trial rule and reference grid. Over 12 units it ended a mean 2.77% above the reference best. The prefix arm ended 0.60% above it.
- The prefix cost trials: a mean of 10.67 against 7.83 for full-trace Cori. The prefix needed more trials on 8 of 12 units, the same on 1 and fewer on 3.
- The prefix moved more pages: a mean of 202% of the footprint in page pairs, against 157% for full-trace Cori.
- Step baselines (secondary, descriptive), mean trials to reach within 1% of full-trace Cori's best: base-right 8.92, base-random 15.83, base-left 27.17. These are lower bounds: no step baseline reached it on kmeans_5000 and lud_512 with the predictive scheduler (2 of 12 units, and 20 of 120 base-random seed runs). Slowdown at full-trace Cori's trial count: base-right 3.35%, base-random 14.23%, base-left 34.33%.
- Evidence: `results/extension-secondary.json` (written by an unsealed script after the run, and all 19 secondary checks in the validator pass).

## Baseline fidelity

- The simulator matched a private Python 3 port of the authors' simulator in 12 of 12 slice cases (`results/fidelity-vs-original.json`).
- On the 2-trace development slice (backprop and hotspot, 4 units), the paper's ordering held: mean trials Cori 3.75, base-right 18.5, base-random 23.05, base-left 28.0. The paper reports 5 for Cori against 25 across baselines. Mean slowdown at Cori's trial count: Cori 2.69%, base-right 9.40%, base-random 14.66%, base-left 30.62% (the paper reports 3% for Cori). See `BASELINE_FIDELITY.md`.

## What failed

- The first design (unit level, 2-point margin) could not resolve the endpoint at any cohort of up to 8 traces. It was replaced before the seal by trace-level clusters, a 5-point margin and an arm-independent 1,000-request reference grid.
- With the reactive scheduler, base-right reached full-trace Cori's best in a mean of 7.17 trials, fewer than Cori's own 13.67. This differs from the paper's Fig. 5a, where Cori needs fewer trials than the baselines. It is a difference in setup: the two counts are defined differently here (Cori's is the position of its own best, a baseline's is the trials it takes to reach Cori's best), and the baseline step of 10,000 requests is my choice, because the paper does not state one. With the predictive scheduler the paper's ordering holds: Cori 2.0, base-right 10.67.

## Limits

- 6 of the paper's 9 traces, one capacity split (20% fast memory), one platform (Fast:NearSlow), one prefix length (10%), in simulation only.
- The SD used to size the cohort came from 2 development traces. The observed SD was 3.32 points over 6 traces.
- On kmeans_5000 and lud_512 (4 of 12 units) the prefix dominant reuse equals the 1,000-request bucket width, so the prefix candidates are points of the reference grid that include its best point. Their 0.00% slowdowns follow from that.
- A slowdown can be negative because the reference best covers only the 1,000-request grid. Full-trace Cori on kmeans_5000 with the predictive scheduler chose 5,922 requests at minus 0.71%, which adds 0.71 points against the prefix on that unit.
- The validator does not recompute step-baseline trial counts from runtimes, because those runtimes are not in the outputs. It checks them for range, the unreached rule and the secondary means.
- The rerun used the same locked environment, not a new build.

## Unrun

- The Optane hardware validation.
- Other prefix lengths and the other candidate ideas in IDEAS.md.
- The novelty search (quick depth).
- The personal page check (HTTP 403): `curl -sL -A "Mozilla/5.0" -o /tmp/ada.html -w "%{http_code}" https://faculty.cc.gatech.edu/~ada/`
