"""Two-tier memory model with periodic page scheduling, written fresh from the paper's Section II.B.

A period is a fixed number of memory requests. At each period boundary the scheduler swaps hot pages
found in slow memory with least recently used pages in fast memory. Runtime is computed from hit counts,
period and migration costs and a bandwidth floor, so results do not depend on machine load.
"""
import numpy as np

PAGE_BYTES = 4096
REQ_BYTES = 64
FAST_LAT = 50.0
SLOW_LAT = 3 * FAST_LAT
FAST_BW = 10
SLOW_BW = 0.37 * FAST_BW
PERIOD_COST = 3000.0
MIGR_COST = 1000.0
COUNT_BIN = 20


def load_trace(path, limit=None):
    """Return page ids (numbered in first-touch order) for each request of a Pin address trace."""
    addrs = []
    with open(path) as f:
        for i, line in enumerate(f):
            if limit is not None and i >= limit:
                break
            addrs.append(int(line.split(" ", 1)[0], 0))
    pages = np.asarray(addrs, dtype=np.int64) // PAGE_BYTES
    _, first, inverse = np.unique(pages, return_index=True, return_inverse=True)
    rank = np.empty(len(first), dtype=np.int64)
    rank[np.argsort(first, kind="stable")] = np.arange(len(first))
    return rank[inverse.ravel()]


def bin_counts(counts):
    """Round each page's per-period count down to a multiple of 20, capped below that page's peak count."""
    peak = counts.max(axis=0)
    top = COUNT_BIN * ((peak - 1) // COUNT_BIN)
    return np.minimum(COUNT_BIN * (counts // COUNT_BIN), top[None, :])


def single_tier_runtime(n, lat, bw):
    transfer = n * lat
    allowed = n * REQ_BYTES / float(bw)
    return transfer + max(0.0, allowed - transfer)


def simulate(page_ids, reqs_per_period, policy, cap_ratio=0.2, num_pages=None):
    """Simulate one period length. policy 'history' ranks pages by the last period's counts
    (reactive scheduler); 'oracle' ranks them by the coming period's counts (predictive scheduler)."""
    if policy not in ("history", "oracle"):
        raise ValueError(policy)
    page_ids = np.asarray(page_ids, dtype=np.int64)
    n = len(page_ids)
    npg = int(num_pages if num_pages is not None else page_ids.max() + 1)
    p = int(reqs_per_period)
    if p < 1:
        raise ValueError("reqs_per_period must be at least 1")
    num_periods = n // p + 1
    k_used = (n - 1) // p + 1
    key = (np.arange(n) // p) * npg + page_ids
    counts = np.bincount(key, minlength=k_used * npg).reshape(k_used, npg)
    binned = bin_counts(counts)
    last = np.full(k_used * npg, -1, dtype=np.int64)
    np.maximum.at(last, key, np.arange(n))
    last = np.maximum.accumulate(last.reshape(k_used, npg), axis=0)

    slots = int(cap_ratio * npg)
    fast = np.zeros(npg, dtype=bool)
    fast[np.arange(0, npg, 2)[:slots]] = True
    hits = int(counts[0][fast].sum())
    migrations = 0
    for k in range(1, k_used):
        rank_cnt = binned[k - 1] if policy == "history" else binned[k]
        cand = np.flatnonzero(rank_cnt)
        # argsort default kind, reversed, as a plain descending rank; ties follow numpy's sort order
        top = cand[np.argsort(rank_cnt[cand])[::-1]][:slots]
        up = top[~fast[top]]
        if up.size:
            fast_ids = np.flatnonzero(fast)
            lru = fast_ids[np.argsort(last[k - 1][fast_ids], kind="stable")]
            fast[lru[: up.size]] = False
            fast[up] = True
            migrations += 2 * int(up.size)
        hits += int(counts[k][fast].sum())

    t_fast = hits * FAST_LAT
    t_slow = (n - hits) * SLOW_LAT
    t_period = num_periods * PERIOD_COST
    t_migr = migrations * MIGR_COST
    allowed = (n * REQ_BYTES + migrations * PAGE_BYTES) / float(SLOW_BW)
    queue = max(0.0, allowed - (t_fast + t_slow + t_migr))
    runtime = t_fast + t_slow + t_period + t_migr + queue
    all_fast = single_tier_runtime(n, FAST_LAT, FAST_BW)
    return {
        "reqs_per_period": p,
        "policy": policy,
        "num_periods": num_periods,
        "fast_hits": hits,
        "migrations": migrations,
        "runtime_ns": runtime,
        "slowdown_from_all_fast_pct": (runtime / all_fast - 1) * 100.0,
        "page_pairs_moved_pct_of_footprint": 100.0 * (migrations / 2) / npg,
    }
