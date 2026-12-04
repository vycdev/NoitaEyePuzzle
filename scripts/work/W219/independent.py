"""A separate trie/equality proof replay and a matched-control coverage audit."""
import argparse
import itertools
import json
import os
import resource
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import shared as s
import check
from counterfactual import valid as w149_valid
from grade import W049
from projection_replay import projected
from replay import deterministic_model
from pysat.solvers import Glucose42


class EqualityLinks:
    """Describe the link using equality constraints between glyph classes."""

    def __init__(self, labels, top, solver):
        self.labels = labels
        self.top = top
        self.solver = solver
        self.cache = {}

    def fresh(self):
        self.top += 1
        return self.top

    def conjunction(self, terms):
        variable = self.fresh()
        for term in terms:
            self.solver.add_clause([-variable, term])
        self.solver.add_clause([variable, *(-term for term in terms)])
        return variable

    def equal(self, a, b):
        key = tuple(sorted((a, b)))
        if key not in self.cache:
            same = self.fresh()
            for cls in range(3):
                left, right = self.labels[a][cls], self.labels[b][cls]
                self.solver.add_clause([-left, -right, same])
                self.solver.add_clause([-same, -left, right])
            self.cache[key] = same
        return self.cache[key]

    def equal_pairs(self, triple):
        return [self.equal(a, b) for a, b in itertools.combinations(triple, 2)]

    def link(self, window):
        left, *middle, right = window
        left_equal = self.equal_pairs(left)
        right_equal = self.equal_pairs(right)
        must = []
        for equal_pairs in (left_equal, right_equal):
            # Two distinct same-class pairs would imply all three positions equal.
            all_distinct = self.conjunction([-value for value in equal_pairs])
            all_same = self.conjunction(equal_pairs)
            must.extend((-all_distinct, -all_same))
        for triple in middle:
            must.extend(-same for same in self.equal_pairs(triple))
        for equal, (cell, _) in zip(right_equal, itertools.combinations(right, 2)):
            for earlier in left:
                must.append(-self.conjunction([equal, self.equal(cell, earlier)]))
        return self.conjunction(must)


def query(solver, assumption, deadline):
    while process_time() < deadline:
        solver.conf_budget(300)
        result = solver.solve_limited(assumptions=[assumption])
        if result is not None and process_time() < deadline:
            return {True: "sat", False: "unsat"}[result]
    return "unknown"


def trie_batch(training, phase, windows, deadline):
    rows, clauses, _ = deterministic_model(s.SIZES, training, phase)
    with Glucose42(bootstrap_with=clauses) as solver:
        encoding = EqualityLinks(rows, solver.nof_vars(), solver)
        any_bad = -encoding.conjunction([encoding.link(window) for window in windows])
        outcome = query(solver, any_bad, deadline)
        if outcome != "sat":
            return {"status": outcome}
        model = {var for var in solver.get_model() if var > 0}
        chart = tuple(next(cls for cls, var in enumerate(row) if var in model) for row in rows)
        assert check.literal_legal_chart(s.SIZES, training, phase, chart)
        failures = [i for i, window in enumerate(windows) if not check.literal_link(chart, window)]
        assert failures
        return {"status": outcome, "chart": chart, "violations": failures}


def synthetics():
    from random import Random

    rng = Random(219141)
    size = (2, 2, 1)
    rows, clauses, _ = deterministic_model(size, [], 0)
    count = 0
    with Glucose42(bootstrap_with=clauses) as solver:
        encoding = EqualityLinks(rows, solver.nof_vars(), solver)
        pool = check.chart_pool(size)
        for length in (4, 6, 8, 10):
            for _ in range(48):
                window = tuple(tuple(rng.choices(range(sum(size)), k=3)) for _ in range(length))
                var = encoding.link(window)
                for chart in pool:
                    pins = [row[value] for row, value in zip(rows, chart)]
                    want = check.literal_link(chart, window)
                    assert solver.solve(assumptions=[*pins, var]) == want
                    assert solver.solve(assumptions=[*pins, -var]) == (not want)
                    count += 2
    return count


