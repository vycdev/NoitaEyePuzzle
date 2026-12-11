"""Propagate time-position continuity and exact arc capacities on the last tails."""

import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from edge_bound import check_layers, graph_layers, slot_support
from euler_support import Capped, exhaustive_tiny, legal_columns, verify
from physical import INVERSE
from trial import (
    CSV, GENERATED, JSON, MENU, NOTE, PROTECTED, RAW_PAYLOAD, RESULTS, SEED, agenda,
    edges, pin, protocol_hash, read_eyes, utc, write_json,
)

LIMIT = 100_000
TIME_LIMIT = 600


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def count(mask):
    return bin(mask).count("1")


def solve(wire, allowed, reference, deadline):
    graph = edges(wire)
    arcs = sorted(graph)
    layers, suffixes = graph_layers(wire, allowed)
    check_layers(wire, reference, layers, suffixes)
    slots = slot_support(graph, layers, suffixes)
    domains = [0] * (len(wire) - 1)
    successor, predecessor = defaultdict(int), defaultdict(int)
    for i, (src, dst) in enumerate(arcs):
        successor[src] |= 1 << i
        predecessor[dst] |= 1 << i
        for slot in slots[src, dst]:
            domains[slot] |= 1 << i
    outgoing = [successor[dst] for _, dst in arcs]
    incoming = [predecessor[src] for src, _ in arcs]
    original = [arcs.index(arc) for arc in zip(wire, wire[1:])]

    @lru_cache(maxsize=8192)
    def adjacent(mask, later):
        result = 0
        link = outgoing if later else incoming
        for i in bits(mask):
            result |= link[i]
        return result

    def propagate(choices):
        while all(choices):
            before = tuple(choices)
            for i in range(1, len(choices)):
                choices[i] &= adjacent(choices[i - 1], True)
            for i in range(len(choices) - 2, -1, -1):
                choices[i] &= adjacent(choices[i + 1], False)
            if not all(choices):
                break
            possible, fixed = [0] * len(arcs), [0] * len(arcs)
            for i, mask in enumerate(choices):
                step = 1 << i
                if mask & (mask - 1) == 0:
                    fixed[mask.bit_length() - 1] |= step
                for arc in bits(mask):
                    possible[arc] |= step
            for i, arc in enumerate(arcs):
                need = graph[arc]
                offered, committed = count(possible[i]), count(fixed[i])
                if offered < need or committed > need:
                    return None
                if offered == need:
                    for slot in bits(possible[i]):
                        choices[slot] &= 1 << i
                if committed == need:
                    for slot in bits(possible[i] ^ fixed[i]):
                        choices[slot] &= ~(1 << i)
            if before == tuple(choices):
                return before
        return None

    exhausted = set()
    visited = 0

    def search(choices):
        nonlocal visited
        if visited == LIMIT or (visited % 256 == 0 and perf_counter() >= deadline):
            raise Capped
        visited += 1
        stable = propagate(choices)
        if stable is None or stable in exhausted:
            return None
        decision = min((i for i, mask in enumerate(stable) if mask & (mask - 1)),
                       key=lambda i: count(stable[i]), default=None)
        if decision is None:
            return [wire[0]] + [arcs[mask.bit_length() - 1][1] for mask in stable]
        for i in sorted(bits(stable[decision]), key=lambda index: (index != original[decision], index)):
            descendant = list(stable)
            descendant[decision] = 1 << i
            path = search(descendant)
            if path is not None:
                return path
        exhausted.add(stable)
        return None

    try:
        path = search(domains)
    except Capped:
        return "cap", visited, None
    return ("yes", visited, path) if path is not None else ("no", visited, None)


