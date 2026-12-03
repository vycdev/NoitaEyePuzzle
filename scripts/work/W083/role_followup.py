"""Check whether the two literal role words repeat from a short opening to the end."""

import argparse
from collections import Counter
from itertools import product
import json
from random import Random
from time import perf_counter

import replay
from screen import HEADS, LENGTHS, NULLS, RESULTS, SHORT_NAMES, STARTS, TAILS, bind, csv_messages, plant, random_body
from shape_followup import signature

ROLES = tuple(head.split()[-1] for head in HEADS)
assert ROLES == tuple(tail.split()[-1] for tail in TAILS)
PREFIX = max(map(len, HEADS)) + max(STARTS)
OFFSETS = tuple(range(PREFIX - len(role) + 1) for role in ROLES)
SEED = 837083


def scan(packet):
    candidates = []
    tail_shapes = []
    for role, offsets in zip(ROLES, OFFSETS):
        eligible = []
        copies = []
        for body_id, body in enumerate(packet):
            end = body[-len(role) :]
            if bind(((role, end),)) is None:
                continue
            eligible.append(body_id)
            copies.extend(
                (body_id, start, end) for start in offsets if body[start : start + len(role)] == end
            )
        tail_shapes.append(eligible)
        candidates.append(copies)
    hits = {
        (i, j, a, b)
        for (i, a, x), (j, b, y) in product(*candidates)
        if i != j and bind(((ROLES[0], x), (ROLES[1], y))) is not None
    }
    return tail_shapes, candidates, hits


def replay_scan(packet):
    local = [
        {
            (i, start): body[start : start + len(role)]
            for i, body in enumerate(packet)
            for start in offsets
            if replay.same_partition(
                role * 2, body[start : start + len(role)] + body[-len(role) :]
            )
        }
        for role, offsets in zip(ROLES, OFFSETS)
    ]
    target = signature("".join(ROLES))
    return {
        (i, j, a, b)
        for (i, a), (j, b) in product(*local)
        if i != j and signature(local[0][i, a] + local[1][j, b]) == target
    }


def check_full_eye_menu(packet, hits):
    target = signature(ROLES[0] * 2 + ROLES[1] * 2)
    checks = 0
    for i, j, a, b in product(range(len(packet)), range(len(packet)), *OFFSETS):
        if i == j:
            continue
        x, y = len(ROLES[0]), len(ROLES[1])
        values = packet[i][a : a + x] + packet[i][-x:] + packet[j][b : b + y] + packet[j][-y:]
        assert (signature(values) == target) == ((i, j, a, b) in hits)
        checks += 1
    return checks


def shuffle_suffix(body, rng):
    n = min(map(len, ROLES))
    suffix = list(body[-n:])
    for proposal in range(1, 1025):
        rng.shuffle(suffix)
        region = (body[-n - 1], *suffix)
        if all(x != y for x, y in zip(region, region[1:])):
            result = body[:-n] + tuple(suffix)
            assert all(Counter(result[-len(role) :]) == Counter(body[-len(role) :]) for role in ROLES)
            return result, proposal
    raise RuntimeError("The fixed closing-permutation proposal cap was reached")


def role_plant(seed, placement):
    rng = Random(seed)
    alphabet = range(83)
    chart = dict(zip(" ABCDEFGHIJKLMNOPQRSTUVWXYZ", rng.sample(alphabet, 83)))
    i, j, a, b = placement
    bodies = []
    for k, length in enumerate(LENGTHS):
        fixed = {}
        if k in (i, j):
            form = (i, j).index(k)
            wire = tuple(chart[c] for c in ROLES[form])
            fixed.update(enumerate(wire, (a, b)[form]))
            fixed.update(enumerate(wire, length - len(wire)))
        bodies.append(random_body(rng, length, fixed, alphabet))
    return bodies


def show_placement(row):
    i, j, a, b = row
    return [SHORT_NAMES[i], SHORT_NAMES[j], a, b]


def verify(packet, placement):
    _, _, hits = scan(packet)
    assert hits == replay_scan(packet)
    assert placement in hits


def controls():
    checked = []
    for seed, start, i, j in ((8322, 0, 0, 1), (8323, 2, 6, 8)):
        packet, _ = plant(seed, start, i, j)
        placement = (i, j) + tuple(start + len(h) - len(r) for h, r in zip(HEADS, ROLES))
        verify(packet, placement)
        checked.append({"seed": seed, "placement": show_placement(placement), "kind": "full_formula"})
    for seed, placement in ((837100, (2, 5, 18, 19)), (837101, (4, 7, 1, 5))):
        packet = role_plant(seed, placement)
        verify(packet, placement)
        i, j, a, b = placement
        packet[j] = tuple((glyph + 1) % 83 for glyph in packet[j])
        _, candidates, hits = scan(packet)
        assert hits == replay_scan(packet)
        assert any(row[:2] == (i, a) for row in candidates[0])
        assert any(row[:2] == (j, b) for row in candidates[1])
        assert placement not in hits
        checked.append(
            {
                "seed": seed,
                "placement": show_placement(placement),
                "kind": "roles_only",
                "independently_renamed_body_rejected": True,
            }
        )
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="Run time recorded by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    plants = controls()
    packet = tuple(body[1:] for body in csv_messages())
    assert tuple(map(len, packet)) == LENGTHS
    tail_shapes, candidates, hits = scan(packet)
    assert hits == replay_scan(packet)
    checks = check_full_eye_menu(packet, hits)
    rng = Random(SEED)
    null_scores = []
    proposal_counts = []
    for _ in range(NULLS):
        permuted, proposals = zip(*(shuffle_suffix(body, rng) for body in packet))
        proposal_counts.extend(proposals)
        _, _, null_hits = scan(permuted)
        assert null_hits == replay_scan(permuted)
        null_scores.append(len(null_hits))
    exceedances = sum(count >= len(hits) for count in null_scores)
    result = {
        "run_started_utc": args.utc,
        "roles": ROLES,
        "prefix_length": PREFIX,
        "eye_full_menu_checks": checks,
        "tail_shape_bodies": [[SHORT_NAMES[i] for i in arm] for arm in tail_shapes],
        "local_copy_hits": [[[SHORT_NAMES[i], a] for i, a, _ in arm] for arm in candidates],
        "joint_hits": [show_placement(row) for row in sorted(hits)],
        "controls": plants,
        "null_seed": SEED,
        "null_score_frequency": dict(Counter(null_scores)),
        "null_role_ending_proposals": sum(proposal_counts),
        "largest_role_ending_proposal_count": max(proposal_counts),
        "inclusive_tail": (1 + exceedances) / (1 + NULLS),
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "roles.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
