"""Replay a necessary extension condition for every surviving six-set placement."""

import itertools
import json
import random
import time
from collections import Counter

import replay
from screen import LENGTHS, MASTER_SEED, MODULUS, NAMES, PHYSICAL_PATH, RESULTS
from screen import read_eyes, write_json
from support import SCHEDULES
from unknown_chart import OFFSET_CAP, replay_sets, residue_sets, strongest_six

TARGET = 40
SEED = MASTER_SEED + 4_000_000
TINY_CASES = 1024
if hasattr(int, "bit_count"):
    bit_count = int.bit_count
else:
    def bit_count(bits):
        return bin(bits).count("1")


def rotation_masks(values, modulus):
    support = sum(1 << value for value in values)
    full = (1 << modulus) - 1
    return [((support << offset) | (support >> (modulus - offset))) & full
            for offset in range(modulus)]


def absence_masks(values, modulus):
    return [sum(1 << x for x in range(modulus) if (x - offset) % modulus not in values)
            for offset in range(modulus)]


def extension_union(support, used, remaining, target):
    available = 0
    slack = target - bit_count(support)
    for translations in remaining:
        domain = 0
        for offset, shifted in enumerate(translations):
            slot = 1 << offset
            if not used & slot and bit_count(shifted & ~support) <= slack:
                domain |= slot
        if not domain:
            return "empty_domain"
        available |= domain
    return "too_few_offsets" if bit_count(available) < len(remaining) else "compatible"


def extension_absence(vacancies, used, remaining, need_absent):
    occupied_options = set()
    for omissions in remaining:
        options = {
            offset for offset in range(len(omissions))
            if offset not in used and bit_count(omissions[offset] & vacancies) >= need_absent
        }
        if not options:
            return "empty_domain"
        occupied_options.update(options)
    return "too_few_offsets" if len(occupied_options) < len(remaining) else "compatible"


def scan_union(selected, remaining, modulus, target):
    anchors = [rotation_masks(values, modulus) for values in selected]
    others = [rotation_masks(values, modulus) for values in remaining]
    attempts = 0
    outcomes = Counter()

    def visit(depth, used, support):
        nonlocal attempts
        if depth == len(anchors):
            result = extension_union(support, used, others, target)
            outcomes[result] += 1
            return "subset_compatible" if result == "compatible" else None
        for offset in range(1, modulus):
            slot = 1 << offset
            if used & slot:
                continue
            if attempts == OFFSET_CAP:
                return "capped"
            attempts += 1
            combined = support | anchors[depth][offset]
            if bit_count(combined) <= target:
                result = visit(depth + 1, used | slot, combined)
                if result:
                    return result
        return None

    initial = anchors[0][0]
    result = visit(1, 1, initial) if bit_count(initial) <= target else None
    return {"status": result or "rejected", "attempts": attempts, "anchor_leaves": dict(outcomes)}


def scan_absence(selected, remaining, modulus, target):
    anchor_absences = [absence_masks(values, modulus) for values in reversed(selected)]
    others = [absence_masks(values, modulus) for values in remaining]
    need_absent = modulus - target
    attempts = 0
    outcomes = Counter()
    initial = anchor_absences[0][0]
    stack = [(1, frozenset({0}), initial)] if bit_count(initial) >= need_absent else []
    while stack:
        depth, used, vacancies = stack.pop()
        if depth == len(anchor_absences):
            result = extension_absence(vacancies, used, others, need_absent)
            outcomes[result] += 1
            if result == "compatible":
                return {"status": "subset_compatible", "attempts": attempts,
                        "anchor_leaves": dict(outcomes)}
            continue
        for offset in range(1, modulus):
            if offset in used:
                continue
            if attempts == OFFSET_CAP:
                return {"status": "capped", "attempts": attempts, "anchor_leaves": dict(outcomes)}
            attempts += 1
            reduced = vacancies & anchor_absences[depth][offset]
            if bit_count(reduced) >= need_absent:
                stack.append((depth + 1, used | {offset}, reduced))
    return {"status": "rejected", "attempts": attempts, "anchor_leaves": dict(outcomes)}


