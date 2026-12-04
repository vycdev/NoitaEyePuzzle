"""Certify null support on the two disjoint constructive offset-one lanes."""

import itertools
import json
import random
import time
from collections import Counter
from fractions import Fraction
from math import prod

from controls import replay_packet
from exact_null import label_domains, summarize
from followups import no_doubles, protected_positions, w160_cores
from replay import audit_corpus, audit_geometry, audit_score
from screen import PANELS, build_geometry, coordinates, literal_hits, load_atlas, load_csv, score, write_receipt


CAP = 256


def respects_guard(body, held, start, word):
    p, q = word
    return (p != q and (start - 1 not in held or p != body[start - 1])
            and (start + 2 not in held or q != body[start + 2]))


def inventory(body, held):
    return Counter(glyph for i, glyph in enumerate(body) if i not in held)


def local_availability(body, held, start):
    free_counts = inventory(body, held)
    slots = [range(125) if pos not in held else (body[pos],) for pos in (start, start + 1)]
    legal = set()
    for word in itertools.product(*slots):
        required = Counter(glyph for i, glyph in enumerate(word, start) if i not in held)
        if required - free_counts or not respects_guard(body, held, start, word):
            continue
        legal.add(word)
    return legal


def joint_availability(left, right, held_left, held_right, i, j):
    left_stock, right_stock = inventory(left, held_left), inventory(right, held_right)
    left_set = set(left_stock)
    right_set = set(right_stock)
    image_sets = []
    for k in (0, 1):
        left_allowed = {left[i + k]} if i + k in held_left else left_set
        right_allowed = {right[j + k]} if j + k in held_right else right_set
        image_sets.append(left_allowed & right_allowed)
    words = set()
    for word in itertools.product(*image_sets):
        # Distinct glyphs mean their unit demands fit the per-slot inventories.
        if respects_guard(left, held_left, i, word) and respects_guard(right, held_right, j, word):
            words.add(word)
    assert words == local_availability(left, held_left, i) & local_availability(right, held_right, j)
    return tuple(sorted(words))


def complete_word(body, held, start, word, rng):
    assignment = dict(enumerate(word, start))
    counts = inventory(body, held)
    for index, value in assignment.items():
        if index in held:
            assert body[index] == value
        else:
            counts[value] -= 1
    assert all(count >= 0 for count in counts.values())
    free = [i for i in range(len(body)) if i not in held and i not in assignment]
    values = list(counts.elements())
    assert len(free) == len(values)
    candidate = list(body)
    for i, value in assignment.items():
        candidate[i] = value
    for attempt in range(1, CAP + 1):
        rng.shuffle(values)
        for i, value in zip(free, values):
            candidate[i] = value
        if no_doubles(candidate):
            assert Counter(candidate) == Counter(body)
            assert tuple(candidate[start:start + 2]) == word
            assert all(candidate[i] == body[i] for i in held)
            return tuple(candidate), attempt
    return None, CAP


def run_controls():
    examples = (
        ((0, 1, 2), (3, 4, 5), set(), set(), 0, False),
        ((0, 1, 2), (1, 0, 2), {0}, {0}, 0, False),
        ((0, 1, 0, 2), (3, 0, 2, 4), {0}, {0}, 1, True),
        ((0, 1, 2), (0, 1, 2), {0, 2}, {0, 2}, 0, True),
        ((0, 1, 0, 2), (0, 1, 0, 2), set(), set(), 1, True),
        ((0, 1, 2, 1, 0), (1, 0, 2, 0, 1), {2}, {2}, 0, True),
    )
    completed = []
    rng = random.Random(24582027)
    for a, b, held_a, held_b, start, expected in examples:
        words = joint_availability(a, b, held_a, held_b, start, start)
        if a == (0, 1, 0, 2) and b == (3, 0, 2, 4):
            assert words == ((2, 0),)
        found = False
        for word in words:
            left, _ = complete_word(a, held_a, start, word, rng)
            right, _ = complete_word(b, held_b, start, word, rng)
            if left is not None and right is not None:
                assert replay_packet((left, right)) == (left, right)
                found = True
                completed.append((left, right, start))
                break
        assert found == expected
    # Combine two independently reconstructed, feasible lanes into one matching.
    (a, b, start), (c, d, other) = completed[:2]
    packet = (a, b, c, d)
    opportunities = {(0, start + k, 1, start + k) for k in (0, 1)} | {
        (2, other + k, 3, other + k) for k in (0, 1)}
    hits = literal_hits(opportunities, packet)
    assert score(hits)[0] == (2, 4)
    audit_score(replay_packet(packet), opportunities, hits, (2, 4))
    return len(examples)


