"""Verify when one differing read or a shifted schedule keeps the wire invariant."""

import argparse
import collections
import hashlib
from pathlib import Path

from anchor_selection import load_inputs
from anchors import extend, rejection_slots, trace
from atlas import pair_catalog
from common import KNOWN, SIZE, Budget, checked_load, codes, file_pin, load, oracle, save, verified_menu
from datasets import ENDPOINTS, WITNESSES, reference_cases
from physical import literal_map
from replay import complete_deck
from study import BULK, NOTE, RESULTS, pins


def single_edit(case, menu, budget):
    width = case["horizon"]
    actual, wrong = [codes(case[key][:width]) for key in ("actual", "wrong")]
    edits = [i for i, (a, b) in enumerate(zip(actual, wrong)) if a != b]
    if len(edits) != 1:
        return None
    edit = edits[0]
    count = 0
    full_support = collections.Counter()
    finite_support = collections.Counter()
    for schedule in menu:
        budget.check()
        a, b, depth = schedule
        prefix, previous = oracle.trace(actual[:edit], range(SIZE), schedule)
        p, q = (a * actual[edit] + b) % SIZE, (a * wrong[edit] + b) % SIZE
        current_a, tape_a = oracle.trace(actual[edit:edit + 1], previous, schedule)
        current_b, tape_b = oracle.trace(wrong[edit:edit + 1], previous, schedule)
        mapping = dict(zip(tape_b, tape_a))
        assert mapping[current_b[0]] == current_a[0]
        assert current_a[0] == tape_a[depth] and current_b[0] == tape_b[depth]
        support = {s for s, t in mapping.items() if s != t}
        assert support == set(previous[min(p, q):max(p, q) + 1])
        full_support[len(support)] += 1
        actual_ids = trace(actual, schedule)
        wrong_ids = trace(wrong, schedule)
        assert actual_ids[:edit] == wrong_ids[:edit] == prefix
        assert [mapping[slot] for slot in wrong_ids[edit:]] == actual_ids[edit:]
        parent = {slot: slot for slot in prefix}
        predicted = extend(parent, ((slot, mapping[slot]) for slot in wrong_ids[edit:]))
        independent = literal_map(wrong_ids, actual_ids)
        assert independent == predicted
        if independent is not None:
            count += 1
            finite_support[len(rejection_slots(independent, range(SIZE)))] += 1
    return {"case": case["index"], "horizon": width, "edit_one_based": edit + 1,
            "matching_schedules": count, "full_support_histogram": dict(full_support),
            "finite_support_histogram": dict(finite_support)}


def translate(parent, base, candidate, tokens):
    a, b, depth = base
    new_a, new_b, new_depth = candidate
    shift = new_depth - depth
    if a != new_a or not shift:
        return None
    ranks = {(a * p + b) % SIZE for p in tokens}
    if any((new_a * p + new_b) % SIZE != (a * p + b) % SIZE + shift for p in tokens):
        return None
    left, right = min(ranks | {depth}), max(ranks | {depth})
    assert 0 <= left + shift <= right + shift < SIZE
    deck = complete_deck((s + shift, parent[s], None) for s in range(left, right + 1))
    return deck


def shifts(packet, answer, record, menu, budget):
    true = answer["actual_index"]
    planted_index = answer["planted"]
    fitted = record["base"]["schedules"][1 - true]
    assert planted_index in fitted
    schedule = menu[planted_index]
    horizon, target = packet["targets"][-1]
    source = packet["candidates"][1 - true][:horizon]
    failed, named = oracle.scan([*packet["cribs"], source], [*packet["calibration"], target], schedule, SIZE)
    assert failed is None
    parent = complete_deck(named)
    counts = collections.Counter()
    for candidate in fitted:
        budget.check()
        if candidate == planted_index:
            continue
        counts["alternatives"] += 1
        if record["chron4"] is not None and candidate not in record["chron4"]["schedules"][1 - true]:
            counts["absolute_chron4_removed"] += 1
        earlier_map = None
        for width in (24, 48):
            calibration = [text[:width] for text in answer["body_codes"][:-1]]
            corpus = [*calibration, source]
            tokens = {x for row in corpus for x in row}
            alternative = translate(parent, schedule, menu[candidate], tokens)
            if alternative is None:
                continue
            first = [oracle.trace(row, parent, schedule)[0] for row in corpus]
            second = [oracle.trace(row, alternative, menu[candidate])[0] for row in corpus]
            assert first == second and second[-1] == target
            assert [row[:KNOWN] for row in second[:-1]] == packet["calibration"]
            if width == 48:
                assert earlier_map is not None
            earlier_map = alternative
            counts[f"translated_{width}"] += 1
            counts["verified_cells"] += sum(map(len, corpus))
            if record["chron4"] is not None and candidate not in record["chron4"]["schedules"][1 - true]:
                counts[f"translated_{width}_removed_by_absolute"] += 1
    return counts


def main(utc):
    budget = Budget(limit=96)
    menu = verified_menu("FI30")
    _, _, cases = reference_cases(load(WITNESSES), load(ENDPOINTS), menu)
    theory = []
    for case in pair_catalog(cases):
        try:
            item = single_edit(case, menu, budget)
        except TimeoutError:
            break
        if item is not None:
            theory.append(item)
    panels = {}
    for kind in ("history", "transfer"):
        made, sealed, audited, packets = load_inputs(kind)
        forecasts = checked_load(BULK / f"{kind}-sealed.json.gz", sealed["seal"])
        answers = checked_load(BULK / f"{kind}-reveal.json.gz", made["reveal"])["answers"]
        counts = collections.Counter()
        for answer in answers:
            name = answer["id"]
            if name not in audited:
                continue
            try:
                budget.check()
                horizon = str(packets[name]["targets"][-1][0])
                counts.update(shifts(packets[name], answer, forecasts[name][horizon], menu, budget))
            except TimeoutError:
                break
            counts["completed"] += 1
        panels[kind] = {"expected": len(audited), "counts": dict(counts)}
    fixed = NOTE.read_text().split("### Follow-up 9", 1)[1].split("\n## Limits", 1)[0]
    save(RESULTS / "alias_geometry.json", {
        "utc": utc, "theory": theory, "panels": panels, "expected_single_edit_cases": 3,
        "protocol": hashlib.sha256(fixed.encode()).hexdigest(), "shared": pins(),
        "program": file_pin(Path(__file__)), "cpu_seconds": budget.elapsed,
    })
    print(f"Checked {len(theory)} single-edit pairs and {sum(p['counts'].get('completed', 0) for p in panels.values())} packets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
