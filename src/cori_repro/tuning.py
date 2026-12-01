"""Cori's period recommendation (reuse histogram, dominant reuse, candidates) and the step-function baselines."""
import numpy as np

REUSE_BIN = 1000


def reuse_histogram(page_ids, bin_size=REUSE_BIN):
    """Average repeat count per page for each reuse-distance bucket, as in the paper's Reuse Collector.

    A page counts toward a bucket only when it repeats that reuse distance more than once. The first
    bucket (reuse inside one bin) is dropped and only buckets averaging more than 2 repeats are kept.
    """
    page_ids = np.asarray(page_ids, dtype=np.int64)
    n = len(page_ids)
    npg = int(page_ids.max()) + 1
    edges = np.arange(0, n, bin_size)
    nb = len(edges)
    if nb < 3:
        return edges[:0], np.zeros(0)
    order = np.argsort(page_ids, kind="stable")
    ps = page_ids[order]
    same = ps[1:] == ps[:-1]
    reuse = np.diff(order)[same]
    owner = ps[1:][same]
    inside = reuse <= edges[-1]
    bucket = np.minimum(reuse[inside] // bin_size, nb - 2)
    h = np.bincount(owner[inside] * (nb - 1) + bucket, minlength=npg * (nb - 1)).reshape(npg, nb - 1)
    repeated = h > 1
    repeats = (h * repeated).sum(axis=0)
    pages = repeated.sum(axis=0)
    avg = np.zeros(nb)
    avg[: nb - 1] = np.where(pages > 0, repeats / np.maximum(pages, 1), 0.0)
    keep = np.arange(1, nb)
    keep = keep[avg[keep] > 2]
    return edges[keep], avg[keep]


def dominant_reuse(bins, heights):
    """Weighted mean of the kept buckets; weights fall linearly from the shortest bucket to the longest."""
    if len(bins) < 2:
        raise ValueError("fewer than 2 reuse buckets kept; dominant reuse undefined")
    w = np.asarray(heights) * np.linspace(0, 1.0, num=len(bins))[::-1]
    return int(np.average(bins, weights=w))


def cori_candidates(dom_reuse, n):
    """Multiples of the dominant reuse up to n/2 requests, keeping one length per distinct period count."""
    max_dur = n / 2.0
    out, seen = [], set()
    r = dom_reuse
    while r <= max_dur:
        nper = int((max_dur * 2) / r)
        if nper not in seen:
            out.append(r)
            seen.add(nper)
        r += dom_reuse
    return out


def step_grid(timestep, n):
    """Equation 3: timestep, 2 timestep, ..., up to n/2 requests."""
    return list(range(timestep, int(n / 2.0) + 1, timestep))


def baseline_orders(grid, random_seeds):
    """base-right tries short periods first, base-left long periods first, base-random a seeded shuffle."""
    orders = {"base-right": list(grid), "base-left": list(grid)[::-1]}
    for s in random_seeds:
        orders[f"base-random-{s}"] = [grid[i] for i in np.random.default_rng(s).permutation(len(grid))]
    return orders


def trials_to_reach(order, runtime_of, target, tol):
    """1-based trial at which a method first gets within tol of target runtime; None if it never does."""
    for i, p in enumerate(order):
        if runtime_of[p] <= target * (1 + tol):
            return i + 1
    return None


def best_within(order, runtime_of, trials):
    return min(runtime_of[p] for p in order[:trials])
