"""Measure chart ambiguity at the disclosed generating phase, with no phase credit."""

import argparse
import itertools
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import numpy as np

import work as w
import check
import independent as ind
import verify
import shared as s
import solve
from experiment import canonical, tiny_cases

CAP = 55
MAX_CHARTS = 512


def neighborhood(root):
    root = np.asarray(root, dtype=np.int8)
    pools = [np.flatnonzero(root == cls) for cls in range(3)]
    edge_pairs = np.concatenate([
        np.array(list(itertools.product(pools[a], pools[b])))
        for a, b in itertools.combinations(range(3), 2)
    ])
    cycles = np.array(list(itertools.product(*pools)))
    charts = np.repeat(root[None], 1 + len(edge_pairs) + 2 * len(cycles), axis=0)
    pairs = slice(1, 1 + len(edge_pairs))
    charts[pairs][np.arange(len(edge_pairs))[:, None], edge_pairs] = root[edge_pairs[:, ::-1]]
    for i, order in enumerate(((1, 2, 0), (2, 0, 1))):
        begin = pairs.stop + i * len(cycles)
        rows = charts[begin:begin + len(cycles)]
        rows[np.arange(len(cycles))[:, None], cycles] = root[cycles[:, order]]
    return charts


def prefix_filter(charts, bodies, phase):
    """Filter exact initial-state existence using per-class prefix count drifts."""
    palette = np.eye(3, dtype=np.int16)
    for body in bodies:
        stop = phase + 3 * ((len(body) - phase) // 3)
        if stop <= phase:
            continue
        triples = np.array(body[phase:stop]).reshape(-1, 3)
        counts = palette[charts[:, triples]].sum(axis=2, dtype=np.int16)
        drift = np.cumsum(counts - 1, axis=1, dtype=np.int16)
        high = np.maximum(0, drift.max(axis=1))
        low = np.minimum(0, drift.min(axis=1))
        keep = (high - low <= 1).all(axis=1) & (high.sum(axis=1) <= 1)
        charts = charts[keep]
        if not len(charts):
            break
    return charts


def tiny():
    counts = Counter()
    for sizes, training in tiny_cases():
        pool = check.chart_pool(sizes)
        for p in range(3):
            selected = {tuple(c) for c in prefix_filter(np.asarray(pool, dtype=np.int8), training, p)}
            expected = {c for c in pool if check.literal_legal_chart(sizes, training, p, c)}
            assert selected == expected
            counts["prefix_oracle_comparisons"] += len(pool)
    for sizes in ((1, 1, 1), (2, 2, 1), (2, 2, 2), (3, 3, 2)):
        balanced = [chart for chart in itertools.product(range(3), repeat=sum(sizes))
                    if check.balanced(chart, sizes)]
        for root in check.chart_pool(sizes):
            got = {tuple(c) for c in neighborhood(root)}
            want = {c for c in balanced if sum(a != b for a, b in zip(c, root)) <= 3}
            assert got == want
            counts["neighborhood_oracle_comparisons"] += len(balanced)
    return dict(counts)


def chart_text(chart):
    return "".join(map(str, chart))


def decision(solver, deadline):
    active = solver.nof_vars() + 1
    solver.add_clause([active])
    return ind.query(solver, active, deadline)


def enumerate_other(training, phase, neighbor_charts):
    labels, clauses, _ = ind.deterministic_model(s.SIZES, training, phase)
    added = []
    with ind.Glucose42(bootstrap_with=clauses) as solver:
        for chart in neighbor_charts:
            solver.add_clause([-row[int(cls)] for row, cls in zip(labels, chart)])
        while len(neighbor_charts) + len(added) < MAX_CHARTS:
            status = decision(solver, 38.7)
            if status != "sat":
                return status, added
            positives = set(solver.get_model())
            chart = tuple(next(cls for cls, var in enumerate(row) if var in positives) for row in labels)
            assert check.literal_legal_chart(s.SIZES, training, phase, chart)
            added.append(chart_text(chart))
            solver.add_clause([-row[cls] for row, cls in zip(labels, chart)])
    return "limit", added


def replay_exhaustion(training, phase, excluded):
    labels, clauses, _ = solve.sat_search.model(s.SIZES, training, phase)
    with solve.w149.solver_for(clauses) as solver:
        for chart in excluded:
            solver.add_clause([-row[int(cls)] for row, cls in zip(labels, chart)])
        return solve.full_status(solver, labels, CAP - 0.3)


def child():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP))
    payload = json.load(sys.stdin)
    training, arms = payload["training"], payload["arms"]
    root, phase = tuple(payload["root"]), payload["phase"]
    assert check.literal_legal_chart(s.SIZES, training, phase, root)
    charts = neighborhood(root)
    total = len(charts)
    assert total == 44633
    neighbors = set()
    for start in range(0, total, 256):
        for row in prefix_filter(charts[start:start+256], training, phase):
            chart = canonical(row)
            assert check.literal_legal_chart(s.SIZES, training, phase, chart)
            neighbors.add(chart_text(chart))
    assert chart_text(root) in neighbors
    near = sorted(neighbors)
    remaining_status, further = enumerate_other(training, phase, near)
    exact = sorted(neighbors | set(further))
    assert len(exact) == len(near) + len(further)
    if remaining_status == "unsat":
        independent, witness = replay_exhaustion(training, phase, exact)
        assert independent != "sat", witness
    else:
        independent = "not_applicable"
    windows = verify.direct_windows(arms, phase)
    variation = {}
    profiles = {}
    known = [check.literal_link(root, win) for win in windows]
    for encoding in exact:
        chart = tuple(map(int, encoding))
        values = [check.literal_link(chart, win) for win in windows]
        literal = [ind.true_link(body, phase, chart, pair)
                   for arm in s.ARMS for body in arms[arm] for pair in s.PAIRS]
        assert values == literal
        for i, (base, observed) in enumerate(zip(known, values)):
            if base != observed:
                variation.setdefault(i, encoding)
            if i < 12:
                profiles.setdefault(i, set()).add(ind.role_profile(chart, windows[i]))
    json.dump({"cpu_seconds": process_time(), "phase": phase, "proposals": total,
               "neighbors": near, "further": further, "outside": remaining_status,
               "replay": independent, "opposite_witness": variation,
               "plant_role_counts": [len(profiles[i]) for i in range(12)]},
              sys.stdout, separators=(",", ":"))


