"""Fit no key or text. Check the original tail's directed-edge multiset for legal orders."""

import argparse
import json
import random
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from time import perf_counter

from trial import (
    CSV, GENERATED, JSON, MENU, NOTE, PROTECTED, RAW_PAYLOAD, RESULTS, SEED, agenda,
    edges, pin, protocol_hash, read_eyes, scalar, utc, write_json,
)
from physical import INVERSE

LIMIT = 150_000
SECONDS = 1_200


class Capped(Exception):
    pass


def forward(wire, allowed, deadline):
    """Use labelled edge bits, taking identical directed copies in fixed order."""
    outgoing = defaultdict(list)
    bits = 0
    for (left, right), count in sorted(edges(wire).items()):
        outgoing[left].append((right, ((1 << count) - 1) << bits))
        bits += count
    exhausted = set()
    path = [wire[0]]
    explored = 0

    def step(node, remaining, j):
        nonlocal explored
        if not remaining:
            return node == wire[-1]
        state = node, remaining
        if state in exhausted:
            return False
        explored += 1
        if explored > LIMIT or (explored % 1024 == 0 and perf_counter() >= deadline):
            raise Capped
        original = wire[j + 1]
        exits = sorted(outgoing[node], key=lambda arc: (arc[0] != original, arc[0]))
        for right, mask in exits:
            available = mask & remaining
            if not available or right not in allowed[j]:
                continue
            path.append(right)
            if step(right, remaining ^ (available & -available), j + 1):
                return True
            path.pop()
        exhausted.add(state)
        return False

    try:
        yes = step(wire[0], (1 << bits) - 1, 0)
    except Capped:
        return "cap", min(explored, LIMIT), None
    return ("yes", explored, path) if yes else ("no", explored, None)


def backward(wire, allowed, deadline):
    """Traverse predecessors using residual multiplicities of edge types."""
    left_by_right = defaultdict(list)
    remaining = []
    for index, ((left, right), count) in enumerate(sorted(edges(wire).items())):
        left_by_right[right].append((left, index))
        remaining.append(count)
    exhausted = set()
    path = [wire[-1]]
    explored = 0

    def step(node, j):
        nonlocal explored
        if j == 0:
            return node == wire[0]
        if node not in allowed[j - 1]:
            return False
        state = node, tuple(remaining)
        if state in exhausted:
            return False
        explored += 1
        if explored > LIMIT or (explored % 1024 == 0 and perf_counter() >= deadline):
            raise Capped
        original = wire[j - 1]
        entries = sorted(left_by_right[node], key=lambda arc: (arc[0] != original, arc[0]))
        for left, index in entries:
            if not remaining[index]:
                continue
            remaining[index] -= 1
            path.append(left)
            if step(left, j - 1):
                return True
            path.pop()
            remaining[index] += 1
        exhausted.add(state)
        return False

    try:
        yes = step(wire[-1], len(wire) - 1)
    except Capped:
        return "cap", min(explored, LIMIT), None
    return ("yes", explored, path[::-1]) if yes else ("no", explored, None)


def legal_columns(keys):
    first = [{rank for rank in range(83) if scalar(rank, *key, inverse=True) < 83} for key in keys]
    second = [{rank for rank in range(83) if INVERSE[key][rank] < 83} for key in keys]
    assert first == second
    return first, second


def verify(wire, witness, allowed):
    assert len(wire) == len(witness) and len(allowed) == len(wire) - 1
    assert (wire[0], wire[-1]) == (witness[0], witness[-1])
    assert not (Counter(zip(witness[:-1], witness[1:])) - edges(wire))
    assert all(glyph in support for glyph, support in zip(witness[1:], allowed))


def exhaustive_tiny(wire, allowed):
    for middle in set(permutations(wire[1:-1])):
        candidate = [wire[0], *middle, wire[-1]]
        if edges(candidate) == edges(wire) and all(g in a for g, a in zip(candidate[1:], allowed)):
            return True
    return False


