# Claims: study-021

Every sentence and number that will appear on the site or in the email. Evidence paths are relative to the package root. The full ledger, with display values, is `claims.json`.

## C1

With a reuse histogram built from the first 10% of each trace, Cori tied with full-trace Cori. Over 6 traces the prefix arm's slowdown from the reference best was 2.16 points lower on average (SD 3.32), with a 90% interval from minus 4.89 to plus 0.57 points, inside the sealed tie margin of plus or minus 5.

- Label: separately implemented local validation
- Evidence: `results/extension/analysis.json#/primary/mean_pp`, `results/extension/analysis.json#/primary/sd_pp`, `results/extension/analysis.json#/primary/ci90_low_pp`, `results/extension/analysis.json#/primary/ci90_high_pp`, `results/extension/analysis.json#/primary/verdict`, `results/extension/analysis.json#/primary/n_traces`, `results/extension-validation.json#/recomputed`, `PROTOCOL.md`
- Display values: 10, 6, 2.16, 3.32, 90, 4.89, 0.57, 5

## C2

The tie is narrow: the lower bound sits 0.11 points inside the margin, and the negative mean comes from 2 of 12 units, both with the predictive scheduler: cpd_10000 (minus 14.79 points) and pennant_leblanc (minus 10.31 points). The other 10 units differ by at most 0.85 points.

- Label: separately implemented local validation
- Evidence: `results/extension/analysis.json#/primary/ci90_low_pp`, `results/extension/analysis.json#/units/4/d_pp`, `results/extension/analysis.json#/units/10/d_pp`, `results/extension/analysis.json#/units/7/d_pp`, `results/extension/analysis.json#/primary/discordant_units`
- Display values: 0.11, 2, 12, 10000, 14.79, 10.31, 10, 0.85

## C3

On those 2 units the full-trace dominant reuse was 35,650 and 11,738 requests and full-trace Cori ended 15.42% and 10.53% above the reference best. The prefix dominant reuse was 2,043 and 1,553 requests, which gives a finer candidate grid.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/per_unit/4/cori/dominant_reuse`, `results/extension-secondary.json#/per_unit/4/cori/slowdown_from_best_pct`, `results/extension-secondary.json#/per_unit/10/cori/dominant_reuse`, `results/extension-secondary.json#/per_unit/10/cori/slowdown_from_best_pct`, `results/extension-secondary.json#/per_unit/4/cori-prefix/dominant_reuse`, `results/extension-secondary.json#/per_unit/10/cori-prefix/dominant_reuse`
- Display values: 2, 35,650, 35650, 11,738, 11738, 15.42, 10.53, 2,043, 2043, 1,553, 1553

## C4

The mechanism check passed: the prefix dominant reuse was lower on 10 of 12 units (higher on both bfs_128k units, 3,947 against 2,495 requests), and the Spearman correlation between the trial ratio and the inverse dominant-reuse ratio was 0.67.

- Label: separately implemented local validation
- Evidence: `results/extension/analysis.json#/mechanism_check/units_with_lower_prefix_dr`, `results/extension/analysis.json#/mechanism_check/spearman_trial_ratio_vs_inverse_dr_ratio`, `results/extension-secondary.json#/per_unit/0/cori-prefix/dominant_reuse`, `results/extension-secondary.json#/per_unit/0/cori/dominant_reuse`
- Display values: 10, 12, 128, 3,947, 3947, 2,495, 2495, 0.67

## C5

Full-trace Cori, the control, ended a mean 2.77% above the reference best over 12 units. The prefix arm ended 0.60% above it.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/mean_slowdown_from_best_pct/cori`, `results/extension-secondary.json#/mean_slowdown_from_best_pct/cori-prefix`
- Display values: 2.77, 12, 0.60, 0.6

## C6

The prefix cost trials: a mean of 10.67 against 7.83 for full-trace Cori, more on 8 of 12 units, the same on 1 and fewer on 3. It also moved more pages, 202% of the footprint in page pairs against 157%.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/mean_trials/cori-prefix`, `results/extension-secondary.json#/mean_trials/cori`, `results/extension-secondary.json#/prefix_trials_vs_full`, `results/extension-secondary.json#/mean_page_pairs_moved_pct`
- Display values: 10.67, 7.83, 8, 12, 1, 3, 202, 157

## C7

Step baselines needed a mean of 8.92 (base-right), 15.83 (base-random) and 27.17 (base-left) trials to reach within 1% of full-trace Cori's best. These are lower bounds, because none reached it on kmeans_5000 and lud_512 with the predictive scheduler (2 of 12 units, and 20 of 120 base-random seed runs).

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/mean_trials/base-right`, `results/extension-secondary.json#/mean_trials/base-random`, `results/extension-secondary.json#/mean_trials/base-left`, `results/extension-secondary.json#/step_baseline_never_reached`
- Display values: 8.92, 15.83, 27.17, 1, 5000, 512, 2, 12, 20, 120

## C8

