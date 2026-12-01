"""Independent validation of one sealed extension run folder (study-021, PROTOCOL.md).

Recomputes the primary endpoint and every reported count from the raw unit files, checks
identities, the cohort split and the hashes, then plants corruptions in a copy of the data and
confirms that each one is rejected. Standard library only; the producer code is not imported.

Usage, from the package folder:
  python3 validate/validate_extension.py [run_dir] [out_json] [secondary_json|-] [run_record_json|-]
"""
import copy
import functools
import glob
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE_DIR = os.path.join(PKG, "private", "code", "cori-sim", "traces", "pin_traces")
POLICIES = ("oracle", "history")
RANDOM_ARMS = tuple(f"base-random-{s}" for s in range(10))
STEP_ARMS = ("base-right", "base-left") + RANDOM_ARMS
REF_STEP, BASE_STEP, NEAR_PCT, BUCKET = 1000, 10000, 2.0, 1000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, PKG)


def protocol_facts():
    text = open(os.path.join(PKG, "PROTOCOL.md")).read()
    m = re.search(r"first (\d+) used: ([a-z0-9_, ]+)\.", text)
    cohort = [s.strip() for s in m.group(2).split(",")]
    lo, hi = re.search(r"lies inside minus (\d+) to plus (\d+)", text).groups()
    return {"cohort": cohort, "n_stated": int(m.group(1)),
            "reserve": re.search(r"Reserve: ([a-z0-9_]+)", text).group(1),
            "dev": list(re.search(r"Development slice, used before the seal: ([a-z0-9_]+) and ([a-z0-9_]+)", text).groups()),
            "margin": float(hi), "margin_symmetric": lo == hi}


def feasibility():
    rows = re.findall(r"^\| ([a-z0-9_]+) \| ([\d,]+) \| ([0-9a-f]{64}) \|", open(os.path.join(PKG, "FEASIBILITY.md")).read(), re.M)
    return {name: {"requests": int(n.replace(",", "")), "sha256": h} for name, n, h in rows}


def load(run_dir, secondary_path, record_path):
    files = [os.path.join(run_dir, "run.json"), os.path.join(run_dir, "progress.jsonl"), os.path.join(run_dir, "analysis.json")]
    unit_paths = sorted(glob.glob(os.path.join(run_dir, "units", "*.json")))
    receipt_paths = sorted(glob.glob(os.path.join(run_dir, "receipts", "*.json.gz")))
    data = {
        "run": json.load(open(files[0])),
        "progress": [json.loads(line) for line in open(files[1]) if line.strip()],
        "analysis": json.load(open(files[2])),
        "units": {os.path.basename(p)[:-len(".json")]: json.load(open(p)) for p in unit_paths},
        "receipts": {os.path.basename(p)[:-len(".json.gz")]: json.loads(gzip.open(p).read()) for p in receipt_paths},
        "secondary": json.load(open(secondary_path)) if secondary_path else None,
        "record": json.load(open(record_path)) if record_path else None,
    }
    files += unit_paths + receipt_paths + [p for p in (secondary_path, record_path) if p]
    files += [os.path.join(PKG, "PROTOCOL.md"), os.path.join(PKG, "FEASIBILITY.md")]
    return data, files


def candidates(dominant_reuse, n):
    """Multiples of the dominant reuse up to half the trace, first length kept per distinct period count."""
    out, counts, k = [], set(), 1
    while dominant_reuse * k <= n / 2:
        length = dominant_reuse * k
        count = math.ceil(n / length)
        if count not in counts:
            counts.add(count)
            out.append(length)
        k += 1
    return out