def literal_oracle(anchors, remaining, modulus, target):
    outcomes = Counter()
    for coordinates in itertools.permutations(range(modulus), len(anchors)):
        occupied = set(coordinates)
        support = {(value + offset) % modulus
                   for values, offset in zip(anchors, coordinates) for value in values}
        if len(support) > target:
            continue
        domains = [
            {offset for offset in range(modulus) if offset not in occupied
             and len(support | {(x + offset) % modulus for x in values}) <= target}
            for values in remaining
        ]
        if not all(domains):
            outcomes["empty_domain"] += 1
        elif len(set().union(*domains)) < len(remaining):
            outcomes["too_few_offsets"] += 1
        else:
            outcomes["compatible"] += 1
    # Absolute assignments give one full orbit of modulus translations per leaf.
    assert all(value % modulus == 0 for value in outcomes.values())
    return {reason: value // modulus for reason, value in outcomes.items()}


def tiny_controls(rng):
    result_counts = Counter()
    for _ in range(TINY_CASES):
        modulus = 7
        target = rng.randrange(2, 6)
        shapes = [set(rng.sample(range(modulus), rng.randrange(1, 5))) for _ in range(modulus)]
        anchors, remaining = shapes[:3], shapes[3:]
        expected = literal_oracle(anchors, remaining, modulus, target)
        expected_status = "subset_compatible" if expected.get("compatible") else "rejected"
        for observed in (scan_union(anchors, remaining, modulus, target),
                         scan_absence(anchors, remaining, modulus, target)):
            assert observed["status"] == expected_status
            if expected_status == "rejected":
                assert observed["anchor_leaves"] == expected
        result_counts[expected_status] += 1
        result_counts["oracle_empty_domain_leaves"] += expected.get("empty_domain", 0)
        result_counts["oracle_too_few_offsets_leaves"] += expected.get("too_few_offsets", 0)
    assert all(result_counts[key] > 0 for key in ("rejected", "subset_compatible",
                                                 "oracle_too_few_offsets_leaves"))
    return dict(result_counts)


def split_supports(supports, anchors):
    other_labels = sorted(set(supports) - set(anchors), key=lambda x: (-len(supports[x]), x))
    return [supports[x] for x in anchors], [supports[y] for y in other_labels]


def full_controls(rng):
    for steps in SCHEDULES.values():
        phase = rng.randrange(len(steps))
        wheel = rng.sample(range(MODULUS), MODULUS)
        palette = rng.sample(range(MODULUS), TARGET)
        bodies = [
            [wheel[(palette[t % TARGET] + replay.prefix(steps, t, phase)) % MODULUS]
             for t in range(length - 1)]
            for length in LENGTHS
        ]
        raw = residue_sets(bodies, steps, phase)
        labels = strongest_six(raw)
        _, others = split_supports(raw, labels)
        for pivot in (labels[0], labels[-1]):
            offsets = [(wheel.index(x) - wheel.index(pivot)) % MODULUS for x in labels]
            support = {(r + offset) % MODULUS for offset, y in zip(offsets, labels) for r in raw[y]}
            assert len(support) <= TARGET
            membership = sum(1 << r for r in support)
            used = set(offsets)
            assert extension_union(membership, sum(1 << x for x in used),
                                   [rotation_masks(values, MODULUS) for values in others],
                                   TARGET) == "compatible"
            vacancies = ((1 << MODULUS) - 1) ^ membership
            assert extension_absence(vacancies, used,
                                     [absence_masks(values, MODULUS) for values in others],
                                     MODULUS - TARGET) == "compatible"
    return len(SCHEDULES)


def eye_extension():
    earlier = json.loads((RESULTS / "unknown_chart.json").read_text(encoding="utf-8"))
    cases = [row for row in earlier["eye_results"]
             if row["six_set"][str(TARGET)]["status"] == "subset_compatible"]
    assert len(cases) == 12
    eyes, _, _ = read_eyes()
    panels = replay.physical_panels(PHYSICAL_PATH)
    bodies = [eyes[name][1:] for name in NAMES]
    reference = [panels[name][2:] for name in NAMES]
    output = []
    for case in cases:
        name, phase = case["schedule"], case["phase"]
        steps = SCHEDULES[name]
        supports = residue_sets(bodies, steps, phase)
        independent = replay_sets(reference, steps, phase)
        assert supports == independent
        anchors = strongest_six(supports)
        assert anchors == case["labels_in_proof"]
        assert [sorted(supports[x]) for x in anchors] == case["negative_clock_supports"]
        selected, rest = split_supports(supports, anchors)
        union_route = scan_union(selected, rest, MODULUS, TARGET)
        selected, rest = split_supports(independent, anchors)
        absence_route = scan_absence(selected, rest, MODULUS, TARGET)
        verdicts = {union_route["status"], absence_route["status"]}
        assert len(verdicts) == 1 or "capped" in verdicts
        if verdicts == {"rejected"}:
            assert union_route["anchor_leaves"] == absence_route["anchor_leaves"]
        output.append({
            "schedule": name, "phase": phase, "status": "capped" if "capped" in verdicts else verdicts.pop(),
            "remaining_labels": len(rest), "union": union_route, "absence": absence_route,
        })
    return output


def main():
    t0 = time.perf_counter()
    rng = random.Random(SEED)
    controls = tiny_controls(rng)
    full = full_controls(rng)
    rows = eye_extension()
    counts = dict(Counter(r["status"] for r in rows))
    receipt = {
        "command": "python3 -B scripts/work/W066/extend_support.py",
        "target": TARGET, "control_seed": SEED, "tiny_controls": controls,
        "supplied_wheel_placements": full, "eye_phases": len(rows), "eye_results": rows,
        "status_counts": counts, "attempt_cap_per_phase_per_route": OFFSET_CAP,
        "elapsed_seconds": time.perf_counter() - t0,
    }
    write_json(RESULTS / "extension.json", receipt)
    print(f"Extension result: {counts}")


if __name__ == "__main__":
    main()
