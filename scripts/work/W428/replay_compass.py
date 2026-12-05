"""Reconstruct the compass menu in Cartesian coordinates and replay its ranks."""

import argparse
import hashlib
import json
import time
from collections import Counter
from fractions import Fraction
from itertools import permutations, product

import replay
import replay_followups as independent
import replay_frames
import screen


def cartesian_menu():
    points = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
    menus = []
    for reflection in (False, True):
        for turn in range(4):
            images = []
            for x, y in points:
                if reflection:
                    x = -x
                for _ in range(turn):
                    x, y = y, -x
                images.append(points.index((x, y)))
            menus.append(images)
    return menus


def expected(edges, board, blocks):
    slot_at = {v: i for i, block in enumerate(blocks) for v in block}
    probability = {}
    for g, h in set((slot_at[x], slot_at[y]) for half in edges for x, y, _ in half):
        choices = permutations(blocks[g], 2) if g == h else product(blocks[g], blocks[h])
        options = [board[0][q][v] for q, v in choices]
        probability[g, h] = [Fraction(k, len(options)) for k in map(sum, zip(*options))]
    return [
        list(map(sum, zip(*(probability[slot_at[x], slot_at[y]] for x, y, _ in half))))
        for half in edges
    ]


def chosen_counts(counts, compare):
    role = max(range(24), key=lambda r: compare[0][r][counts[0][r]])
    return role, compare[1][role][counts[1][role]]


def verify_draws(edges, board, identity, compare, strata, seed, n, receipt):
    assignment = replay_frames.agreement_counts(edges, board, identity)
    assert assignment == receipt["counts"]
    assert seed == receipt["seed"] and n == receipt["draws"]
    observed, threshold = chosen_counts(assignment, compare)
    assert observed == receipt["setting"]

    exceed = 1
    frequencies = Counter()
    digest = hashlib.sha256()
    for assignment in independent.assignment_stream(range(len(identity)), seed, n, strata):
        names = [assignment[k] for k in identity]
        scores = replay_frames.agreement_counts(edges, board, names)
        role, v = chosen_counts(scores, compare)
        exceed += v >= threshold
        frequencies[role] += 1
        digest.update((",".join(map(str, scores[0]+scores[1]))+"\n").encode())
    assert digest.hexdigest() == receipt["all_scores_sha256"]
    assert receipt["selection_frequency"] == [frequencies[r] for r in range(24)]
    assert receipt["tail_numerator"] == exceed
    return n


def packet_decision(packet, expected_counts, means, compare):
    for arm in ("uniform", "stratified"):
        assert expected_counts == packet[arm]["counts"]
    role, _ = chosen_counts(expected_counts, compare)
    assert role == packet["uniform"]["setting"] == packet["stratified"]["setting"]
    excess = [[expected_counts[g][role] - mean[g][role] for g in (0, 1)] for mean in means]
    assert [list(map(str, row)) for row in excess] == packet["selected_excess_by_arm"]
    call = all(min(vals)>0 for vals in excess) and all(
        Fraction(packet[a]["tail_numerator"], packet[a]["draws"]+1) <= Fraction(1, 20)
        for a in ("uniform", "stratified")
    )
    assert packet["called"] == call
    return call


def run(utc):
    start = time.perf_counter()
    _, graph, _, _, tags, _, _ = replay.recover_graph()
    source = screen.RESULTS / "compass.json"
    rec = json.loads(source.read_bytes())
    menu = cartesian_menu()
    assert menu == rec["transforms"]
    edges = [tuple((a, b, 0) for a, b in half) for half in graph]
    board = {
        0: [
            [tuple(chart[a[r]] == b[r] for chart in menu for r in range(3)) for b in tags]
            for a in tags
        ]
    }
    cells = [board[0][i][j] for i, j in permutations(range(len(tags)), 2)]
    sets = {}
    for r, relation in enumerate(zip(*cells)):
        sets.setdefault(relation, []).append(r)
    assert list(sets.values()) == rec["aliases"]
    blocks = [b["vertices"] for b in independent.joint_degree_bands(graph, len(tags))]
    assert blocks == rec["degree_blocks"]
    means = [expected(edges, board, b) for b in ([list(range(len(tags)))], blocks)]
    assert [[list(map(str, half)) for half in arm] for arm in means] == rec["means"]
    compare = replay_frames.center_tables(edges, means[0])

    names = range(len(tags))
    draws = verify_draws(edges, board, names, compare, None, 42816001, 9999, rec["eye"]["uniform"])
    draws += verify_draws(edges, board, names, compare, blocks, 42816002, 9999, rec["eye"]["stratified"])
    packet_decision(rec["eye"], replay_frames.agreement_counts(edges, board, names), means, compare)
    confirmed = []
    counts = Counter()
    for i, case in enumerate(rec["controls"]):
        setting = 5*i % 24
        assert case["plant_setting"] == setting and case["index"] == i
        p, q = case["positive_naming"], case["null_naming"]
        for arm, mapping, seeds in (("positive", p, (42841000+i, 42843000+i)), ("null", q, (42842000+i, 42844000+i))):
            assert all({mapping[x] for x in block} == set(block) for block in blocks)
            scores = replay_frames.agreement_counts(edges, board, mapping)
            counts[arm] += packet_decision(case[arm], scores, means, compare)
            if i < 3 or i >= 29:
                for scope, strata, seed in zip(("uniform", "stratified"), (None, blocks), seeds):
                    draws += verify_draws(edges, board, mapping, compare, strata, seed, 1999, case[arm][scope])
        assert [row[setting] for row in case["positive"]["uniform"]["counts"]] == case["planted_after"]
        if i < 3 or i >= 29:
            confirmed.append(i)
            pos, null, before, after, accepted = replay_frames.regenerate(
                edges, board, means[0], blocks, setting, 42840000+i
            )
            assert (pos, null, before, after, accepted) == (p, q, case["planted_before"],
                                                          case["planted_after"], case["accepted_swaps"])
    assert counts["positive"] == rec["positive_calls"] and counts["null"] == rec["null_calls"]
    assert (counts["positive"] >= 24 and counts["null"] <= 2) == rec["qualified"]
    screen.write_receipt("replay_compass", {
        "utc_start": utc, "checked_randomization_draws": draws, "control_cases": len(rec["controls"]),
        "detailed_twin_cases": confirmed, "input_sha256": screen.sha(source),
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