@functools.lru_cache(maxsize=None)
def t_quantile(p, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def pdf(t):
        return c * (1 + t * t / df) ** (-(df + 1) / 2)

    def cdf(x, steps=2000):
        h = x / steps
        s = pdf(0.0) + pdf(x) + sum((4 if i % 2 else 2) * pdf(i * h) for i in range(1, steps))
        return 0.5 + s * h / 3

    lo, hi = 0.0, 20.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return (lo + hi) / 2


def spearman(x, y):
    def ranks(v):
        return [sum(w < a for w in v) + (sum(w == a for w in v) + 1) / 2 for a in v]
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    var = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return cov / var if var else float("nan")


def protocol_verdict(lo, hi, margin):
    if lo > margin:
        return "prefix worse"
    if hi < 0:
        return "prefix better"
    if -margin < lo and hi < margin:
        return "tie"
    if hi < margin:
        return "non-inferior"
    return "inconclusive"


def close(a, b, tol=1e-9):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def check_all(data, proto, feas, disk_sha):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    run, units, receipts, prog, ana = (data[k] for k in ("run", "units", "receipts", "progress", "analysis"))
    cohort = proto["cohort"]
    margin = proto["margin"]

    eligible = sorted(n for n in feas if n not in proto["dev"])
    add("split: protocol cohort is the first 6 alphabetical non-development traces and the reserve is the 7th",
        proto["n_stated"] == len(cohort) and cohort == eligible[:len(cohort)] and eligible[len(cohort):] == [proto["reserve"]],
        f"eligible {eligible}")
    add("split: run.json cohort equals the protocol cohort, in order", run.get("cohort") == cohort, f"{run.get('cohort')}")
    add("split: completed equals the cohort and complete is true", run.get("completed") == cohort and run.get("complete") is True)
    add("split: unit files are exactly the cohort (no reserve, no development trace)", sorted(units) == sorted(cohort), f"{sorted(units)}")
    add("split: receipts are exactly the cohort", sorted(receipts) == sorted(cohort), f"{sorted(receipts)}")
    add("split: development traces are not in the run", not (set(proto["dev"]) & (set(run.get("cohort", [])) | set(units))))
    add("progress: one ok line per cohort trace, in order, return code 0",
        [p.get("trace") for p in prog] == cohort and all(p.get("ok") is True and p.get("returncode") == 0 for p in prog))

    rows, trace_d, no_prefix = [], [], []
    per_arm = {a: [] for a in ("cori", "cori-prefix")}
    negatives, bucket_units = [], []
    for name in cohort:
        r = receipts.get(name, {})
        inp = r.get("input_sha256", {})
        paths = list(inp)
        add(f"receipt {name}: return code 0, no timeout, empty stderr, one input trace_{name}.txt with the FEASIBILITY sha256",
            r.get("returncode") == 0 and r.get("timed_out") is False and r.get("stderr") == "" and len(paths) == 1
            and os.path.basename(paths[0]) == f"trace_{name}.txt" and inp[paths[0]] == feas[name]["sha256"]
            and str(r.get("cmd", [""])[-1]).endswith(os.path.join("units", f"{name}.json")))
        rec = units.get(name)
        if rec is None:
            add(f"units {name}: file present", False)
            continue
        add(f"hash {name}: unit trace_sha256 equals FEASIBILITY.md", rec.get("trace_sha256") == feas[name]["sha256"])
        if disk_sha is not None:
            add(f"hash {name}: trace file on disk equals FEASIBILITY.md", disk_sha.get(name) == feas[name]["sha256"])
        us = rec.get("units", [])
        add(f"units {name}: exactly one oracle unit then one history unit", [u.get("policy") for u in us] == list(POLICIES))
        ds, prefix_failed = [], False
        for u in us:
            key = f"{name}/{u.get('policy')}"
            n = u["n_requests"]
            ref = {REF_STEP * k for k in range(1, int((n / 2) // REF_STEP) + 1)}
            add(f"identity {key}: n_requests equals FEASIBILITY.md", n == feas[name]["requests"], str(n))
            add(f"identity {key}: grid_points equals the 10,000-request step grid up to half the trace",
                u["grid_points"] == int((n / 2) // BASE_STEP), f"{u['grid_points']}")
            add(f"identity {key}: best_period lies on the 1,000-request reference grid", u["best_period"] in ref, str(u["best_period"]))
            if u.get("prefix_error"):
                prefix_failed = True
                continue
            arms = u["arms"]
            cands, sd = {}, {}
            for arm in ("cori", "cori-prefix"):
                a = arms[arm]
                c = candidates(a["dominant_reuse"], n)
                cands[arm] = c
                t = a["trials"]
                add(f"identity {key} {arm}: candidate count, trial position and chosen period follow the protocol rule",
                    a["num_candidates"] == len(c) and 1 <= t <= len(c) and c[t - 1] == a["chosen_period"],
                    f"{len(c)} candidates, trial {t} -> {c[t - 1] if 1 <= t <= len(c) else None}, stored {a['chosen_period']}")
                sd[arm] = (a["best_runtime_ns"] / u["best_runtime_ns"] - 1) * 100
                add(f"recompute {key} {arm}: slowdown from the two runtimes", close(sd[arm], a["slowdown_from_best_pct"]),
                    f"{sd[arm]} vs {a['slowdown_from_best_pct']}")
                if a["chosen_period"] in ref:
                    add(f"identity {key} {arm}: an on-grid choice is not faster than the reference best", a["best_runtime_ns"] >= u["best_runtime_ns"])
                if sd[arm] < 0:
                    negatives.append({"unit": key, "arm": arm, "chosen_period": a["chosen_period"], "pct": sd[arm]})
                per_arm[arm].append({"unit": key, "trials": t, "sd": sd[arm], "pairs": a["page_pairs_moved_pct"], "dr": a["dominant_reuse"]})
                add(f"identity {key} {arm}: page pairs moved is not negative", a["page_pairs_moved_pct"] >= 0)
            sims = len(ref | set(cands["cori"]) | set(cands["cori-prefix"]))
            add(f"identity {key}: periods_simulated equals the reference grid plus both candidate sets", sims == u["periods_simulated"],
                f"{sims} vs {u['periods_simulated']}")
            add(f"identity {key}: 12 step-baseline runs inside the step grid; an unreached run used the whole grid",
                all(s in arms for s in STEP_ARMS) and all(
                    isinstance(arms[s]["reached"], bool) and 1 <= arms[s]["trials_to_reach_cori"] <= u["grid_points"]
                    and (arms[s]["reached"] or arms[s]["trials_to_reach_cori"] == u["grid_points"]) for s in STEP_ARMS))
            full, pre = arms["cori"], arms["cori-prefix"]
            if pre["dominant_reuse"] == BUCKET:
                bucket_units.append(key)
            d = sd["cori-prefix"] - sd["cori"]
            ds.append(d)
            rows.append({"trace": name, "policy": u["policy"], "d_pp": d,
                         "discordant": (sd["cori"] <= NEAR_PCT) != (sd["cori-prefix"] <= NEAR_PCT),
                         "dr_ratio_prefix_over_full": pre["dominant_reuse"] / full["dominant_reuse"],
                         "trials_full": full["trials"], "trials_prefix": pre["trials"]})
        if prefix_failed:
            no_prefix.append(name)
            rows = [x for x in rows if x["trace"] != name]
        elif len(ds) == len(POLICIES):
            trace_d.append(mean(ds))

    nt = len(trace_d)
    rec = {"n_traces": nt, "trace_values_pp": trace_d}
    if nt >= 2:
        m = mean(trace_d)
        s = math.sqrt(sum((x - m) ** 2 for x in trace_d) / (nt - 1))
        tq = t_quantile(0.95, nt - 1)
        half = tq * s / math.sqrt(nt)
        rec.update(primary_endpoint=m, sd_pp=s, t_quantile=tq, ci90_low_pp=m - half, ci90_high_pp=m + half)
    if not run.get("complete") or nt + len(no_prefix) < len(cohort):
        rec["verdict"] = "inconclusive"
    elif len(no_prefix) >= 2:
        rec["verdict"] = "prefix worse"
    elif nt >= 2:
        rec["verdict"] = protocol_verdict(rec["ci90_low_pp"], rec["ci90_high_pp"], margin)
    else:
        rec["verdict"] = "inconclusive"
    n_disc = sum(x["discordant"] for x in rows)
    rec.update(discordant_units=n_disc, traces_without_prefix_recommendation=no_prefix)
    if nt >= 2:
        rec["ci90_lower_bound_distance_to_margin_pp"] = rec["ci90_low_pp"] + margin

    p = ana.get("primary", {})
    add("primary: margin read from PROTOCOL.md is symmetric (5 points)", proto["margin_symmetric"] and margin == 5.0, str(margin))
    add("primary: number of traces", p.get("n_traces") == nt, f"{nt}")
    add("primary: mean and SD of the per-trace differences match to 1e-9",
        nt >= 2 and close(p.get("mean_pp"), rec["primary_endpoint"]) and close(p.get("sd_pp"), rec["sd_pp"]),
        f"{rec.get('primary_endpoint')} / {rec.get('sd_pp')}")
    add("primary: 90% t interval matches within 0.001 points (exact t quantile against a 3-decimal table)",
        nt >= 2 and abs(p.get("ci90_low_pp", 1e9) - rec["ci90_low_pp"]) <= 1e-3 and abs(p.get("ci90_high_pp", 1e9) - rec["ci90_high_pp"]) <= 1e-3,
        f"{rec.get('ci90_low_pp')} to {rec.get('ci90_high_pp')}")
    add("primary: verdict by the protocol rules", p.get("verdict") == rec["verdict"], rec["verdict"])
    add("primary: traces without a prefix recommendation", p.get("traces_without_prefix_recommendation") == no_prefix)
    add("count: discordant units and whether they are interpreted (2 or more)",
        p.get("discordant_units") == n_disc and p.get("discordant_interpreted") == (n_disc >= 2), str(n_disc))
    stored = ana.get("units", [])
    add("rows: analysis unit rows match the recomputed rows, in cohort and scheduler order",
        len(stored) == len(rows) and all(
            a.get("trace") == b["trace"] and a.get("policy") == b["policy"] and a.get("discordant") == b["discordant"]
            and a.get("trials_full") == b["trials_full"] and a.get("trials_prefix") == b["trials_prefix"]
            and close(a.get("d_pp"), b["d_pp"]) and close(a.get("dr_ratio_prefix_over_full"), b["dr_ratio_prefix_over_full"])
            for a, b in zip(stored, rows)))

    if len(rows) >= 3:
        dr = [x["dr_ratio_prefix_over_full"] for x in rows]
        lower = sum(x < 1 for x in dr)
        rho = spearman([x["trials_prefix"] / x["trials_full"] for x in rows], [1 / x for x in dr])
        passes = lower > len(dr) / 2 and rho > 0
        mc = ana.get("mechanism_check", {})
        add("mechanism: units with a lower prefix dominant reuse", mc.get("units_with_lower_prefix_dr") == lower and mc.get("units") == len(dr),
            f"{lower} of {len(dr)}")
        add("mechanism: Spearman of trial ratio against inverse dominant-reuse ratio", close(mc.get("spearman_trial_ratio_vs_inverse_dr_ratio"), rho), f"{rho}")
        add("mechanism: pass rule", mc.get("passes") == passes, str(passes))
        rec.update(units_with_lower_prefix_dr=lower, units=len(dr), spearman=rho, mechanism_passes=passes)
    add("analysis: complete flag equals run.json", ana.get("complete") == run.get("complete"))

    if data["secondary"] is not None:
        rec["secondary"] = secondary_checks(data, cohort, per_arm, negatives, bucket_units, add)
    if data["record"] is not None:
        r = data["record"]
        outs = r.get("outputs", [])
        add("run record: every listed output exists", bool(outs) and all(os.path.exists(os.path.join(PKG, o)) for o in outs), f"{len(outs)} outputs")
        listed_receipts = [o for o in outs if "/receipts/" in o]
        add("run record: 6 receipts, 6 of 6 cohort traces, reserve unused, exit 0, same verdict",
            r.get("receipts") == len(receipts) == len(cohort) and len(listed_receipts) in (0, len(cohort))
            and r.get("completed_traces") == len(cohort) == r.get("cohort_traces")
            and r.get("reserve_used") is False and r.get("exit_code") == 0 and r.get("primary_verdict") == rec["verdict"])
    return checks, rec


def secondary_checks(data, cohort, per_arm, negatives, bucket_units, add):
    sec = data["secondary"]
    step = {s: [] for s in STEP_ARMS}
    keys = []
    for name in cohort:
        for u in data["units"].get(name, {}).get("units", []):
            keys.append(f"{name}/{u['policy']}")
            for s in STEP_ARMS:
                step[s].append(dict(u["arms"][s], unit=keys[-1], policy=u["policy"]))
    rnd = [x for s in RANDOM_ARMS for x in step[s]]

    def trials(rows):
        return mean([x["trials_to_reach_cori"] for x in rows])

    got = {
        "mean_trials": {"cori": mean([x["trials"] for x in per_arm["cori"]]), "cori-prefix": mean([x["trials"] for x in per_arm["cori-prefix"]]),
                        "base-right": trials(step["base-right"]), "base-left": trials(step["base-left"]), "base-random": trials(rnd)},
        "mean_slowdown_from_best_pct": {a: mean([x["sd"] for x in per_arm[a]]) for a in per_arm},
        "mean_slowdown_at_cori_trials_pct": {"base-right": mean([x["slowdown_at_cori_trials_pct"] for x in step["base-right"]]),
                                             "base-left": mean([x["slowdown_at_cori_trials_pct"] for x in step["base-left"]]),
                                             "base-random": mean([x["slowdown_at_cori_trials_pct"] for x in rnd])},
        "mean_page_pairs_moved_pct": {a: mean([x["pairs"] for x in per_arm[a]]) for a in per_arm},
    }
    pairs = list(zip(per_arm["cori"], per_arm["cori-prefix"]))
    got["prefix_trials_vs_full"] = {"more": sum(b["trials"] > a["trials"] for a, b in pairs),
                                    "equal": sum(b["trials"] == a["trials"] for a, b in pairs),
                                    "fewer": sum(b["trials"] < a["trials"] for a, b in pairs)}
    got["never_reached"] = {"base-right": [x["unit"] for x in step["base-right"] if not x["reached"]],
                            "base-left": [x["unit"] for x in step["base-left"] if not x["reached"]],
                            "base-random_seed_runs": sum(not x["reached"] for x in rnd), "base-random_seed_runs_total": len(rnd)}
    for group, vals in got.items():
        if group in ("prefix_trials_vs_full", "never_reached"):
            continue
        for k, v in vals.items():
            add(f"secondary: {group} {k}", close(sec.get(group, {}).get(k), v), f"{v}")
    for pol in POLICIES:
        rows_c = [x for x in per_arm["cori"] if x["unit"].endswith("/" + pol)]
        rows_p = [x for x in per_arm["cori-prefix"] if x["unit"].endswith("/" + pol)]
        stored = sec.get("mean_trials_by_policy", {}).get(pol, {})
        want = {"cori": mean([x["trials"] for x in rows_c]), "cori-prefix": mean([x["trials"] for x in rows_p]),
                "base-right": trials([x for x in step["base-right"] if x["policy"] == pol]),
                "base-left": trials([x for x in step["base-left"] if x["policy"] == pol]),
                "base-random": trials([x for x in rnd if x["policy"] == pol])}
        add(f"secondary: mean trials by scheduler, {pol} ({len(rows_c)} units)",
            stored.get("units") == len(rows_c) and all(close(stored.get("mean_trials", {}).get(k), v) for k, v in want.items()), json.dumps(want))
        got[f"mean_trials_{pol}"] = want
    add("secondary: prefix trials more, equal, fewer than full-trace", sec.get("prefix_trials_vs_full") == got["prefix_trials_vs_full"],
        json.dumps(got["prefix_trials_vs_full"]))
    add("secondary: step baselines that never reached full-trace Cori's best", sec.get("step_baseline_never_reached") == got["never_reached"],
        json.dumps(got["never_reached"]))
    stored_neg = sec.get("negative_slowdown_from_best", [])
    add("secondary: negative slowdowns from the reference best",
        len(stored_neg) == len(negatives) and all(a.get("unit") == b["unit"] and a.get("arm") == b["arm"] and a.get("chosen_period") == b["chosen_period"]
                                                  and close(a.get("pct"), b["pct"]) for a, b in zip(stored_neg, negatives)), json.dumps(negatives))
    add("secondary: units whose prefix dominant reuse equals the 1,000-request bucket width",
        sec.get("prefix_dominant_reuse_at_bucket_width") == bucket_units, json.dumps(bucket_units))
    per_unit = sec.get("per_unit", [])
    ok = len(per_unit) == len(keys)
    for row, key in zip(per_unit, keys):
        name, pol = key.split("/")
        u = next(x for x in data["units"][name]["units"] if x["policy"] == pol)
        ok &= f"{row.get('trace')}/{row.get('policy')}" == key and row.get("best_period") == u["best_period"]
        for arm in ("cori", "cori-prefix"):
            ok &= all(row.get(arm, {}).get(f) == u["arms"][arm][f] for f in ("trials", "num_candidates", "dominant_reuse", "chosen_period"))
        r = [u["arms"][s] for s in RANDOM_ARMS]
        ok &= close(row.get("base-random", {}).get("trials_to_reach_cori"), mean([x["trials_to_reach_cori"] for x in r]))
        ok &= row.get("base-random", {}).get("seeds_not_reached") == sum(not x["reached"] for x in r)
    add("secondary: per-unit rows match the unit files", ok, f"{len(per_unit)} rows")
    got["negative_slowdown_from_best"] = negatives
    got["prefix_dominant_reuse_at_bucket_width"] = bucket_units
    return got


def corruptions(has_secondary):
    def swap_schedulers(d):
        us = d["units"]["cpd_10000"]["units"]
        a, b = copy.deepcopy(us[0]), copy.deepcopy(us[1])
        a["policy"], b["policy"] = b["policy"], a["policy"]
        us[0], us[1] = b, a

    def reverse_cohort(d):
        d["run"]["cohort"] = d["run"]["cohort"][::-1]

    def raise_runtime(d):
        d["units"]["cpd_10000"]["units"][0]["arms"]["cori-prefix"]["best_runtime_ns"] *= 1.01

    def bump_slowdown(d):
        d["units"]["lud_512"]["units"][1]["arms"]["cori-prefix"]["slowdown_from_best_pct"] += 1.0

    def shift_mean(d):
        d["analysis"]["primary"]["mean_pp"] += 0.01

    def drop_trace(d):
        del d["units"]["pennant_leblanc"]

    def swap_in_reserve(d):
        d["units"]["quicksilver_500"] = d["units"].pop("pennant_leblanc")
        d["receipts"]["quicksilver_500"] = d["receipts"].pop("pennant_leblanc")
        for k in ("cohort", "completed"):
            d["run"][k] = ["quicksilver_500" if x == "pennant_leblanc" else x for x in d["run"][k]]

    def add_dev_trace(d):
        for k in ("cohort", "completed"):
            d["run"][k] = d["run"][k] + ["hotspot_256"]

    def relabel_policy(d):
        d["units"]["bfs_128k"]["units"][1]["policy"] = "oracle"

    def flip_verdict(d):
        d["analysis"]["primary"]["verdict"] = "prefix better"

    def flip_discordant(d):
        d["analysis"]["units"][0]["discordant"] = not d["analysis"]["units"][0]["discordant"]

    def alter_hash(d):
        d["units"]["bfs_128k"]["trace_sha256"] = "0" * 64

    def bump_step_trials(d):
        d["units"]["bfs_128k"]["units"][0]["arms"]["base-right"]["trials_to_reach_cori"] += 1

    tests = [
        ("reorder: swap the oracle and history results of cpd_10000 under their labels", swap_schedulers),
        ("reorder: reverse the cohort order in run.json", reverse_cohort),
        ("score change: raise the cpd_10000 oracle prefix runtime by 1%", raise_runtime),
        ("score change: add 1 point to the stored lud_512 history prefix slowdown", bump_slowdown),
        ("score change: shift the reported primary mean by 0.01 points", shift_mean),
        ("membership change: drop pennant_leblanc from the units", drop_trace),
        ("membership change: replace pennant_leblanc with the reserve quicksilver_500", swap_in_reserve),
        ("membership change: add development trace hotspot_256 to the cohort", add_dev_trace),
        ("label flip: relabel the bfs_128k history unit as oracle", relabel_policy),
        ("label flip: verdict tie changed to prefix better", flip_verdict),
        ("label flip: one discordant flag in the analysis rows", flip_discordant),
        ("hash change: one unit trace_sha256 altered", alter_hash),
    ]
    if has_secondary:
        tests.append(("score change: one base-right trial count raised by 1 (caught through the secondary means)", bump_step_trials))
    return tests


def main(argv):
    run_dir = os.path.abspath(argv[0] if argv else os.path.join(PKG, "results", "extension"))
    out = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(PKG, "results", "extension-validation.json"))
    secondary = argv[2] if len(argv) > 2 else os.path.join(PKG, "results", "extension-secondary.json")
    record = argv[3] if len(argv) > 3 else os.path.join(PKG, "results", "extension-run.json")
    secondary = None if secondary == "-" else os.path.abspath(secondary)
    record = None if record == "-" else os.path.abspath(record)
    proto, feas = protocol_facts(), feasibility()
    data, files = load(run_dir, secondary, record)
    disk_sha = {n: sha256(os.path.join(TRACE_DIR, f"trace_{n}.txt")) for n in proto["cohort"] if os.path.exists(os.path.join(TRACE_DIR, f"trace_{n}.txt"))}
    checks, recomputed = check_all(data, proto, feas, disk_sha)
    tests = []
    for name, fn in corruptions(secondary is not None):
        bad = copy.deepcopy(data)
        fn(bad)
        try:
            failed = [c["name"] for c in check_all(bad, proto, feas, disk_sha)[0] if not c["ok"]]
        except (KeyError, IndexError, TypeError, ZeroDivisionError) as exc:
            failed = [f"validator raised {type(exc).__name__}: {exc}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": len(failed), "first_failed": failed[:3]})
    result = {
        "validator": rel(os.path.abspath(__file__)), "evidence_label": "separately implemented local validation",
        "run_dir": rel(run_dir), "inputs": {rel(p): sha256(p) for p in files},
        "trace_files_rehashed": len(disk_sha),
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks_passed": sum(c["ok"] for c in checks), "checks_total": len(checks),
        "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
        "limits": [
            "Step-baseline runtimes are not in the outputs, so their trial counts and slowdowns are checked for range, "
            "for the unreached rule and against the secondary means, not recomputed from runtimes.",
            "The candidate rule keeps the first length per distinct period count, with the count taken as ceil(n / length); "
            "PROTOCOL.md does not name the count rounding.",
        ],
    }
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
    print(f"{result['checks_passed']} of {result['checks_total']} checks ok; "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected; passed={result['passed']}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for t in tests:
        if not t["rejected"]:
            print("NOT REJECTED", t["name"])
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