def describe_delta(original, witness):
    return [[i, a, b] for i, (a, b) in enumerate(zip(original, witness)) if a != b]


def witness_lanes(bodies, geometry, held, seed=24582026):
    rng = random.Random(seed)
    opportunities = set(geometry.flank_cells)
    _, lanes, selected = score(opportunities)
    assert len(lanes) == len(selected) == 2
    certificates = []
    one_witness_per_lane = {}
    for a, i, b, j, length in lanes:
        for offset in range(length - 1):
            start, other = i + offset, j + offset
            words = joint_availability(bodies[a], bodies[b], held[a], held[b], start, other)
            receipt = {"cell": coordinates((a, start, b, other)), "allowed_word_count": len(words),
                       "proposal_counts": []}
            status = "local_impossible" if not words else "completion_unknown"
            for word in words:
                left, n1 = complete_word(bodies[a], held[a], start, word, rng)
                right, n2 = complete_word(bodies[b], held[b], other, word, rng)
                receipt["proposal_counts"].append([n1, n2])
                if left is not None and right is not None:
                    assert replay_packet((left, right)) == (left, right)
                    status = "verified_completion"
                    receipt.update({"word": word, "deltas": [describe_delta(bodies[a], left),
                                                             describe_delta(bodies[b], right)]})
                    one_witness_per_lane.setdefault((a, b), (left, right))
                    break
            receipt["status"] = status
            certificates.append(receipt)
    joint_grade = None
    if len(one_witness_per_lane) == 2:
        joint = list(bodies)
        for (a, b), (left, right) in one_witness_per_lane.items():
            joint[a], joint[b] = left, right
        packet = replay_packet(tuple(joint))
        assert packet == tuple(joint)
        for panel, body in enumerate(packet):
            assert Counter(body) == Counter(bodies[panel]) and no_doubles(body)
            assert all(body[i] == bodies[panel][i] for i in held[panel])
        hits = literal_hits(opportunities, packet)
        joint_grade = score(hits)[0]
        audit_score(packet, opportunities, hits, joint_grade)
        assert joint_grade[0] == 2
    return certificates, joint_grade


def main():
    started = time.monotonic()
    checks = run_controls()
    atlas = load_atlas()
    values, metadata = load_csv()
    bodies, count = audit_corpus(values, metadata)
    registered, _ = w160_cores(metadata)
    union = atlas + tuple(itertools.chain.from_iterable(registered.values()))
    rows = registered["constructive_100_2"]
    selected = tuple(core for core in rows if abs(core.displacement) == 1)
    geometry = build_geometry(tuple(map(len, bodies)), rows, selected, mask_cores=union)
    audit_geometry(bodies, rows, selected, geometry, mask_cores=union)
    _, lanes, disjoint = score(set(geometry.flank_cells))
    assert len(lanes) == len(disjoint) == 2 and max(row[-1] for row in lanes) <= 8
    fixed_cores = protected_positions(bodies, union, False)
    comparisons = {}
    for key, held in (("opening_equal_count", [{*range(24)} for _ in bodies]),
                      ("opening_and_cores_equal_count", fixed_cores)):
        laws = []
        for a, i, b, j, size in lanes:
            domains = tuple(label_domains(bodies[p], {bodies[p][s] for s in held[p]}) for p in (a, b))
            law = summarize(tuple(zip(bodies[a][i:i + size], bodies[b][j:j + size])), domains)
            laws.append({"lane": coordinates((a, i, b, j, size)), "law": law})
        joint_probability = prod(Fraction(item["law"]["any_adjacent_hit"]) for item in laws)
        comparisons[key] = {"lanes": laws, "both_lane_probability": str(joint_probability)}
    guarded = protected_positions(bodies, union, True)
    witnesses, joint_grade = witness_lanes(bodies, geometry, guarded)
    receipt = {"controls": checks, "exact_comparisons": comparisons, "positional_witnesses": witnesses,
               "positional_joint_grade": joint_grade, "triangles_verified": count}
    write_receipt("attainability.json", receipt)
    print(json.dumps({"both_lane_probabilities": {key: item["both_lane_probability"] for key, item in comparisons.items()},
                      "positional_statuses": dict(Counter(item["status"] for item in witnesses)),
                      "positional_joint_grade": joint_grade}))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
