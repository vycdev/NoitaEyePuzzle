"""Universal repeated-event rank equalities; no key or plaintext search."""
import argparse
import hashlib
from itertools import permutations, product
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/fixed_insertion_equalities_v1"
PACKET = ROOT / "results/coordinate_order_eye_v1/REPRESENTATION.json"


def rows(body, n):
    tags = [c for c in range(n) if c != body[0]]
    owner = {c: i for i, c in enumerate(tags)}
    owner[body[0]] = None
    last = {body[0]: 0}
    pivot = body[0]
    result = [None]
    for t, c in enumerate(body[1:], 1):
        if c == pivot:
            result.append((0, (1,) * (n - 1)))
        elif c in last:
            recent = [z for z in last if z != pivot and last[z] > last[c]]
            a = [1] * (n - 1)
            for z in recent:
                a[owner[z]] -= 1
            a[owner[c]] -= len(recent) + 2
            result.append((1 + len(recent), tuple(a)))
        else:
            result.append(None)
        owner[c], owner[pivot] = owner[pivot], owner[c]
        last[c] = t
        pivot = c
    return result


def literal_ranks(body, initial, k):
    deck = list(initial)
    values = []
    bits = None
    tags = [c for c in range(len(deck)) if c != body[0]]
    for t, c in enumerate(body):
        rank = deck.index(c)
        values.append(rank)
        deck.insert(k, deck.pop(rank))
        if t == 0:
            bits = [int(deck.index(c) < k) for c in tags]
    return values, bits


def evaluate(row, bits):
    b, a = row
    return b + sum(x * y for x, y in zip(a, bits))


def controls(budget):
    start = time.monotonic()
    traces = events = pair_checks = 0
    for n in range(2, 6):
        for suffix in product(range(n), repeat=3):
            body = (0,) + suffix
            rr = rows(body, n)
            defined = [r for r in rr if r is not None]
            evaluations = [tuple(evaluate(r, v) for v in product([0, 1], repeat=n - 1))
                           for r in defined]
            for i, left in enumerate(defined):
                for j in range(i):
                    assert (left == defined[j]) == (evaluations[i] == evaluations[j])
                    pair_checks += 1
            for initial in permutations(range(n)):
                for k in range(n):
                    values, bits = literal_ranks(body, initial, k)
                    for t, row in enumerate(rr):
                        if row is not None:
                            assert evaluate(row, bits) == values[t]
                            events += 1
                    traces += 1
            assert time.monotonic() - start < budget
    return {"status": "PASS_EXHAUSTIVE_SYNTHETIC_CHECKS", "deck_sizes": [2, 3, 4, 5],
            "cipher_words": "Every length-four word starting with label0, including immediate repeats.",
            "initial_deck_depth_word_traces": traces, "literal_rank_checks": events,
            "full_boolean_cube_pair_checks": pair_checks,
            "scope": "All initial permutations and depths for these small controls; not key recovery."}


def extract(body_rows, n):
    groups = {}
    prefixes = {}
    row_count = 0
    for name, body in body_rows:
        for t, row in enumerate(rows(body, n)):
            if row is None:
                continue
            event = (name, t)
            prefixes[event] = tuple(body[:t + 1])
            groups.setdefault(row, []).append(event)
            row_count += 1
    all_classes = [members for members in groups.values() if len(members) > 1]
    novel = []
    for members in all_classes:
        components = {}
        for event in members:
            components.setdefault(prefixes[event], []).append(list(event))
        if len(components) > 1:
            novel.append({"members": [list(e) for e in members],
                          "literal_prefix_components": list(components.values())})
    return {"events_with_exact_rows": row_count, "distinct_affine_rows": len(groups),
            "nonsingleton_row_classes": len(all_classes),
            "nonprefix_classes": novel,
            "nonprefix_class_count": len(novel),
            "nonprefix_member_events": sum(len(g["members"]) for g in novel),
            "independent_equalities_beyond_prefixes": sum(
                len(g["literal_prefix_components"]) - 1 for g in novel)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["controls", "eye"])
    args = parser.parse_args()
    protocol = json.loads((OUT / "PROTOCOL.json").read_text(encoding="utf8"))
    for name, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    if args.mode == "controls":
        result = controls(protocol["control_budget_seconds"])
        target = OUT / "CONTROLS.json"
    else:
        receipt = json.loads((OUT / "CONTROLS.json").read_text(encoding="utf8"))
        assert receipt["status"] == "PASS_EXHAUSTIVE_SYNTHETIC_CHECKS"
        raw = PACKET.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == protocol["packet_sha256"]
        body_rows = json.loads(raw)["body_rows"]
        assert len(body_rows) == 8 and sum(len(b) for _, b in body_rows) == 914
        assert all(b[0] == 66 and all(type(c) is int and 0 <= c < 83 for c in b)
                   for _, b in body_rows)
        started = time.monotonic()
        result = extract(body_rows, 83)
        result.update({"status": "CONDITIONAL_FAMILY_EQUALITIES_ONLY",
                       "packet_sha256": protocol["packet_sha256"],
                       "event_indexing": "Zero-based within marker-removed body; names from the packet.",
                       "scope": "Common reset deck and first output; arbitrary insertion depth/order; no source, codebook-size cap or key fitted."})
        assert time.monotonic() - started < protocol["actual_budget_seconds"]
        target = OUT / "RESULT.json"
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    if target.exists():
        assert target.read_bytes() == rendered, "Existing result differs; preserve it."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(json.dumps({k: v for k, v in result.items() if k != "nonprefix_classes"}, indent=2))


if __name__ == "__main__":
    main()