def controls(deadline):
    identity = False, 0, 0
    limited = False, 1, 0
    wire = [0, 79, 0, 1, 0, 3]
    cases = [
        (wire, [limited, identity, identity, identity, identity], True),
        (wire, [limited, identity, limited, identity, identity], False),
    ]
    rng = random.Random(SEED)
    population = (0, 3, 29, 33, 75, 79, 81, 82)
    oracle_keys = tuple(INVERSE)
    for i in range(64):
        wire = [rng.choice(population)]
        for _ in range(3 + i % 6):
            wire.append(rng.choice([value for value in population if value != wire[-1]]))
        cases.append((wire, [rng.choice(oracle_keys) for _ in wire[1:]], None))
    counts = Counter()
    for wire, keys, expected in cases:
        a, b = legal_columns(keys)
        truth = exhaustive_tiny(wire, b)
        if expected is not None:
            assert truth == expected and not all(
                glyph in domain for glyph, domain in zip(wire[1:], b)
            )
        answer = "yes" if truth else "no"
        for method, allowed, independent in ((forward, a, b), (backward, b, a)):
            result, _, witness = method(wire, allowed, deadline)
            assert result == answer
            if witness is not None:
                verify(wire, witness, independent)
        counts[answer] += 1
        if truth and any(glyph not in domain for glyph, domain in zip(wire[1:], a)):
            counts["reorderable"] += 1
    assert all(counts[category] for category in ("yes", "no", "reorderable"))
    return dict(counts)


def note_pin():
    note = NOTE.read_bytes()
    protocol = note.split("### Follow-up D —".encode(), 1)[1].split(
        b"### Follow-up D outcome", 1
    )[0]
    return sha256(protocol).hexdigest()


def run():
    start = utc()
    timer = perf_counter()
    deadline = timer + SECONDS
    frozen = note_pin()
    calibration = controls(deadline)
    trial = json.loads((RESULTS / "trial.json").read_bytes())
    assert trial["protocol_sha256"] == protocol_hash()
    assert trial["input"] == [pin(CSV), pin(JSON)]
    assert trial["menu"] == [setting.label for setting in MENU]
    panels = read_eyes()
    rows, witnesses = [], []
    for setting in MENU:
        for panel in panels:
            base = {"setting": setting.label, "body": panel.name}
            if perf_counter() >= deadline:
                rows.append({**base, "disposition": "unvisited"})
                continue
            wire = panel.wire[PROTECTED - 1:]
            _, keys = agenda(panel, setting)
            domains, reference_domains = legal_columns(keys[PROTECTED - RAW_PAYLOAD:])
            status, explored, trail = forward(wire, domains, deadline)
            result = {**base, "forward": status, "forward_states": explored}
            if trail is None and perf_counter() < deadline:
                reverse_status, reverse_explored, trail = backward(wire, reference_domains, deadline)
                result.update(backward=reverse_status, backward_states=reverse_explored)
                assert not (status == "no" and reverse_status == "yes")
            if trail is not None:
                verify(wire, trail, reference_domains if status == "yes" else domains)
                result["disposition"] = "yes"
                result["witness_cells_changed"] = sum(x != y for x, y in zip(wire, trail))
                witnesses.append({**base, "trail": trail})
            else:
                result["disposition"] = "no" if status == result.get("backward") == "no" else "unknown"
            rows.append(result)
    assert frozen == note_pin()
    record = {
        "start": start, "end": utc(), "elapsed_seconds": perf_counter() - timer,
        "followup_protocol_sha256": frozen,
        "primary_protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "state_cap": LIMIT, "seconds_cap": SECONDS, "tiny_controls": calibration,
        "cases": rows, "dispositions": Counter(row["disposition"] for row in rows),
        "witnesses": write_json(GENERATED / "euler_witnesses.json", witnesses),
    }
    write_json(RESULTS / "euler_support.json", record)
    print(json.dumps({key: record[key] for key in
                      ("start", "end", "elapsed_seconds", "dispositions")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "run"))
    if parser.parse_args().command == "preflight":
        print(json.dumps(controls(perf_counter() + SECONDS)))
    else:
        run()
