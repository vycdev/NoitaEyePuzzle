"""Use time-layer walks and edge-to-slot matching to certify Euler impossibility."""

import json
import random
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from euler_support import legal_columns
from support import matching_and_cover
from trial import (
    CSV, GENERATED, JSON, MENU, NOTE, PROTECTED, RAW_PAYLOAD, RESULTS, SEED, agenda,
    edges, pin, protocol_hash, read_eyes, utc, write_json,
)


def graph_layers(wire, allowed):
    successors, predecessors = defaultdict(set), defaultdict(set)
    graph = edges(wire)
    for left, right in graph:
        successors[left].add(right)
        predecessors[right].add(left)
    domains = [{wire[0]}] + list(allowed[:-1]) + [allowed[-1] & {wire[-1]}]
    start = [domains[0]]
    for domain in domains[1:]:
        start.append({dst for src in start[-1] for dst in successors[src]} & domain)
    end = [domains[-1]]
    for domain in domains[-2::-1]:
        end.append({src for dst in end[-1] for src in predecessors[dst]} & domain)
    end.reverse()
    return start, end


def check_layers(wire, allowed, start, end):
    """Verify closure of both sets as necessary supersets of any admitted walk."""
    domains = [{wire[0]}] + list(allowed[:-1]) + [allowed[-1] & {wire[-1]}]
    assert start[0] == domains[0] and end[-1] == domains[-1]
    arcs = edges(wire)
    for i, (head, tail) in enumerate(zip(start, end[1:])):
        for src, dst in arcs:
            if src in head and dst in domains[i + 1]:
                assert dst in start[i + 1]
            if dst in tail and src in domains[i]:
                assert src in end[i]


def slot_support(arcs, start, end):
    return {
        (src, dst): [i for i, (head, tail) in enumerate(zip(start, end[1:]))
                     if src in head and dst in tail]
        for src, dst in arcs
    }


def exhaustive_walk_slots(wire, allowed):
    """Independent tiny oracle enumerating paths, including edge reuse."""
    arcs = tuple(edges(wire))
    slots = {arc: set() for arc in arcs}

    def visit(path):
        j = len(path) - 1
        if j == len(allowed):
            if path[-1] == wire[-1]:
                for i, arc in enumerate(zip(path, path[1:])):
                    slots[arc].add(i)
            return
        for src, dst in arcs:
            if src == path[-1] and dst in allowed[j]:
                visit(path + [dst])

    visit([wire[0]])
    return {arc: sorted(indices) for arc, indices in slots.items()}


def certify(wire, domains, reference_domains):
    graph = edges(wire)
    start, end = graph_layers(wire, domains)
    check_layers(wire, reference_domains, start, end)
    slots = slot_support(graph, start, end)
    occurrences = list(graph.elements())
    matching, left_cover, right_cover = matching_and_cover([slots[arc] for arc in occurrences])
    matched = [left for left in matching if left >= 0]
    assert len(set(matched)) == len(matched) == len(left_cover) + len(right_cover)
    for i, left in enumerate(matching):
        if left >= 0:
            assert i in slots[occurrences[left]]
    for left, (src, dst) in enumerate(occurrences):
        if left not in left_cover:
            for right, (head, tail) in enumerate(zip(start, end[1:])):
                if src in head and dst in tail:
                    assert right in right_cover
    n = len(occurrences)
    result = {
        "walk_exists": bool(start[-1]),
        "maximum_edges_placed": len(matched),
        "edge_occurrences": n,
    }
    if not start[-1]:
        result["bound"] = "no_walk"
    elif len(matched) < n:
        result["bound"] = "deficient"
    else:
        result["bound"] = "unresolved"
    witness = {
        "reachable_layers": [sorted(layer) for layer in start],
        "co_reachable_layers": [sorted(layer) for layer in end],
        "right_to_left": matching,
        "left_cover": sorted(left_cover),
        "right_cover": sorted(right_cover),
    }
    return result, witness, slots


def controls():
    wire = [0, 1, 0, 2, 0, 3]
    fixture = [{1}, {0}, {1}, {0}, {3}]
    result, _, slots = certify(wire, fixture, fixture)
    assert result["bound"] == "deficient" and slots == exhaustive_walk_slots(wire, fixture)
    rng = random.Random(SEED)
    controls = Counter()
    for i in range(32):
        wire = [rng.randrange(4)]
        for _ in range(3 + i % 5):
            wire.append(rng.choice([x for x in range(4) if x != wire[-1]]))
        keep = [{p for p in range(4) if rng.random() < 0.6} for _ in wire[1:]]
        result, _, slots = certify(wire, keep, keep)
        assert slots == exhaustive_walk_slots(wire, keep)
        if all(glyph in allowed for glyph, allowed in zip(wire[1:], keep)):
            assert result["bound"] == "unresolved"
        controls[result["bound"]] += 1
    return {"hand_deficiency": 1, "tiny_walk_agreements": sum(controls.values()), "strata": controls}


def note_pin():
    note = NOTE.read_bytes()
    protocol = note.split("### Follow-up F —".encode(), 1)[1].split(
        b"### Follow-up F outcome", 1
    )[0]
    return sha256(protocol).hexdigest()


def run():
    start = utc()
    timer = perf_counter()
    frozen = note_pin()
    calibration = controls()
    trial = json.loads((RESULTS / "trial.json").read_bytes())
    trail = json.loads((RESULTS / "euler_support.json").read_bytes())
    assert trial["protocol_sha256"] == trail["primary_protocol_sha256"] == protocol_hash()
    assert trial["input"] == [pin(CSV), pin(JSON)]
    prior = {(record["setting"], record["body"]): record for record in trail["cases"]}
    confirmed = json.loads((GENERATED / "euler_witnesses.json").read_bytes())
    known_witnesses = {(entry["setting"], entry["body"]): entry["trail"] for entry in confirmed}
    panels = read_eyes()
    records, certificates = [], []
    for setting in MENU:
        for panel in panels:
            case = setting.label, panel.name
            wire = panel.wire[PROTECTED - 1:]
            _, keys = agenda(panel, setting)
            domains, reference = legal_columns(keys[PROTECTED - RAW_PAYLOAD:])
            result, witness, slots = certify(wire, domains, reference)
            if case in known_witnesses:
                path = known_witnesses[case]
                assert result["bound"] == "unresolved"
                assert all(i in slots[arc] for i, arc in enumerate(zip(path, path[1:])))
            label = {"setting": setting.label, "body": panel.name}
            status = prior[case]["disposition"]
            records.append({**label, **result, "prior_trail_disposition": status})
            if result["bound"] != "unresolved":
                certificates.append({**label, **witness})
    summary = Counter((row["prior_trail_disposition"], row["bound"]) for row in records)
    assert frozen == note_pin()
    output = {
        "start": start, "end": utc(), "elapsed_seconds": perf_counter() - timer,
        "followup_protocol_sha256": frozen,
        "primary_protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "tiny_controls": calibration,
        "verified_existing_witnesses": len(known_witnesses),
        "strict_bounds": {f"{prior} / {bound}": count for (prior, bound), count in summary.items()},
        "cases": records,
        "certificates": write_json(GENERATED / "edge_certificates.json", certificates),
    }
    write_json(RESULTS / "edge_bound.json", output)
    print(json.dumps({key: output[key] for key in ("start", "end", "elapsed_seconds", "strict_bounds")}))


if __name__ == "__main__":
    run()
