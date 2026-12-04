"""Rank every admitted W197 hypothesis using the same finite chart search."""

import argparse
import math
import random
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from time import perf_counter, process_time

import cue_tables as grid
import endpoint_screen as model
from audit import literal_source, mismatch_counts
from prior_audit import cue_weight
from source_bank import State, coordinate_problem, starting_digits
from support_search import acceptance, prior_by_support, sampled_change
from witness_weight import log_ratio, source_weight
from witnesses import complete, rows_from_jsonl
from joint import complete_chart

w177 = model.w177
INPUT = model.WORK / "equal_chart_challenges.json"
SOLVED = model.WORK / "equal_chart_solved.jsonl"
LOG = model.WORK / "equal_chart_cpu.jsonl"
SELECTED = model.WORK / "equal_chart_selected.json"
COHORTS = ("primary", *grid.COHORTS)
CHECKPOINTS = (0, 15000, 30000, 60000)
TEMPERATURES = [0.95 * (0.04 / 0.95) ** (i / 39) for i in range(40)]


def prepare():
    tasks, packet_keys, pins = [], [], {}
    for stem in COHORTS:
        files = model.paths(stem)
        sealed = w177.read(files["seal"])
        public = w177.read(files["public"])
        assert sealed["public"] == w177.digest(files["public"])
        assert sealed["protocol"] == model.protocol_pin()
        pins[stem] = {key: w177.digest(files[key]) for key in ("public", "seal")}
        for packet, predicted in zip(public, sealed["packets"]):
            assert packet["id"] == predicted["id"]
            mode = predicted["modes"]["tolerance2"]
            members = []
            allowed = [set(indices) for indices in mode["admitted"]]
            for setting, pairs in enumerate(predicted["table"]):
                for i, j in pairs:
                    if i not in allowed[0] or j not in allowed[1]:
                        continue
                    windows = [predicted["menus"][0][i], predicted["menus"][1][j]]
                    entry = {"id": len(tasks), "rows": packet["rows"], "periods": w177.PERIODS[setting],
                             "windows": windows, "cues": packet["lengths"],
                             "packet": [stem, packet["id"]]}
                    assert cue_weight(windows, packet["lengths"]) > 0
                    tasks.append(entry)
                    members.append(entry["id"])
            assert len(members) == sum(row["pairs"] for row in mode["endpoints"])
            packet_keys.append({"packet": [stem, packet["id"]], "branches": members})
    w177.write(INPUT, {"protocol": grid.section_pin(5), "pins": pins, "branches": tasks, "packets": packet_keys})
    return {"branches": len(tasks), "packets": len(packet_keys),
            "unpermitted_dual": sum(not p["branches"] for p in packet_keys)}


