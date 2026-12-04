"""Compare absolute slot names with sparse independent calibration coordinates."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

from anchors import close, consensus, constraints, extend, trace
from common import HOLD, KNOWN, SIZE, Budget, checked_load, file_pin, load, oracle, save, verified_menu
from evaluate import forecast_counts
from physical import collapse, literal_map, literal_witness
from anchor_selection import load_inputs
from study import BULK, NOTE, RESULTS, pins, time_fields


ARMS = ("sparse4", "full48")
BUDGETS = {"prepare": 50, "seal": 105, "audit": 205, "score": 236}


def input_pin():
    fixed = NOTE.read_text().split("### Follow-up 6", 1)[1].split("\n### Follow-up 7", 1)[0]
    return {"protocol": hashlib.sha256(fixed.encode()).hexdigest(), "shared": pins(),
            "code": file_pin(Path(__file__)), "selectors": file_pin(Path(__file__).with_name("anchor_selection.py"))}


def load_previous(stage):
    previous = load(BULK / f"coordinate-{stage}.json")
    rows = checked_load(BULK / f"coordinate-{stage}-rows.json.gz", previous["rows"])
    return previous, rows


def write(stage, utc, previous, rows, budget):
    path = BULK / f"coordinate-{stage}-rows.json.gz"
    save(path, rows)
    save(BULK / f"coordinate-{stage}.json", {
        "utc": utc, "input": file_pin(BULK / f"coordinate-{previous}.json") if previous else input_pin(),
        "rows": file_pin(path), "completed": len(rows), **time_fields(budget),
    })
    print(f"Coordinates {stage}: {len(rows)} packets, {budget.elapsed:.2f} CPU seconds", flush=True)


def prepare(utc):
    budget = Budget(limit=BUDGETS["prepare"])
    rows = {}
    for kind in ("history", "transfer"):
        prepared, _, audited, _ = load_inputs(kind)
        reveal = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])
        for answer in reveal["answers"]:
            answer_id = answer["id"]
            if answer_id not in audited:
                continue
            try:
                budget.check()
            except TimeoutError:
                break
            observed = answer["selection"]["reachable"]
            cal = [row[:48] for row in answer["body_codes"][:-1]]
            wire = [row[:48] for row in answer["glyphs"][:-1]]
            rows[answer_id] = {
                "calibration48": cal, "observed48": wire,
                "sparse": [[body, cell, glyph] for _, glyph, body, cell in observed[:4]],
                "absolute_reachable": [[slot, glyph] for slot, glyph, _, _ in observed],
            }
    write("prepare", utc, None, rows, budget)


def fit(packet, supply, menu):
    horizon, wire = packet["targets"][-1]
    fits = {idx: dict(v) for idx, v in packet["fits"]}
    candidates = list(constraints(packet["candidates"], wire, fits, menu))
    states = {}
    for index, _, _, _ in candidates:
        if index not in states:
            states[index] = [trace(tokens, menu[index]) for tokens in supply["calibration48"]]
    arms = {}
    for arm in ARMS:
        if arm == "sparse4" and len(supply["sparse"]) < 4:
            arms[arm] = None
            continue
        schedules, projections = [[], []], [[], []]
        for index, label, base, tail in candidates:
            state = states[index]
            if arm == "sparse4":
                observations = [(state[body][cell], glyph) for body, cell, glyph in supply["sparse"]]
            else:
                observations = [pair for ids, glyphs in zip(state, supply["observed48"])
                                for pair in zip(ids[KNOWN:], glyphs[KNOWN:])]
            after = extend(base, observations)
            if after is not None:
                schedules[label].append(index)
                labels = close(after)
                projections[label].append([labels.get(slot) for slot in tail])
        arms[arm] = {"schedules": schedules,
                     "candidate_consensus": [consensus(rows) for rows in projections],
                     "joint_consensus": consensus([*projections[0], *projections[1]])}
    cuts = [{}, {}]
    for index, label, base, _ in candidates:
        cuts[label][str(index)] = next((i for i, pair in enumerate(supply["absolute_reachable"], 1)
                                        if extend(base, [pair]) is None), None)
    return {"coordinate_arms": arms, "absolute_cut_per_schedule": cuts}


def seal(utc):
    prep, supplied = load_previous("prepare")
    assert prep["input"] == input_pin()
    budget = Budget(used=prep["used_cpu_seconds"], limit=BUDGETS["seal"])
    rows = {}
    menu = verified_menu("FI30")
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for name, packet in packets.items():
            if name not in supplied:
                continue
            try:
                budget.check()
                rows[name] = fit(packet, supplied[name], menu)
            except TimeoutError:
                break
    write("seal", utc, "prepare", rows, budget)


def map_pairs(pairs):
    return literal_map(*zip(*pairs))


def verify(packet, supply, row, menu, budget):
    horizon, wire = packet["targets"][-1]
    cribs, calibration = packet["cribs"], packet["calibration"]
    counts = Counter()
    observed = {"sparse4": [[], []], "full48": [[], []]}
    alive = {"sparse4": [[], []], "full48": [[], []]}
    checked = [{}, {}]
    for index, _ in packet["fits"]:
        budget.check()
        schedule = menu[index]
        failed, linked = oracle.scan(cribs, calibration, schedule, SIZE)
        assert failed is None
        reach = [oracle.trace(text, range(SIZE), schedule)[0] for text in supply["calibration48"]]
        for label, candidate in enumerate(packet["candidates"]):
            ids = oracle.trace(candidate[:horizon + HOLD], range(SIZE), schedule)[0]
            base = [*zip(ids[:horizon], wire), *(entry[:2] for entry in linked)]
            base_map = map_pairs(base)
            if base_map is None:
                continue
            absolute = supply["absolute_reachable"]
            first = row["absolute_cut_per_schedule"][label][str(index)]
            previous = absolute if first is None else absolute[:first - 1]
            named = map_pairs([*base, *previous])
            assert named is not None
            literal_witness(cribs, calibration, candidate, wire, schedule, ids, named, counts)
            if first is not None:
                assert map_pairs([*base, *absolute[:first]]) is None
            checked[label][str(index)] = first
            for arm, arm_row in row["coordinate_arms"].items():
                if arm_row is None:
                    continue
                if arm == "sparse4":
                    supplied = [(reach[b][c], g) for b, c, g in supply["sparse"]]
                else:
                    supplied = [pair for r, emitted in zip(reach, supply["observed48"]) for pair in zip(r, emitted)]
                named = map_pairs([*base, *supplied])
                if named is not None:
                    deck = complete_for_labels(named)
                    replayed = [oracle.trace(tokens, deck, schedule)[0] for tokens in supply["calibration48"]]
                    if arm == "sparse4":
                        assert all(replayed[b][c] == g for b, c, g in supply["sparse"])
                    else:
                        assert replayed == supply["observed48"]
                    alive[arm][label].append(index)
                    observed[arm][label].append(
                        literal_witness(cribs, calibration, candidate, wire, schedule, ids, named, counts))
    assert checked == row["absolute_cut_per_schedule"]
    for arm, arm_row in row["coordinate_arms"].items():
        if arm_row is not None:
            assert arm_row == {"schedules": alive[arm],
                               "candidate_consensus": [collapse(group) for group in observed[arm]],
                               "joint_consensus": collapse([*observed[arm][0], *observed[arm][1]])}
    return dict(counts)


def complete_for_labels(named):
    unused = iter(sorted(set(range(SIZE)) - set(named.values())))
    return [named[i] if i in named else next(unused) for i in range(SIZE)]


def audit(utc):
    sealed, rows = load_previous("seal")
    _, supplied = load_previous("prepare")
    budget = Budget(used=sealed["used_cpu_seconds"], limit=BUDGETS["audit"])
    menu = verified_menu("FI30")
    checked = {}
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for name, packet in packets.items():
            if name not in rows:
                continue
            try:
                budget.check()
                checked[name] = verify(packet, supplied[name], rows[name], menu, budget)
            except TimeoutError:
                break
    write("audit", utc, "seal", checked, budget)


def collect(rows, hold, true, planted, fixed, available, totals):
    wrong = 1 - true
    dose = rows["absolute_cut_per_schedule"][wrong].values()
    if not dose:
        first = 0
    else:
        first = max(dose) if all(value is not None for value in dose) else None
    totals["absolute_minimum"][str(first)] += 1
    for count in (2, 4, 8, 12, 16):
        totals["absolute_budget"][str(count)] += first is not None and first <= count
    totals["absolute_budget"]["all"] += first is not None and first <= available
    sparse = rows["coordinate_arms"]["sparse4"]
    full = rows["coordinate_arms"]["full48"]
    if sparse is not None:
        assert fixed is not None
        for label in (true, wrong):
            assert (planted in fixed["schedules"][label]) == (planted in sparse["schedules"][label])
            assert set(full["schedules"][label]) <= set(sparse["schedules"][label])
        left, right = bool(fixed["schedules"][wrong]), bool(sparse["schedules"][wrong])
        totals["same_four_observations"][f"absolute_{int(left)}_coordinate_{int(right)}"] += 1
    for arm, record in rows["coordinate_arms"].items():
        if record is None:
            continue
        assert planted in record["schedules"][true]
        extras = totals[arm]
        extras["complete"] += 1
        extras["false_unique"] += bool(record["schedules"][wrong])
        extras["correct_unique"] += not record["schedules"][wrong]
        extras["wrong_schedule_witnesses"] += len(record["schedules"][wrong])
        extras["planted_wrong_still_present"] += planted in record["schedules"][wrong]
        correct_joint, bad_joint = forecast_counts(record["joint_consensus"], hold)
        extras["correct_joint_forecasts"] += correct_joint
        extras["wrong_joint_forecasts"] += bad_joint
        correct, bad = forecast_counts(record["candidate_consensus"][wrong], hold)
        extras["correct_missing_forecasts"] += correct
        extras["wrong_missing_forecasts"] += bad


def score(utc):
    previous, checks = load_previous("audit")
    sealed, rows = load_previous("seal")
    prep, supplied = load_previous("prepare")
    assert previous["input"] == file_pin(BULK / "coordinate-seal.json")
    assert sealed["input"] == file_pin(BULK / "coordinate-prepare.json")
    budget = Budget(used=previous["used_cpu_seconds"], limit=BUDGETS["score"])
    output = {}
    for kind in ("history", "transfer"):
        prepared, fitted, _, packets = load_inputs(kind)
        old = checked_load(BULK / f"{kind}-sealed.json.gz", fitted["seal"])
        reveal = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])
        totals = {key: Counter() for key in ("absolute_minimum", "absolute_budget", "same_four_observations",
                                             "sparse4", "full48", "independent_replay")}
        output[kind] = {"planned": len(reveal["answers"]), "packets": 0, "totals": totals}
        for answer in reveal["answers"]:
            name = answer["id"]
            if name not in checks:
                continue
            try:
                budget.check()
            except TimeoutError:
                break
            horizon, _ = packets[name]["targets"][-1]
            hold = answer["glyphs"][-1][horizon:horizon + HOLD]
            collect(rows[name], hold, answer["actual_index"], answer["planted"], old[name][str(horizon)]["chron4"],
                    len(supplied[name]["absolute_reachable"]), totals)
            totals["independent_replay"].update(checks[name])
            output[kind]["packets"] += 1
    save(RESULTS / "coordinate.json", {
        "utc": utc, "config": prep["input"], "sealed": sealed, "replay": previous,
        "panels": output, **time_fields(budget),
    })
    print(f"Coordinate comparison scored {sum(row['packets'] for row in output.values())} packets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "seal", "audit", "score"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.utc)
