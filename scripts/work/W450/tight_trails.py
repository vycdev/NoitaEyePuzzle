"""Extend fixed tail searches using both endpoints and certified legal edge slots."""

import json
import random
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from edge_bound import check_layers, graph_layers, slot_support
from euler_support import Capped, LIMIT, exhaustive_tiny, forward, legal_columns, verify
from physical import INVERSE
from trial import (
    CSV, GENERATED, JSON, MENU, NOTE, PROTECTED, RAW_PAYLOAD, RESULTS, SEED, agenda,
    edges, pin, protocol_hash, read_eyes, utc, write_json,
)

SECONDS = 600
CASES = (
    ("SP/K reverse pair both", "east3"),
    ("SP/K reverse pair b", "east3"),
    ("SP/K reverse pair b", "west3"),
    ("SP/K reverse pair b", "east4"),
)


def two_ended(wire, slots, deadline):
    remaining = []
    masks = []
    exits, entries = defaultdict(list), defaultdict(list)
    graph = edges(wire)
    for i, ((src, dst), multiplicity) in enumerate(graph.items()):
        masks.append(sum(1 << slot for slot in slots[src, dst]))
        remaining.append(multiplicity)
        exits[src].append((dst, i))
        entries[dst].append((src, i))
    front, back = [wire[0]], [wire[-1]]
    exhausted = set()
    explored = 0

    def options(arcs, slot):
        return [(glyph, arc) for glyph, arc in arcs if remaining[arc] and masks[arc] >> slot & 1]

    def step(lo, hi):
        nonlocal explored
        if lo == hi:
            return front[-1] == back[-1]
        state = lo, hi, front[-1], back[-1], tuple(remaining)
        if state in exhausted:
            return False
        explored += 1
        if explored > LIMIT or (explored % 1024 == 0 and perf_counter() >= deadline):
            raise Capped
        available = (1 << hi) - (1 << lo)
        if any(count and count > bin(mask & available).count("1")
               for count, mask in zip(remaining, masks)):
            exhausted.add(state)
            return False
        left = options(exits[front[-1]], lo)
        right = options(entries[back[-1]], hi - 1)
        if len(left) <= len(right):
            path, choices, expected = front, left, wire[lo + 1]
            next_lo, next_hi = lo + 1, hi
        else:
            path, choices, expected = back, right, wire[hi - 1]
            next_lo, next_hi = lo, hi - 1
        for glyph, arc in sorted(choices, key=lambda pair: (pair[0] != expected, pair[0])):
            path.append(glyph)
            remaining[arc] -= 1
            if step(next_lo, next_hi):
                return True
            remaining[arc] += 1
            path.pop()
        exhausted.add(state)
        return False

    try:
        found = step(0, len(wire) - 1)
    except Capped:
        return "cap", min(explored, LIMIT), None
    return ("yes", explored, front + back[-2::-1]) if found else ("no", explored, None)


def two_routes(wire, keys, deadline):
    primary, reference = legal_columns(keys)
    begin, end = graph_layers(wire, primary)
    check_layers(wire, reference, begin, end)
    slots = slot_support(edges(wire), begin, end)
    restricted = [legal & left & right for legal, left, right in zip(reference, begin[1:], end[1:])]
    first, first_count, first_path = two_ended(wire, slots, deadline)
    other, other_count, other_path = forward(wire, restricted, deadline)
    if first != "cap" and other != "cap":
        assert first == other
    if first_path is not None:
        verify(wire, first_path, reference)
    if other_path is not None:
        verify(wire, other_path, primary)
    return first, first_count, first_path, other, other_count, other_path


def controls(deadline):
    wire = [0, 79, 0, 1, 0, 3]
    limited, free = (False, 1, 0), (False, 0, 0)
    prepared = [
        (wire, [limited, free, free, free, free], True),
        (wire, [limited, free, limited, free, free], False),
    ]
    rng = random.Random(SEED + 1)
    population = (0, 3, 29, 33, 75, 79, 81, 82)
    model_keys = tuple(INVERSE)
    for i in range(64):
        wire = [rng.choice(population)]
        for _ in range(3 + i % 6):
            wire.append(rng.choice([glyph for glyph in population if glyph != wire[-1]]))
        prepared.append((wire, [rng.choice(model_keys) for _ in wire[1:]], None))
    counts = Counter()
    for wire, keys, known in prepared:
        reference = [{p for p in range(83) if INVERSE[key][p] < 83} for key in keys]
        exact = exhaustive_tiny(wire, reference)
        if known is not None:
            assert exact == known
            assert not all(p in domain for p, domain in zip(wire[1:], reference))
        result = two_routes(wire, keys, deadline)
        assert result[0] == result[3] == ("yes" if exact else "no")
        counts[result[0]] += 1
    assert counts["yes"] and counts["no"]
    return dict(counts)


def note_pin():
    note = NOTE.read_bytes()
    protocol = note.split("### Follow-up G —".encode(), 1)[1].split(
        b"### Follow-up G outcome", 1
    )[0]
    return sha256(protocol).hexdigest()


def run():
    began = utc()
    timer = perf_counter()
    deadline = timer + SECONDS
    frozen = note_pin()
    tiny = controls(deadline)
    prior = json.loads((RESULTS / "edge_bound.json").read_bytes())
    trial = json.loads((RESULTS / "trial.json").read_bytes())
    assert prior["primary_protocol_sha256"] == trial["protocol_sha256"] == protocol_hash()
    assert trial["input"] == [pin(CSV), pin(JSON)]
    assert set(CASES) == {(row["setting"], row["body"]) for row in prior["cases"]
                          if row["prior_trail_disposition"] == "unknown" and row["bound"] == "unresolved"}
    panels = {panel.name: panel for panel in read_eyes()}
    models = {setting.label: setting for setting in MENU}
    checks, witnesses = [], []
    for model, name in CASES:
        case = {"setting": model, "body": name}
        if perf_counter() >= deadline:
            checks.append({**case, "disposition": "unvisited"})
            continue
        panel = panels[name]
        wire = panel.wire[PROTECTED - 1:]
        _, keys = agenda(panel, models[model])
        a, a_count, a_path, b, b_count, b_path = two_routes(
            wire, keys[PROTECTED - RAW_PAYLOAD:], deadline
        )
        if a == "yes" or b == "yes":
            disposition = "yes"
            witnesses.append({**case, "trail": a_path if a_path is not None else b_path})
        elif a == b == "no":
            disposition = "no"
        else:
            disposition = "unknown"
        checks.append({
            **case, "two_ended": a, "two_ended_states": a_count,
            "envelope_forward": b, "envelope_forward_states": b_count, "disposition": disposition,
        })
    assert frozen == note_pin()
    result = {
        "start": began, "end": utc(), "elapsed_seconds": perf_counter() - timer,
        "followup_protocol_sha256": frozen,
        "primary_protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "tiny_controls": tiny, "state_cap": LIMIT, "seconds_cap": SECONDS,
        "cases": checks,
        "witnesses": write_json(GENERATED / "tight_trail_witnesses.json", witnesses),
    }
    write_json(RESULTS / "tight_trails.json", result)
    print(json.dumps({key: result[key] for key in ("start", "end", "elapsed_seconds", "cases")}))


if __name__ == "__main__":
    run()
