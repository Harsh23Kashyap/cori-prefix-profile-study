import importlib.util
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from cori_repro import sim, tuning  # noqa: E402
from prt import integrity  # noqa: E402


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, "scripts", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def loop_reference(page_ids, p, policy, cap_ratio=0.2):
    """Request-by-request version: an explicit LRU list and per-period state, no vectorisation."""
    n, npg = len(page_ids), max(page_ids) + 1
    k_used = (n - 1) // p + 1
    counts = np.zeros((k_used, npg), dtype=np.int64)
    for i, pg in enumerate(page_ids):
        counts[i // p, pg] += 1
    binned = np.zeros_like(counts)
    for pg in range(npg):
        edges = list(range(0, int(counts[:, pg].max()), 20))
        for k in range(k_used):
            binned[k, pg] = max(e for e in edges if e <= counts[k, pg])
    slots = int(cap_ratio * npg)
    fast = set([i for i in range(0, npg, 2)][:slots])
    lru = list(range(npg))
    hits = migr = 0
    for i, pg in enumerate(page_ids):
        if i and i % p == 0:
            k = i // p
            rank = binned[k - 1] if policy == "history" else binned[k]
            cand = [q for q in range(npg) if rank[q] != 0]
            order = [cand[j] for j in np.argsort(np.array([rank[q] for q in cand], dtype=np.int64))[::-1]]
            up = [q for q in order[:slots] if q not in fast]
            down = [q for q in lru if q in fast][: len(up)]
            fast.difference_update(down)
            fast.update(up)
            migr += 2 * len(up)
        hits += pg in fast
        lru.remove(pg)
        lru.append(pg)
    return hits, migr


@pytest.mark.parametrize("seed,npg,p", [(0, 30, 50), (1, 60, 137), (2, 45, 400), (3, 25, 1000)])
@pytest.mark.parametrize("policy", ["history", "oracle"])
def test_simulate_matches_loop_reference(seed, npg, p, policy):
    rng = np.random.default_rng(seed)
    hot = rng.integers(0, npg, size=6)
    ids = np.where(rng.random(3000) < 0.6, rng.choice(hot, 3000), rng.integers(0, npg, 3000))
    _, first = np.unique(ids, return_index=True)
    remap = {old: new for new, old in enumerate(ids[np.sort(first)])}
    ids = np.array([remap[x] for x in ids])
    r = sim.simulate(ids, p, policy)
    assert (r["fast_hits"], r["migrations"]) == loop_reference(list(ids), p, policy)


def test_load_trace_first_touch_order(tmp_path):
    f = tmp_path / "t.txt"
    f.write_text("0x5000\n0x1000\n0x5fff\n0x1008\n0x9000\n")
    assert sim.load_trace(str(f)).tolist() == [0, 1, 0, 1, 2]


def test_reuse_histogram_matches_loop():
    rng = np.random.default_rng(7)
    ids = rng.integers(0, 40, 20000)
    bins, heights = tuning.reuse_histogram(ids, 1000)
    edges = list(range(0, len(ids), 1000))
    rep = np.zeros(len(edges))
    cnt = np.zeros(len(edges))
    for pg in range(40):
        h, _ = np.histogram(np.diff(np.flatnonzero(ids == pg)), bins=edges)
        for i in range(len(edges) - 1):
            if h[i] > 1:
                rep[i] += h[i]
                cnt[i] += 1
    avg = np.divide(rep, cnt, out=np.zeros_like(rep), where=cnt > 0)
    want = [i for i in range(1, len(edges)) if avg[i] > 2]
    assert bins.tolist() == [edges[i] for i in want]
    assert np.allclose(heights, avg[want])


def test_candidates_keep_one_length_per_period_count():
    assert tuning.cori_candidates(300, 1000) == [300]
    c = tuning.cori_candidates(100, 1000)
    assert c == [100, 200, 300, 400]
    assert len({int(1000 / x) for x in c}) == len(c)


def test_runner_checks_seal_and_refuses_overwrite(tmp_path):
    runner = load_script("run_extension")
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    out = str(pkg / "results" / "extension")
    assert runner.preflight(str(pkg), out) == ["no seal at results/freeze.json"]
    (pkg / "a.txt").write_text("x")
    integrity.seal(str(pkg), ["a.txt"])
    assert runner.preflight(str(pkg), out) == []
    os.makedirs(out)
    assert any("refusing to overwrite" in m for m in runner.preflight(str(pkg), out))
    os.rmdir(out)
    (pkg / "a.txt").write_text("changed")
    assert runner.preflight(str(pkg), out) == ["changed: a.txt"]
    with pytest.raises(FileExistsError):
        integrity.seal(str(pkg), ["a.txt"])


def test_verdict_rules():
    an = load_script("analyze_extension")
    assert an.verdict([0.1, -0.2, 0.3, 0.0, -0.1, 0.2])["verdict"] == "tie"
    assert an.verdict([9.0, 9.5, 10.0, 9.2, 9.8, 9.4])["verdict"] == "prefix worse"
    assert an.verdict([-3.0, -3.5, -2.8, -3.2, -3.1, -2.9])["verdict"] == "prefix better"
    assert an.verdict([-20.0, 8.0, -15.0, 6.0, -10.0, 9.0])["verdict"] == "inconclusive"


def test_analysis_end_to_end_on_synthetic_units(tmp_path):
    import json
    an = load_script("analyze_extension")
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "a.txt").write_text("x")
    integrity.seal(str(pkg), ["a.txt"])
    an.PKG = str(pkg)
    out = pkg / "results" / "extension"
    (out / "units").mkdir(parents=True)
    names = [f"t{i}" for i in range(6)]
    for i, name in enumerate(names):
        units = []
        for policy in ("oracle", "history"):
            units.append({"policy": policy, "prefix_error": None, "arms": {
                "cori": {"slowdown_from_best_pct": 1.0, "dominant_reuse": 8000, "trials": 2},
                "cori-prefix": {"slowdown_from_best_pct": 1.0 + 0.1 * i, "dominant_reuse": 8000 / (2 + i), "trials": 3 + i}}})
        (out / "units" / f"{name}.json").write_text(json.dumps({"units": units}))
    (out / "run.json").write_text(json.dumps({"cohort": names, "completed": names, "complete": True}))
    assert an.main(str(out)) == 0
    res = json.loads((out / "analysis.json").read_text())
    assert res["primary"]["verdict"] == "tie"
    assert res["mechanism_check"]["passes"] is True
    with pytest.raises(FileExistsError):
        an.main(str(out))