def role_profile(chart, window):
    """Quotient endpoint profiles by one simultaneous global class permutation."""
    left, right = (check.profile(chart, triple) for triple in (window[0], window[-1]))
    return min(tuple(left[c] for c in order) + tuple(right[c] for c in order)
               for order in itertools.permutations(range(3)))


def complete_score(body, phase, chart):
    return W049.score_body([chart[glyph] for glyph in body], phase)


def true_link(body, phase, chart, pair):
    first, last = (phase + 3 * index for index in pair)
    score = complete_score(body[first:last + 3], 0, chart)
    return w149_valid(score) and any(a == 0 and b == last - first for a, b, _, _ in score["links"])


def audit_case(task, truth, primary, deadline):
    training, arms = task["training"], task["arms"]
    phase, truth_chart = truth["phase"], truth["chart"]
    computed = {}
    windows = [s.queries(arms, alignment) for alignment in range(3)]
    result = {"literal": {}, "target_replay": {}, "projection_replay": []}
    for arm in s.ARMS:
        bodies = arms[arm]
        truths = [true_link(body, phase, truth_chart, pair) for body in bodies for pair in s.PAIRS]
        computed[arm] = truths
        breakdowns = [complete_score(body, phase, truth_chart) for body in bodies]
        result["literal"][arm] = {
            "registered_true": sum(truths),
            "whole_body_breaks": [sum(m != d for _, _, m, d in score["links"]) for score in breakdowns],
            "whole_body_invalid": sum(len(score["invalid"]) for score in breakdowns)}
        assert sum(truths) == (12 if arm == "plant" else 9)
        assert not result["literal"][arm]["whole_body_invalid"]
        assert all(w149_valid(score) == (arm == "plant") for score in breakdowns)

    direct = primary["methods"]["direct"]
    census = primary["methods"]["census"]
    literal_witnesses = 0
    for method in (direct, census):
        for row in method["phases"]:
            p = row["phase"]
            for witness in row.get("violations", []):
                chart = tuple(map(int, witness["chart"]))
                assert all(w149_valid(complete_score(body, p, chart)) for body in training)
                for idx in witness["violates"]:
                    serial, index = divmod(idx, 12)
                    slot, pair = divmod(index, 4)
                    assert not true_link(arms[s.ARMS[serial]][slot], p, chart, s.PAIRS[pair])
                    literal_witnesses += 1
    result["literal_refutations_replayed"] = literal_witnesses

    positive = [i for i, status in enumerate(direct["forecast"]) if status == "forced"]
    phase_rows = direct["phases"]
    wrong_phases_excluded = all(row["status"] == "unsat" for row in phase_rows if row["phase"] != phase)
    possible_phases = [phase] if wrong_phases_excluded else range(3)
    for serial, arm in enumerate(s.ARMS[1:], 1):
        preserved = [i for i in range(12)
                     if all(windows[p][i] == windows[p][serial * 12 + i] for p in possible_phases)]
        transfer = sorted(set(preserved).intersection(positive))
        assert all(computed[arm][i] for i in transfer)
        statuses = direct["forecast"][serial * 12:(serial + 1) * 12]
        assert all(statuses[i] != "counterexample" for i in transfer)
        result["literal"][arm].update(identical_windows=len(preserved),
                                      certified_by_transfer=transfer,
                                      sealed_unknown_despite_transfer=sum(statuses[i] == "unknown" for i in transfer))
    census_here, direct_here = census["phases"][phase], phase_rows[phase]
    unique = set(census_here.get("charts", []))
    unique.update(w["chart"] for w in direct_here.get("violations", []))
    if direct_here["witness"]:
        unique.add(direct_here["witness"])
    chart_rows = [tuple(map(int, chart)) for chart in sorted(unique)]
    ambiguous = {}
    for i in positive:
        if i >= 12 or i % 4 == 0:
            continue
        profiles = {}
        for chart in chart_rows:
            signature = str(role_profile(chart, windows[phase][i]))
            profiles.setdefault(signature, "".join(map(str, chart)))
        if len(profiles) > 1:
            ambiguous[i] = profiles
    result["forced_novel_role_ambiguity"] = ambiguous
    result["generating_phase_census_complete"] = census_here.get("census") == "complete"

    if positive and process_time() < deadline:
        result["target_replay"] = trie_batch(training, phase, [windows[phase][i] for i in positive],
                                             min(deadline, process_time() + 5.0))
        result["target_replay"]["count"] = len(positive)
    for row in phase_rows:
        if process_time() >= deadline:
            break
        if row["phase"] != phase and ["projection", "unsat"] in row["attempts"]:
            seconds = min(2.5, deadline - process_time())
            if seconds > 0.1:
                result["projection_replay"].append({"phase": row["phase"],
                    **projected(s.SIZES, training, row["phase"], seconds)})
    return result


