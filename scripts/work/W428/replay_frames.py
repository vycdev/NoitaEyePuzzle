"""Audit typed W428 comparisons against native geometry and scalar role rules."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product

import replay
import replay_followups as independent
import screen
from work.W349.replay import physical


def native_grouping():
    palette, graph, witnesses, windows, tags, _, _ = replay.recover_graph()
    raw, _ = physical()
    source = json.loads(screen.MESSAGES.read_bytes())["messages"]
    expected_body = {}
    supports = defaultdict(set)
    for name, message in source.items():
        name = name[0].upper() + name[-1]
        shapes = []
        rows = message["rendered_stream"].rstrip("5").split("5")
        for a, b in zip(rows[::2], rows[1::2]):
            for x in range(0, len(a), 3):
                if x+1 < len(a) and x < len(b):
                    shapes.append(False)
                if x+2 < min(len(a), len(b)):
                    shapes.append(True)
        assert len(shapes) == len(raw[name])
        expected_body[name] = shapes[1:]
        for label, down in zip(raw[name][1:], expected_body[name]):
            supports[label].add(int(down))
    panels = {row["row"]: row["panels"] for row in windows}
    typed = []
    for group, keyed in zip(graph, witnesses):
        edges = []
        for (u, v), item in zip(group, keyed):
            assert [palette[u], palette[v]] == item["pair"]
            shapes = set()
            for row, i, j in item["witnesses"]:
                a, b = panels[row]
                assert raw[a][1+i] == palette[u] and raw[b][1+j] == palette[v]
                shapes.add((expected_body[a][i], expected_body[b][j]))
            edges.append((u, v, tuple(sorted(shapes))))
        typed.append(edges)
    bands = defaultdict(list)
    for i, label in enumerate(palette):
        bands[tuple(sorted(supports[label]))].append(i)
    return typed, dict(sorted(bands.items())), tags


def view_adapter(tags, mode, role, down):
    reflect = down and mode in (1, 3) and role != 2
    slot = (1 - role) if reflect else role
    value = tags[slot]
    return (value + 1) % 4 + 1 if down and value and mode in (2, 3) else value


def scalar_board(graph, tags):
    unique = {shapes for half in graph for _, _, shapes in half}
    board = {}
    for shapes in unique:
        board[shapes] = [
            [
                tuple(all(view_adapter(a, m, r, up_type) == view_adapter(b, m, r, down_type)
                          for up_type, down_type in shapes) for m in range(4) for r in range(3))
                for b in tags
            ]
            for a in tags
        ]
    return board


def expectations(graph, blocks, board):
    block_for = {v: i for i, block in enumerate(blocks) for v in block}
    supported = {
        (shapes, block_for[u], block_for[v]) for half in graph for u, v, shapes in half
    }
    masks_agree = defaultdict(set)
    rates = {}
    for shapes, i, j in supported:
        use = permutations(blocks[i], 2) if i == j else product(blocks[i], blocks[j])
        outcomes = [board[shapes][a][b] for a, b in use]
        rates[shapes, i, j] = [Fraction(hits, len(outcomes)) for hits in map(sum, zip(*outcomes))]
        for a, b in combinations(range(12), 2):
            if any(row[a] != row[b] for row in outcomes):
                masks_agree[a].add(b)
    expected = []
    for half in graph:
        expected.append(list(map(sum, zip(*(rates[s, block_for[x], block_for[y]] for x, y, s in half)))))
    aliases = []
    for k in range(12):
        existing = next((group for group in aliases if k not in masks_agree[group[0]]), None)
        if existing is None:
            aliases.append([k])
        else:
            existing.append(k)
    return expected, aliases


def agreement_counts(graph, board, assignment):
    return [list(map(sum, zip(*(board[s][assignment[a]][assignment[b]] for a, b, s in group)))) for group in graph]


def center_tables(graph, means):
    return [
        [tuple(Fraction(c)-m for c in range(len(edges)+1)) for m in group]
        for edges, group in zip(graph, means)
    ]


def winner(count, centered):
    s = max(range(12), key=lambda k: centered[0][k][count[0][k]])
    return s, centered[0][s][count[0][s]], centered[1][s][count[1][s]]


def verify_eval(graph, board, centered, n, blocks, identity, seed, draws, rec):
    assert rec["seed"] == seed and rec["draws"] == draws
    score = agreement_counts(graph, board, identity)
    assert score == rec["counts"]
    setting, early, late = winner(score, centered)
    assert rec["selected"] == setting and list(map(str, (early, late))) == rec["excess_counts"]

    count = 1
    selections = Counter()
    digest = hashlib.sha256()
    for assignment in independent.assignment_stream(range(n), seed, draws, blocks):
        renaming = [assignment[v] for v in identity]
        scores = agreement_counts(graph, board, renaming)
        idx, _, trial = winner(scores, centered)
        selections[idx] += 1
        count += trial >= late
        digest.update((",".join(map(str, scores[0]+scores[1]))+"\n").encode())
    assert digest.hexdigest() == rec["all_scores_sha256"]
    assert count == rec["tail_numerator"]
    assert [selections[i] for i in range(12)] == rec["role_frequencies"]
    called = early > 0 and late > 0 and Fraction(count, draws+1) <= Fraction(1, 20)
    assert rec["called"] == called
    return draws


def regenerate(graph, board, means, blocks, setting, seed):
    rand = random.Random(seed)
    pos, null = [
        dict((x, y) for block in blocks for x, y in zip(block, rand.sample(block, len(block))))
        for _ in range(2)
    ]
    switches = [p for block in blocks for p in combinations(block, 2)]

    def count(mapping):
        return [sum(board[s][mapping[x]][mapping[y]][setting] for x, y, s in edges) for edges in graph]

    def worth(pair_counts):
        a, b = [(pair_counts[g]-means[g][setting])/len(edges) for g, edges in enumerate(graph)]
        return min(a, b), a+b

    initial = count(pos)
    last = initial
    score = worth(last)
    n_accept = 0
    for _ in range(4000):
        x, y = rand.choice(switches)
        pos[x], pos[y] = pos[y], pos[x]
        trial_counts = count(pos)
        trial = worth(trial_counts)
        if trial > score:
            last = trial_counts
            score = trial
            n_accept += 1
        else:
            pos[x], pos[y] = pos[y], pos[x]
    return [pos[x] for x in range(len(pos))], [null[x] for x in range(len(null))], initial, last, n_accept


def run(utc):
    start = time.perf_counter()
    source = screen.RESULTS / "frames.json"
    rec = json.loads(source.read_bytes())
    graph, bands, tags = native_grouping()
    n = len(tags)
    for group, table in zip(graph, rec["orientation_signatures"]):
        reconstructed = [[a, b, sum(2**(2*s + t) for s, t in shapes)] for a, b, shapes in group]
        assert reconstructed == table
    assert [{"support": list(s), "vertices": b} for s, b in bands.items()] == rec["blocks"]
    blocks = list(bands.values())
    board = scalar_board(graph, tags)
    means, aliases = expectations(graph, blocks, board)
    assert [list(map(str, m)) for m in means] == rec["means"]
    assert aliases == rec["alias_classes"]
    lookup = center_tables(graph, means)
    draws = verify_eval(graph, board, lookup, n, blocks, range(n), 42814001, 9999, rec["eye"])
    checked_views = set()
    checked_twins = []
    positives = nulls = 0
    for i, case in enumerate(rec["controls"]):
        setting = 5*i % 12
        mode = setting // 3
        assert setting == case["setting"] and i == case["index"]
        pos, null = case["positive_naming"], case["null_naming"]
        for naming in (pos, null):
            assert all(set(block) == {naming[v] for v in block} for block in blocks)
        for arm, naming in (("positive", pos), ("null", null)):
            assert agreement_counts(graph, board, naming) == case[arm]["counts"]
        positives += case["positive"]["called"]
        nulls += case["null"]["called"]
        assert [out[setting] for out in case["positive"]["counts"]] == case["planted_final_counts"]
        if mode not in checked_views:
            checked_views.add(mode)
            checked_twins.append(i)
            p, q, before, after, accepted = regenerate(graph, board, means, blocks, setting, 42830000+i)
            assert p == pos and q == null
            assert before == case["planted_start_counts"] and after == case["planted_final_counts"]
            assert accepted == case["accepted_swaps"]
            draws += verify_eval(graph, board, lookup, n, blocks, p, 42831000+i, 1999, case["positive"])
            draws += verify_eval(graph, board, lookup, n, blocks, q, 42832000+i, 1999, case["null"])
    assert positives == rec["positive_calls"] and nulls == rec["null_calls"]
    assert (positives >= 24 and nulls <= 2) == rec["qualified"]
    screen.write_receipt("replay_frames", {
        "utc_start": utc, "checked_randomization_draws": draws, "control_cases": len(rec["controls"]),
        "detailed_twin_cases": checked_twins, "checked_oriented_edges": list(map(len, graph)),
        "input_sha256": screen.sha(source),
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