At full-trace Cori's trial count, the step baselines ended 3.35% (base-right), 14.23% (base-random) and 34.33% (base-left) above the best they could reach.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/mean_slowdown_at_cori_trials_pct`
- Display values: 3.35, 14.23, 34.33

## C9

With the reactive scheduler, base-right reached full-trace Cori's best in a mean of 7.17 trials, fewer than Cori's own 13.67, unlike the paper's Fig. 5a. Here the two counts are defined differently and the baseline step of 10,000 requests is my choice, because the paper does not state one. With the predictive scheduler the paper's ordering holds: Cori 2.0, base-right 10.67.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/mean_trials_by_policy/history/mean_trials/base-right`, `results/extension-secondary.json#/mean_trials_by_policy/history/mean_trials/cori`, `results/extension-secondary.json#/mean_trials_by_policy/oracle/mean_trials/cori`, `results/extension-secondary.json#/mean_trials_by_policy/oracle/mean_trials/base-right`, `BASELINE_FIDELITY.md`
- Display values: 7.17, 13.67, 5, 10,000, 10000, 2.0, 2, 10.67

## C10

The fresh simulator matched a private Python 3 port of the authors' simulator in 12 of 12 slice cases.

- Label: actual local execution
- Evidence: `results/fidelity-vs-original.json#/sim_cases`, `results/fidelity-vs-original.json#/exact_hits_and_migrations`
- Display values: 3, 12

## C11

On the 2-trace development slice the paper's ordering held: mean trials Cori 3.75, base-right 18.5, base-random 23.05, base-left 28.0, against the paper's 5 for Cori and 25 across baselines. Mean slowdown at Cori's trial count was 2.69% for Cori against the paper's 3%.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`, `results/dev-baseline/summary-and-power.json`
- Display values: 2, 3.75, 18.5, 23.05, 28.0, 28, 5, 25, 2.69, 3

## C12

A separately implemented validator passed 200 of 200 checks on the run and rejected 13 of 13 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/checks_passed`, `results/extension-validation.json#/checks_total`, `results/extension-validation.json#/corruption_tests`
- Display values: 200, 13

## C13

A clean rerun in the same locked environment matched the first run exactly: 8 of 8 JSON files byte identical, 0 differences.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/byte_identical`, `results/rerun.json#/differences`
- Display values: 8, 0

## C14

Scope: 6 of the paper's 9 traces, one capacity split (20% fast memory), one platform and one prefix length (10%), in simulation only.

- Label: actual local execution
- Evidence: `PROTOCOL.md`, `results/extension/run.json`
- Display values: 6, 9, 20, 10

## C15

Not run: the Optane hardware validation, other prefix lengths, the other candidate ideas and a novelty search.

- Label: unrun
- Evidence: `PROTOCOL.md`, `IDEAS.md`
- Display values: none

## C16

Per-unit results for the 12 units (6 traces, each with the predictive and the reactive scheduler): the trace length in requests, the reference best period on the 1,000-request grid, and for full-trace Cori and the prefix arm the dominant reuse, number of candidates, trials, chosen period and slowdown from the reference best, with the prefix minus full-trace difference in points.

- Label: separately implemented local validation
- Evidence: `results/extension-secondary.json#/per_unit`, `results/extension/analysis.json#/units`, `results/extension-validation.json#/checks`, `results/extension/units/bfs_128k.json`, `results/extension/units/bptree_100k.json`, `results/extension/units/cpd_10000.json`, `results/extension/units/kmeans_5000.json`, `results/extension/units/lud_512.json`, `results/extension/units/pennant_leblanc.json`
- Display values: 0.00, 0.02, 0.05, 0.08, 0.12, 0.13, 0.14, 0.16, 0.18, 0.20, 0.22, 0.25, 0.27, 0.35, 0.55, 0.63, 0.71, 0.80, 0.85, 0.88, 1, 1.75, 1.95, 2, 3, 3.04, 3.06, 4, 5, 6, 8, 10.31, 10.53, 11, 12, 13, 14.79, 15.42, 20, 21, 22, 23, 24, 26, 28, 30, 34, 36, 39, 40, 43, 51, 1,000, 1000, 1,375, 1375, 1,553, 1553, 1,938, 1938, 2,043, 2043, 2,495, 2495, 2,961, 2961, 3,000, 3000, 3,519, 3519, 3,876, 3876, 3,947, 3947, 4,659, 4659, 5,000, 5000, 5,922, 5922, 6,000, 6000, 6,875, 6875, 7,038, 7038, 9,980, 9980, 11,000, 11000, 11,738, 11738, 11,841, 11841, 14,805, 14805, 26,559, 26559, 35,650, 35650, 42,636, 42636, 46,952, 46952, 48,143, 48143, 50,000, 50000, 97,625, 97625, 98,532, 98532, 106,950, 106950, 134,000, 134000, 134,198, 134198, 134,730, 134730, 142,000, 142000, 160,000, 160000, 519,614, 519614, 523,976, 523976, 578,931, 578931, 666,043, 666043, 718,910, 718910, 921,231, 921231
