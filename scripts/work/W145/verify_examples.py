"""Replay the portable counterexamples using only the two compact receipts."""

from collections import defaultdict, deque
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W145"
P = 83


def record(file):
    return json.loads((RESULTS / file).read_bytes())["example"]


def quadratic(parameters):
    left, right, add = parameters
    squares = {(x * x) % P for x in range(1, P)}
    return [(add + d * (left if d in squares else right)) % P for d in range(P)]


def literal_tables(chart, key):
    inverse_chart = {rank: label for label, rank in enumerate(chart)}
    assert len(inverse_chart) == P and set(inverse_chart) == set(range(P))
    assert set(key) == set(range(P))
    forward = [[inverse_chart[(s + key[(b - s) % P]) % P] for b in range(P)] for s in chart]
    assert all(len(set(row)) == P for row in forward)
    reverse = [dict() for _ in range(P)]
    for state, row in enumerate(forward):
        for rank, target in enumerate(row):
            assert target not in reverse[rank]
            reverse[rank][target] = state
    return forward, reverse


def replay(tables, rank, names, expected):
    forward, reverse = tables
    current = expected[0]
    for name, actual in zip(names, expected[1:]):
        b = rank[name]
        output = forward[current][b]
        assert output == actual and reverse[b][actual] == current and output != current
        current = output
    assert len(names) + 1 == len(expected)
    return len(names)


def wrong_count(forecasts, truth):
    assert [len(row) for row in forecasts] == [len(row) for row in truth]
    return sum(a is not None and a != b for line, actual in zip(forecasts, truth)
               for a, b in zip(line, actual))


def alias():
    example = record("alias_receipt.json")
    packet, answer = example["packet"], example["answer"]
    rank = dict(answer["ranks"])
    chart = answer["chart"]
    reported = packet["chart"].copy()
    if answer["fault"]:
        a, b = answer["fault"]
        reported[a], reported[b] = reported[b], reported[a]
    assert chart == reported
    base = literal_tables(chart, quadratic(answer["base_parameters"]))
    alternate = literal_tables(chart, answer["other_key"])
    horizon = answer["dose"] + 1
    base_truth, alternative_truth = [], []
    moves = 0
    for i, (window, actual) in enumerate(zip(packet["windows"], answer["windows"])):
        mixed = actual["glyphs"]
        names = actual["names"]
        assert names == window["names"]
        if i == 3:
            edited = names.copy()
            edited[horizon - 2] = answer["donor"]
            shared = answer["edited_glyphs"]
            moves += replay(base, rank, edited, shared)
            moves += replay(alternate, rank, names, mixed)
        else:
            shared = mixed
            moves += 2 * replay(base, rank, names, shared)
        assert mixed[:horizon] == shared[:horizon] == window["glyphs"]
        base_truth.append(shared[horizon:])
        alternative_truth.append(mixed[horizon:])
    assert wrong_count(example["forecast"], base_truth) == 0
    wrong = wrong_count(example["forecast"], alternative_truth)
    assert wrong == example["evaluation"]["forecast_actual"]["wrong"] > 0
    return {"moves": moves, "incorrect_forecasts_in_mixed_world": wrong}


def incidence_contradiction(packet, wrong_chart, added_glyph):
    windows = packet["windows"]
    rows = [(wrong_chart[left], name, wrong_chart[right])
            for w in windows for left, name, right in zip(w["glyphs"], w["names"], w["glyphs"][1:])]
    target_window = windows[-1]
    incoming = wrong_chart[target_window["glyphs"][-1]]
    new_name = target_window["names"][len(target_window["glyphs"]) - 1]
    outgoing = wrong_chart[added_glyph]
    new_cell = incoming, new_name, outgoing
    groups = defaultdict(list)
    for row in rows:
        groups[(row[2] - row[0]) % P].append(row)
    edges = defaultdict(list)
    for group in groups.values():
        for left, right in combinations(group, 2):
            edges[left[1]].append((left, right))
            edges[right[1]].append((right, left))

    possibilities = []
    for old in groups[(outgoing - incoming) % P]:
        queue = deque([(old[1], [])])
        visited = {old[1]}
        while queue:
            name, path = queue.popleft()
            if name == new_name:
                prior_offset = sum(right[0] - left[0] for left, right in path) % P
                incoming_offset = (incoming - old[0]) % P
                if prior_offset != incoming_offset:
                    possibilities.append({
                        "new_cell": new_cell, "same_increment_old_cell": old,
                        "signed_equations": path, "prior_offset": prior_offset,
                        "offset_after_observation": incoming_offset,
                    })
                break
            for left, right in edges[name]:
                if right[1] not in visited:
                    queue.append((right[1], path + [(left, right)]))
                    visited.add(right[1])
    assert possibilities, "the example should refute the competing chart by a signed cycle"
    return min(possibilities, key=lambda result: len(result["signed_equations"]))


def leaf():
    example = record("leaf_receipt.json")
    packet, answer = example["packet"], example["answer"]
    ranks = dict(answer["ranks"])
    chart = packet["chart"]
    a, b = answer["fault_pair"]
    alternate_chart = chart.copy()
    alternate_chart[a], alternate_chart[b] = alternate_chart[b], alternate_chart[a]
    assert alternate_chart == answer["second_chart"]
    first = literal_tables(chart, quadratic(answer["base_parameters"]))
    second = literal_tables(alternate_chart, answer["second_key"])
    observed = [glyph for window in packet["windows"] for glyph in window["glyphs"]]
    assert observed.count(a) == 1 and b == min(set(range(P)) - set(observed))
    prefix_moves = answer["dose"]
    cutoff = prefix_moves + 1
    moves = changed = 0
    for window, actual, alternative in zip(packet["windows"], answer["windows"], answer["alternative_paths"]):
        glyphs = actual["glyphs"]
        moves += replay(first, ranks, actual["names"], glyphs)
        moves += replay(second, ranks, actual["names"], alternative)
        assert glyphs[:cutoff] == alternative[:cutoff] == window["glyphs"]
        changed += sum(a != b for a, b in zip(glyphs[cutoff:cutoff + 8], alternative[cutoff:cutoff + 8]))
    assert changed == sum(len(group) for group in example["evaluation"]["suffix_differences"]) > 0
    return {"moves": moves, "disclosed_moves_per_world": prefix_moves * 4,
            "different_glyphs_in_next_eight_blocks": changed,
            "refute_alternate_after_reported_world_step": incidence_contradiction(
                packet, alternate_chart, answer["base_paths"][-1][cutoff]
            ),
            "refute_reported_after_alternate_world_step": incidence_contradiction(
                packet, chart, answer["alternative_paths"][-1][cutoff]
            )}


if __name__ == "__main__":
    print(json.dumps({"visible_key_change": alias(), "terminal_coordinate": leaf()}, indent=2))