def run_packet(item):
    key, payload = item
    result = w.launch("child", payload, CAP, script=w.HERE / "census.py")
    print(f"Census {key}: {result.get('outside', 'hard_cap')} in {result['cpu_seconds']:.2f} CPU s", flush=True)
    return key, result


def census():
    begin, wall = s.utc(), perf_counter()
    files = w.inputs()
    tasks, truth = [s.checked(w.bulk(name), files[name]) for name in ("tasks", "answers")]
    sealed = w.forecasts()
    protocol = w.GENERATED / "census_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    s.save(w.receipt("census_freeze"), {
        "utc": begin, "note": s.record(protocol), "source": s.record(w.HERE / "census.py"),
        "forecast_seal": s.record(w.receipt("seal")), "cap": CAP, "maximum_charts": MAX_CHARTS,
    })
    validation = tiny()
    jobs = {key: {**task, "serial": int(key), "phase": truth[key]["phase"],
                   "root": canonical(truth[key]["chart"])}
            for key, task in tasks.items() if task is not None}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_packet, jobs.items()))
    totals = Counter()
    for key, row in results.items():
        if row.get("hard_cap"):
            totals["hard_caps"] += 1
            continue
        phase = row["phase"]
        checkouts = set(map(int, row["opposite_witness"]))
        plant = sum(i < 12 for i in checkouts)
        totals["neighbor_candidates"] += row["proposals"]
        totals["neighbor_legal"] += len(row["neighbors"])
        totals["outside_witnesses"] += len(row["further"])
        totals[f"census_{row['outside']}"] += 1
        totals["replayed_complete"] += row["replay"] == "unsat"
        totals["alternative_chart_packets"] += len(row["neighbors"]) + len(row["further"]) > 1
        totals["plant_variable"] += plant
        totals["proven_below_eight"] += plant >= 5
        row["plant_true_ceiling"] = 12 - plant
        if row["outside"] == "unsat":
            totals["complete_with_eight"] += row["plant_true_ceiling"] >= 8
            for i, arm in enumerate(s.ARMS):
                totals[f"complete_{arm}_variable"] += sum(i*12 <= k < (i+1)*12 for k in checkouts)
        for mode in w.METHODS:
            original = sealed["packets"][key][mode]
            if original.get("hard_cap"):
                continue
            assert not any(original["predictions"][i] in ("forced_true", "forced_false") for i in checkouts)
            excluded = all(p == phase or modal["status"] == "unsat"
                           for p, modal in enumerate(original["phases"]))
            totals[f"{mode}_phase_excluded_and_census_complete"] += excluded and row["outside"] == "unsat"
    s.save(w.receipt("census"), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                                "counts": dict(totals), "tiny": validation, "packets": results})
    print(dict(totals), validation, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "child"))
    {"run": census, "child": child}[parser.parse_args().stage]()
