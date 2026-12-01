"""One (trace, scheduler) unit: exhaustive step grid, full-trace Cori, prefix-profile Cori, and the trial counts."""
import numpy as np

from . import sim, tuning

TIMESTEP = 10_000
REACH_TOL = 0.01
PREFIX_FRACTION = 0.10
RANDOM_SEEDS = tuple(range(10))
CAP_RATIO = 0.2


def cori_arm(page_ids, profile_ids, n, runtime_of, run):
    bins, heights = tuning.reuse_histogram(profile_ids)
    dr = tuning.dominant_reuse(bins, heights)
    cands = tuning.cori_candidates(dr, n)
    for p in cands:
        run(p)
    rts = [runtime_of[p] for p in cands]
    i = int(np.argmin(rts))
    return {"dominant_reuse": dr, "num_candidates": len(cands), "trials": i + 1,
            "chosen_period": cands[i], "best_runtime_ns": rts[i], "order": cands}


def run_unit(page_ids, policy, timestep=TIMESTEP, prefix_fraction=PREFIX_FRACTION, with_prefix=True, progress=None,
             reference_step=None):
    """reference_step None: best is the minimum over every period simulated (development baseline).
    reference_step s: best is the minimum over the fixed grid s, 2s, ... up to n/2 only, so it does not depend on the arms."""
    page_ids = np.asarray(page_ids, dtype=np.int64)
    n = len(page_ids)
    npg = int(page_ids.max()) + 1
    runtime_of, stats_of = {}, {}

    def run(p):
        if p not in runtime_of:
            r = sim.simulate(page_ids, p, policy, CAP_RATIO, num_pages=npg)
            runtime_of[p], stats_of[p] = r["runtime_ns"], r
            if progress:
                progress({"policy": policy, "period": p, "runtime_ns": r["runtime_ns"]})

    grid = tuning.step_grid(timestep, n)
    for p in grid:
        run(p)
    full = cori_arm(page_ids, page_ids, n, runtime_of, run)
    arms = {"cori": full}
    prefix_error = None
    if with_prefix:
        m = int(prefix_fraction * n)
        try:
            arms["cori-prefix"] = cori_arm(page_ids, page_ids[:m], n, runtime_of, run)
        except ValueError as exc:
            prefix_error = str(exc)
    if reference_step is None:
        ref = list(runtime_of)
    else:
        ref = tuning.step_grid(reference_step, n)
        for p in ref:
            run(p)
    best_period = min(ref, key=runtime_of.get)
    best = runtime_of[best_period]

    def slow(rt):
        return (rt / best - 1) * 100.0

    t_cori = full["trials"]
    out = {"policy": policy, "n_requests": n, "n_pages": npg, "grid_points": len(grid),
           "periods_simulated": len(runtime_of), "best_period": best_period, "best_runtime_ns": best,
           "prefix_error": prefix_error, "arms": {}}
    for name, a in arms.items():
        out["arms"][name] = {k: v for k, v in a.items() if k != "order"}
        out["arms"][name]["slowdown_from_best_pct"] = slow(a["best_runtime_ns"])
        out["arms"][name]["page_pairs_moved_pct"] = stats_of[a["chosen_period"]]["page_pairs_moved_pct_of_footprint"]
    for name, order in tuning.baseline_orders(grid, RANDOM_SEEDS).items():
        t = tuning.trials_to_reach(order, runtime_of, full["best_runtime_ns"], REACH_TOL)
        out["arms"][name] = {
            "trials_to_reach_cori": t if t is not None else len(order),
            "reached": t is not None,
            "slowdown_at_cori_trials_pct": slow(tuning.best_within(order, runtime_of, t_cori)),
        }
    return out


def random_mean(unit, key):
    vals = [v[key] for k, v in unit["arms"].items() if k.startswith("base-random-")]
    return float(np.mean(vals))
