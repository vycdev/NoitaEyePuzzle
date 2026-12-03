"""Audit necessary within-field equality shapes, without assigning glyph names."""

import argparse
from itertools import combinations
import json
from time import perf_counter

import replay
from screen import HEADS, LENGTHS, RESULTS, SHORT_NAMES, STARTS, TAILS, csv_messages


def signature(sequence):
    first_seen = {}
    return tuple(first_seen.setdefault(item, i) for i, item in enumerate(sequence))


def omit(sequence, i):
    return sequence[:i] + sequence[i + 1 :]


def classify(literal, glyphs):
    assert len(literal) == len(glyphs)
    conflicts = [
        {i, j}
        for i, j in combinations(range(len(literal)), 2)
        if (literal[i] == literal[j]) != (glyphs[i] == glyphs[j])
    ]
    intact = not conflicts
    one_erasure = intact or bool(set.intersection(*conflicts))
    sig_intact = signature(literal) == signature(glyphs)
    sig_erasure = sig_intact or any(
        signature(omit(literal, i)) == signature(omit(glyphs, i)) for i in range(len(literal))
    )
    assert (intact, one_erasure) == (sig_intact, sig_erasure)
    return intact, one_erasure


def alignments(literal, observed):
    size = len(literal)
    assert len(observed) in (size - 1, size, size + 1)
    if len(observed) == size:
        yield None, literal, observed
    elif len(observed) == size - 1:
        for i in range(size):
            yield i, omit(literal, i), observed
    else:
        for i in range(size + 1):
            yield i, literal, omit(observed, i)


def anchored(literal, packet, is_head):
    findings = {}
    for mode, delta in (("intact", 0), ("omit_literal", -1), ("omit_glyph", 1)):
        observations = []
        placements = 0
        size = len(literal) + delta
        for start in STARTS if is_head else (None,):
            for name, body in zip(SHORT_NAMES, packet):
                left = len(body) - size if start is None else start
                observed = body[left : left + size]
                for gap, letters, glyphs in alignments(literal, observed):
                    intact, one_erasure = classify(letters, glyphs)
                    placements += 1
                    if one_erasure:
                        observations.append(
                            {"body": name, "left": left, "gap_offset": gap, "exact": intact}
                        )
        findings[mode] = {
            "alignments": placements,
            "exact": sum(row["exact"] for row in observations),
            "up_to_one_erasure": len(observations),
            "surviving_alignments": observations,
        }
    return findings


def windows(literal, packet):
    wanted = signature(literal)
    hits = []
    tested = 0
    for name, body in zip(SHORT_NAMES, packet):
        size = len(literal)
        for start in range(len(body) - size + 1):
            window = body[start : start + size]
            hit = signature(window) == wanted
            assert hit == replay.same_partition(literal, window)
            tested += 1
            if hit:
                hits.append({"body": name, "left": start})
    return {"tested": tested, "hits": hits}


def check_fixture(literal):
    wire = tuple(125 + ord(c) for c in literal)
    assert classify(literal, wire) == (True, True)
    checks = 1
    for i in (0, len(wire) // 2, len(wire) - 1):
        replacement = next(glyph for glyph in wire if glyph != wire[i])
        corrupted = wire[:i] + (replacement,) + wire[i + 1 :]
        assert classify(literal, corrupted) == (False, True)
        dropped_alignments = {gap: (s, x) for gap, s, x in alignments(literal, omit(wire, i))}
        assert classify(*dropped_alignments[i]) == (True, True)
        injected = wire[:i] + (99,) + wire[i:]
        added_alignments = {gap: (s, x) for gap, s, x in alignments(literal, injected)}
        assert classify(*added_alignments[i]) == (True, True)
        injected_corrupt = corrupted[:i] + (99,) + corrupted[i:]
        added_with_error = {gap: (s, x) for gap, s, x in alignments(literal, injected_corrupt)}
        assert classify(*added_with_error[i]) == (False, True)
        checks += 4
    terminal = list(alignments(literal, wire + (99,)))[-1]
    assert terminal[0] == len(wire)
    assert classify(*terminal[1:]) == (True, True)
    return checks + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="Run time recorded by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    specs = tuple(zip(("royal_head", "republican_head", "royal_tail", "republican_tail"), HEADS + TAILS))
    fixtures = sum(check_fixture(literal) for _, literal in specs)
    packet = tuple(body[1:] for body in csv_messages())
    assert tuple(map(len, packet)) == LENGTHS
    result = {
        "run_started_utc": args.utc,
        "synthetic_checks": fixtures,
        "fields": {
            name: {
                "literal": literal,
                "anchored": anchored(literal, packet, name.endswith("_head")),
                "all_exact_windows": windows(literal, packet),
            }
            for name, literal in specs
        },
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "shape.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
