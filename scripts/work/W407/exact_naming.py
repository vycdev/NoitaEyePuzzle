"""Exhaust the remaining common-repertoire feasibility cases without decoding."""

import itertools
import json
import random
import time
from collections import Counter
from functools import lru_cache

from bounds import SIZE, plaintext_ranks
from common_naming import (
    REPEAT_CUTS, WIDTH, blocks, cardinality, check, corrected, literal_corrections,
    mask, missing_rotations, supplied_rows,
)
from trial import NOTE, RESULT, SAMPLES, eye_input, menu

STATE_CAP = 2_000_000
CPU_CAP = 300
SEED = 202612054077


def order_supports(supports):
    return sorted(supports, key=cardinality, reverse=True)


def make_guard(deadline):
    visited = 0

    def tick():
        nonlocal visited
        visited += 1
        if visited > STATE_CAP or time.process_time() >= deadline:
            raise TimeoutError
        return visited

    return tick


def missing_search(supports, size, width, deadline):
    universe = (1 << size) - 1
    anchored, *others = order_supports(supports)
    needed = size - width
    absence = anchored ^ universe
    rotations = [
        tuple(dict.fromkeys(absence & option for option in missing_rotations(support, size)
                            if cardinality(absence & option) >= needed))
        for support in others
    ]
    tick = make_guard(deadline)

    @lru_cache(maxsize=None)
    def visit(index, candidates):
        tick()
        if cardinality(candidates) < needed:
            return False
        if index == len(rotations):
            return True
        common = set(candidates & option for option in rotations[index])
        for reduced in sorted(common, key=lambda x: (-cardinality(x), x)):
            if visit(index + 1, reduced):
                return True
        return False

    try:
        possible = visit(0, absence)
    except TimeoutError:
        possible = None
    visited = visit.cache_info().misses
    visit.cache_clear()
    return possible, visited


def occupied_search(supports, size, width, deadline):
    def labels(mask_value):
        return frozenset(i for i in range(size) if mask_value & (1 << i))

    anchor, *others = map(labels, order_supports(supports))
    rotations = []
    for words in reversed(others):
        options = [frozenset((word + shift) % size for word in words) for shift in range(size)]
        legal = tuple(dict.fromkeys(option for option in options if len(anchor | option) <= width))
        rotations.append(legal)
    rotations.sort(key=len)
    tick = make_guard(deadline)

    @lru_cache(maxsize=None)
    def visit(index, occupied):
        tick()
        if len(occupied) > width:
            return False
        if index == len(rotations):
            return True
        unions = {occupied | option for option in rotations[index]}
        return any(visit(index + 1, combined)
                   for combined in sorted(unions, key=lambda item: (len(item), tuple(sorted(item)))))

    try:
        possible = visit(0, anchor)
    except TimeoutError:
        possible = None
    visited = visit.cache_info().misses
    visit.cache_clear()
    return possible, visited


def audit(supports, deadline, size=SIZE, width=WIDTH):
    absent, absent_states = missing_search(supports, size, width, deadline)
    occupied, occupied_states = occupied_search(supports, size, width, deadline)
    if absent is None or occupied is None:
        return None, max(absent_states, occupied_states)
    assert absent == occupied
    return absent, max(absent_states, occupied_states)


def tiny_brute(sets, size, width):
    return any(all(any({(rank + shift) % size for rank in words} <= allowed
                       for shift in range(size)) for words in sets)
               for subset in itertools.combinations(range(size), width) for allowed in (set(subset),))


def preflight(deadline):
    checks = Counter()
    rng = random.Random(SEED)
    for language in SAMPLES.values():
        plaintext = plaintext_ranks(language)
        for offer in menu()[:5]:
            if offer.name not in ("one-shot", "repeat-35"):
                continue
            cuts = (35,) if offer.name == "one-shot" else REPEAT_CUTS
            correction = literal_corrections(offer, cuts)
            for start, renamed in itertools.product((0, 17), (False, True)):
                rows = supplied_rows(plaintext, offer, cuts, correction, start, renamed)
                assert audit(corrected(blocks(rows, cuts), correction), deadline)[0] is True
                checks["bilingual"] += 1

    for trial in range(16):
        repertoire = rng.sample(range(SIZE), WIDTH)
        groups = []
        for index in range(9):
            phase = rng.randrange(SIZE)
            size = 61 + (trial + index) % 5
            groups.append(mask((label + phase) % SIZE for label in rng.sample(repertoire, size)))
        assert audit(groups, deadline)[0] is True
        checks["dense"] += 1

    full = (1 << SIZE) - 1
    for sets in ([mask(range(67))], [full ^ mask(range(17)), full ^ mask([*range(16), 22])]):
        assert audit(sets, deadline)[0] is False
        checks["negative"] += 1

    for index in range(40):
        size = 5 + index % 4
        width = 2 + index % (size - 1)
        sets = [rng.sample(range(size), 1 + rng.randrange(min(size, width + 1)))
                for _ in range(4)]
        result = audit(list(map(mask, sets)), deadline, size, width)[0]
        assert result == tiny_brute(sets, size, width)
        checks["tiny"] += 1
    return checks


def prior_survivors(rows, previous, deadline):
    survivor_sets = {"single": [], "repeated": []}
    for cut, summary in previous["single_by_cut"].items():
        expected = summary.get("survives_bound", 0)
        if not expected:
            continue
        grouped = blocks(rows, (int(cut),))
        found = [supports for correction in range(SIZE)
                 for supports in (corrected(grouped, (0, correction)),)
                 if check(supports) == "survives_bound"]
        assert len(found) == expected
        survivor_sets["single"].extend(found)
    grouped = blocks(rows, REPEAT_CUTS)
    for a, b in itertools.product(range(SIZE), repeat=2):
        if time.process_time() >= deadline:
            raise TimeoutError
        supports = corrected(grouped, (0, a, a + b, 2 * a + b))
        if check(supports) == "survives_bound":
            survivor_sets["repeated"].append(supports)
    assert [len(cases) for cases in survivor_sets.values()] == [2, 5]
    return survivor_sets


def main():
    started = time.monotonic()
    start_cpu = time.process_time()
    deadline = start_cpu + CPU_CAP
    assert "Follow-up 5 as fixed before running" in NOTE.read_text(encoding="utf-8")
    controls = preflight(deadline)
    pretarget = time.monotonic() - started
    previous = json.loads((RESULT / "common_naming.json").read_text(encoding="utf-8"))
    assert previous["status"] == "exhausted"
    wires, labels, _ = eye_input()
    ranks = {label: rank for rank, label in enumerate(labels)}
    rows = tuple(tuple(ranks[label] for label in wire[2:]) for wire in wires.values())
    counts = {}
    try:
        survivors = prior_survivors(rows, previous, deadline)
    except TimeoutError:
        counts["status"] = "capped before exact replay"
    else:
        for family, cases in survivors.items():
            audited = [audit(supports, deadline) for supports in cases]
            counts[family] = {
                "infeasible": sum(verdict is False for verdict, _ in audited),
                "feasible": sum(verdict is True for verdict, _ in audited),
                "unknown": sum(verdict is None for verdict, _ in audited),
                "max_states_per_route": sorted(states for _, states in audited),
            }
    counts["controls"] = controls
    counts["seed"] = SEED
    counts["pretarget_seconds"] = pretarget
    counts["seconds"] = time.monotonic() - started
    counts["process_seconds"] = time.process_time() - start_cpu
    (RESULT / "exact_naming.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