def weight_inputs(case):
    windows = case["windows"]
    widths = [w[2] for w in windows]
    offsets = [(w[0], w[0] + w[2]) for w in windows]
    cue = cue_weight(windows, case["cues"])
    prior = tuple(raw * cue for raw in prior_by_support(windows))

    @lru_cache(maxsize=None)
    def term(support, left, right):
        return prior[support] * (acceptance(widths[0], left) + acceptance(widths[1], right)) / 2

    def state_score(state):
        pairs = []
        for lo, hi in offsets:
            counts = Counter(state.codes[state.out_count + lo:state.out_count + hi])
            pairs.append(sum(n * (n - 1) // 2 for n in counts.values()))
        return term(state.unique[1], *pairs)

    return prior, state_score


def explore(case):
    index = case["id"]
    initial = complete(case, 202612032250000 + index, 202612032252000 + index)
    if initial["status"] != "witness":
        return {"id": index, "status": initial["status"], "initial": initial}
    periods = tuple(case["periods"])
    used, output, source = coordinate_problem(case["rows"], periods, case["windows"], 0, (1, 2))
    start = starting_digits(used, output, list(map(tuple, initial["chart"])))
    rng = random.Random(202612032254000 + index)
    prior, score = weight_inputs(case)
    best = start
    best_weight = score(State(output, source, start))
    assert best_weight > 0

    def snapshot(at):
        check = State(output, source, best)
        check.audit()
        assert check.unique[0] == len(output) and check.unique[1] <= 27
        assert score(check) == best_weight
        chart = complete_chart(used, [tuple(best[pos] for pos in term) for term in output])
        return {"at": at, "chart": chart, "support": check.unique[1],
                "weight": [str(best_weight.numerator), str(best_weight.denominator)]}

    snapshots = [snapshot(0)]
    moves = 0
    for _ in range(2):
        state = State(output, source, best)
        state.audit()
        for temperature in TEMPERATURES:
            for _ in range(750):
                changes = sampled_change(state, source, rng, moves % 5)
                moves += 1
                undo = {slot: state.colors[slot] for slot, digit in changes.items() if state.colors[slot] != digit}
                if undo:
                    old = state.unique[1]
                    for slot in undo:
                        state.set_digit(slot, changes[slot])
                    support = state.unique[1]
                    if state.unique[0] == len(output) and (
                            support <= old or rng.random() < math.exp((old - support) / temperature)):
                        if support <= 27 and prior[support] > best_weight:
                            current = score(state)
                            if current > best_weight:
                                best_weight = current
                                best = state.colors[:]
                    else:
                        for slot, digit in undo.items():
                            state.set_digit(slot, digit)
                if moves % 15000 == 0:
                    state.audit()
                    assert state.unique[0] == len(output)
                    if moves in CHECKPOINTS:
                        snapshots.append(snapshot(moves))
    assert moves == CHECKPOINTS[-1]
    return {"id": index, "status": "witness", "initial_proposals": initial["proposals"], "at": snapshots}


def solve():
    inputs = w177.read(INPUT)
    assert inputs["protocol"] == grid.section_pin(5)
    branches = inputs["branches"]
    pin = w177.digest(INPUT)
    existing = rows_from_jsonl(SOLVED)
    assert len(existing) <= len(branches)
    assert all(r["pin"] == pin and r["id"] == c["id"] for r, c in zip(existing, branches))
    remaining = 1800 - sum(log["cpu_seconds"] for log in rows_from_jsonl(LOG))
    if remaining <= 1:
        raise SystemExit("1,800-second cumulative chart comparison cap reached")

    def limit(_signal, _frame):
        raise SystemExit("1,800-second cumulative chart comparison cap reached")

    signal.signal(signal.SIGPROF, limit)
    signal.setitimer(signal.ITIMER_PROF, remaining - 0.5)
    started, wall = process_time(), perf_counter()
    count = len(existing)
    try:
        for case in branches[count:]:
            w177.append(SOLVED, {"pin": pin, **explore(case)})
            count += 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        receipt = {"done": count, "total": len(branches), "cpu_seconds": process_time() - started,
                   "wall_seconds": perf_counter() - wall}
        w177.append(LOG, receipt)
        print(w177.json.dumps(receipt))


def checked_weights(branch, witness):
    from fractions import Fraction

    if witness["status"] != "witness":
        return []
    windows = branch["windows"]
    cues = branch["cues"]
    out = []
    assert [r["at"] for r in witness["at"]] == list(CHECKPOINTS)
    for record in witness["at"]:
        source = literal_source(branch["rows"], branch["periods"], record["chart"])
        assert not any(mismatch_counts(source, windows))
        raw, first, left = source_weight(source, windows, 1)
        second_raw, second, _ = source_weight(source, windows, 2)
        assert raw == second_raw and left["support"] == record["support"]
        score = raw * (first + second) * cue_weight(windows, cues) / 2
        assert Fraction(*map(int, record["weight"])) == score
        assert not out or score >= out[-1]
        out.append(score)
    return out


def seal():
    """Seal maxima before loading any answer."""
    inputs = w177.read(INPUT)
    pin = w177.digest(INPUT)
    assert inputs["protocol"] == grid.section_pin(5)
    completed = rows_from_jsonl(SOLVED)
    weights = {}
    statuses = {}
    audit = Counter()
    for branch in inputs["branches"]:
        n = branch["id"]
        result = completed[n] if n < len(completed) else {"status": "unrun"}
        if n < len(completed):
            assert result["id"] == n and result["pin"] == pin
        statuses[n] = result["status"]
        weights[n] = checked_weights(branch, result)
        audit[result["status"]] += 1
    records = []
    for case in inputs["packets"]:
        candidates = case["branches"]
        decisions = []
        for j in range(len(CHECKPOINTS)):
            if not candidates or any(not weights[n] for n in candidates):
                decisions.append(None)
            else:
                best = max(weights[n][j] for n in candidates)
                top = [n for n in candidates if weights[n][j] == best]
                decisions.append(top[0] if len(top) == 1 else None)
        records.append({**case, "choices": decisions, "unknown": [n for n in candidates if not weights[n]]})
    pins = {"challenges": pin, "witnesses": w177.digest(SOLVED) if SOLVED.exists() else None}
    w177.write(SELECTED, {"protocol": grid.section_pin(5), "pins": pins,
                           "audit": audit, "packets": records})
    return {"branch_status": audit, "checkpoint_witnesses": sum(map(len, weights.values())),
            "sealed_sha256": w177.digest(SELECTED)}


def grade():
    public = w177.read(INPUT)
    outcomes = w177.read(SELECTED)
    assert outcomes["protocol"] == public["protocol"] == grid.section_pin(5)
    assert outcomes["pins"]["challenges"] == w177.digest(INPUT)
    assert outcomes["pins"]["witnesses"] == (w177.digest(SOLVED) if SOLVED.exists() else None)
    truth, original = {}, {}
    for cohort in COHORTS:
        files = model.paths(cohort)
        truth[cohort] = {p["id"]: p for p in w177.read(files["truth"])["packets"]}
        original[cohort] = {p["id"]: p for p in w177.read(files["seal"])["packets"]}
    branches = public["branches"]
    summary = {stem: {n: Counter() for n in CHECKPOINTS} for stem in COHORTS}
    base = Counter()
    records = defaultdict(list)
    for packet, answer in zip(public["packets"], outcomes["packets"]):
        assert packet["packet"] == answer["packet"] and packet["branches"] == answer["branches"]
        cohort, ident = packet["packet"]
        expected = truth[cohort][ident]
        period = expected["tuple_index"]
        is_plant = expected["arm"] == "two"
        w = expected["tracts"]
        baseline = original[cohort][ident]["modes"]["start"]
        base[cohort] += is_plant and baseline["periods"][2] == [period] and all(
            choice and choice[2] == window for choice, window in zip(baseline["choices"], w))
        selectors = []
        for step, branch_id in zip(CHECKPOINTS, answer["choices"]):
            call = branches[branch_id] if branch_id is not None else None
            if call is not None:
                assert branch_id in packet["branches"]
            exact = bool(is_plant and call and call["windows"] == w and call["periods"] == list(w177.PERIODS[period]))
            labels = summary[cohort][step]
            labels.update({expected["arm"] + "_total": 1, expected["arm"] + "_calls": bool(call),
                           "exact": exact, "unknown_packets": bool(answer["unknown"])})
            selectors.append({"branch": branch_id, "exact": exact})
        records[cohort].append({"packet": ident, "arm": expected["arm"], "proposals": selectors,
                                "unknown": answer["unknown"], "branches": packet["branches"]})
    passed = {cohort: score[60000]["exact"] >= max(36, base[cohort] + 12)
              and max(score[60000][arm + "_calls"] for arm in ("one", "renamed")) <= 4
              for cohort, score in summary.items()}
    for stem in COHORTS:
        w177.write(model.RESULTS / f"equal_chart_{stem}.json",
                   {"summary": summary[stem], "baseline_exact": base[stem], "passed": passed[stem],
                    "sealed_sha256": w177.digest(SELECTED), "records": records[stem]})
    return {"summary": summary, "baseline_exact": base, "passed": passed,
            "audit": outcomes["audit"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "seal", "grade"))
    args = parser.parse_args()
    task = {"prepare": prepare, "solve": solve, "seal": seal, "grade": grade}[args.stage]
    started = perf_counter()
    print(w177.json.dumps({"result": task(), "wall_seconds": perf_counter() - started}, indent=2))