def both_orientations(wire, domains, reference, deadline):
    a, n_a, witness_a = solve(wire, domains, reference, deadline)
    if wire[-1] in domains[-1]:
        reverse_main = domains[-2::-1] + [{wire[0]}]
        reverse_reference = reference[-2::-1] + [{wire[0]}]
        b, n_b, reverse_witness = solve(wire[::-1], reverse_main, reverse_reference, deadline)
        witness_b = reverse_witness[::-1] if reverse_witness else None
    else:
        b, n_b, witness_b = "no", 0, None
    if a != "cap" and b != "cap":
        assert a == b
    for witness in (witness_a, witness_b):
        if witness is not None:
            verify(wire, witness, reference)
    return (a, n_a), (b, n_b), witness_a or witness_b


def controls(deadline):
    rng = random.Random(SEED + 2)
    available = tuple(INVERSE)
    palette = (0, 3, 29, 33, 75, 79, 81, 82)
    tally = Counter()
    for i in range(64):
        wire = [rng.choice(palette)]
        for _ in range(3 + i % 6):
            wire.append(rng.choice([x for x in palette if x != wire[-1]]))
        keys = [rng.choice(available) for _ in wire[1:]]
        first, second = legal_columns(keys)
        truth = "yes" if exhaustive_tiny(wire, second) else "no"
        a, b, _ = both_orientations(wire, first, second, deadline)
        assert a[0] == b[0] == truth
        tally[truth] += 1
    assert tally["yes"] and tally["no"]
    return dict(tally)


def note_pin():
    note = NOTE.read_bytes()
    body = note.split("### Follow-up H —".encode(), 1)[1].split(
        b"### Follow-up H outcome", 1
    )[0]
    return sha256(body).hexdigest()


def run():
    start = utc()
    timer = perf_counter()
    deadline = timer + TIME_LIMIT
    frozen = note_pin()
    tiny = controls(deadline)
    trial = json.loads((RESULTS / "trial.json").read_bytes())
    old = json.loads((RESULTS / "euler_support.json").read_bytes())
    tight = json.loads((RESULTS / "tight_trails.json").read_bytes())
    assert trial["protocol_sha256"] == protocol_hash()
    assert trial["input"] == [pin(CSV), pin(JSON)]
    old_cases = {(row["setting"], row["body"]): row for row in old["cases"]}
    panels = {p.name: p for p in read_eyes()}
    models = {s.label: s for s in MENU}
    checks, witnesses = [], []
    for case in tight["cases"]:
        if case["disposition"] != "unknown":
            continue
        model, name = case["setting"], case["body"]
        wire = panels[name].wire[PROTECTED - 1:]
        _, keys = agenda(panels[name], models[model])
        allowed, reference = legal_columns(keys[PROTECTED - RAW_PAYLOAD:])
        a, b, witness = both_orientations(wire, allowed, reference, deadline)
        earlier = old_cases[model, name]
        previous_no = (earlier.get("backward") == "no" or case["two_ended"] == "no")
        if witness is not None:
            assert not previous_no
            disposition = "yes"
            witnesses.append({"setting": model, "body": name, "trail": witness})
        elif a[0] == b[0] == "no" or previous_no and "no" in (a[0], b[0]):
            disposition = "no"
        else:
            disposition = "unknown"
        checks.append({
            "setting": model, "body": name, "forward": a, "reverse": b,
            "earlier_independent_negative": previous_no, "disposition": disposition,
        })
    assert len(checks) == 3 and frozen == note_pin()
    record = {
        "start": start, "end": utc(), "elapsed_seconds": perf_counter() - timer,
        "followup_protocol_sha256": frozen,
        "primary_protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "state_cap": LIMIT, "seconds_cap": TIME_LIMIT,
        "tiny_controls": tiny, "cases": checks,
        "witnesses": write_json(GENERATED / "quota_trail_witnesses.json", witnesses),
    }
    write_json(RESULTS / "quota_trails.json", record)
    print(json.dumps({key: record[key] for key in ("start", "end", "elapsed_seconds", "cases")}))


if __name__ == "__main__":
    run()