def worker():
    from math import floor

    item = json.load(sys.stdin)
    # Subtract import CPU as well as previous worker CPU from the shared cap.
    limit = max(1, floor(60 - item["primary"]["cpu_seconds"]))
    resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))
    result = audit_case(item["task"], item["truth"], item["primary"],
                        59.0 - item["primary"]["cpu_seconds"])
    json.dump({"cpu_seconds": process_time(), **result}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, payload = pair
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    run = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(payload),
                         text=True, capture_output=True, env=env)
    if run.returncode in (-9, -24):
        return key, {"audit_hard_cap": True}
    if run.returncode:
        raise RuntimeError(f"Audit {key}: {run.returncode}\n{run.stderr}")
    return key, json.loads(run.stdout)


def main():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "independent_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    s.save(s.RESULTS / "independent_freeze.json", {"utc": s.utc(), "protocol": s.record(protocol),
           "source": s.record(s.HERE / "independent.py"),
           "primary_seal": s.record(s.RESULTS / "seal.json")})
    data = s.checked(s.GENERATED / "forecasts.json", s.load(s.RESULTS / "seal.json")["forecasts"])
    files = s.inputs()
    inputs = {k: s.checked(s.GENERATED / f"{k}.json", files[k]) for k in ("tasks", "answers")}
    packed = {key: {"task": inputs["tasks"][key], "truth": inputs["answers"][key], "primary": row}
              for key, row in data["packets"].items() if "methods" in row}
    tiny = synthetics()
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(pool.map(run_job, packed.items()))
    totals = Counter()
    for row in rows.values():
        if row.get("audit_hard_cap"):
            totals["audit_hard_cap"] += 1
            continue
        totals["audited"] += 1
        totals["literal_refutations_replayed"] += row["literal_refutations_replayed"]
        totals["role_ambiguous_novel_forced"] += len(row["forced_novel_role_ambiguity"])
        totals["role_ambiguous_packets"] += bool(row["forced_novel_role_ambiguity"])
        if row["target_replay"]:
            status = row["target_replay"]["status"]
            totals[f"target_{status}_packets"] += 1
            totals[f"target_{status}_links"] += row["target_replay"]["count"]
        for projection in row["projection_replay"]:
            totals["projection_" + projection["status"]] += 1
        for arm, metrics in row["literal"].items():
            totals[f"{arm}_oracle_links"] += metrics["registered_true"]
            totals[f"{arm}_oracle_pass"] += metrics["registered_true"] >= 8
            if arm != "plant":
                totals[f"{arm}_confirmed_transfer"] += len(metrics["certified_by_transfer"])
                totals[f"{arm}_transfer_pass"] += len(metrics["certified_by_transfer"]) >= 8
    s.save(s.RESULTS / "independent.json", {"began": start, "ended": s.utc(),
           "wall_seconds": perf_counter() - wall, "tiny_polarity_checks": tiny,
           "totals": dict(totals), "packets": rows})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "worker"))
    {"run": main, "worker": worker}[parser.parse_args().stage]()
