"""Verify ring-order exclusions via exact support and independent certificates."""

import hashlib
import json
import random
import time
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

from coverage import FRAMES, INNER, INVENTORIES, OUTER, PARTITIONS, SIZE, split_groups
from trial import BULK, NOTE, PRIMARY_SEED, RANK, RECEIPTS, load_inputs, pin, save


INVENTORY = INVENTORIES["case-flexible"]
PLAIN_RANKS = frozenset(RANK[letter] for letter in INVENTORY)
FORWARD = tuple(frozenset((p + shift) % SIZE for p in PLAIN_RANKS) for shift in range(SIZE))
SIGNS = list(product((1, -1), repeat=2))


def words_for(mode, signs):
    a, b = ("MK" + OUTER * 6, INNER * 4) if mode.startswith("full-") else (OUTER, INNER)
    if mode.endswith("swapped"):
        a, b = b, a
    return tuple(tuple((sign * RANK[x]) % SIZE for x in word) for word, sign in zip((a, b), signs))


def subsets_with_capacity(word):
    quota = Counter(word)
    return [
        (frozenset(letters), sum(quota[x] for x in letters))
        for count in range(1, len(quota))
        for letters in combinations(sorted(quota), count)
    ]


def reverse_relation(groups, words, inventory):
    pairs = tuple(product(*[sorted(set(word)) for word in words]))
    return {
        key: {(a, b) for a, b in pairs if all((c - a - b) % SIZE in inventory for c in labels)}
        for key, labels in groups.items()
    }


def forward_relation(groups, words, inventory):
    forward = tuple(frozenset((p + shift) % SIZE for p in inventory) for shift in range(SIZE))
    return {
        (i, j): {
            (a, b)
            for a in set(words[0])
            for b in set(words[1])
            if set(labels) <= forward[(a + b) % SIZE]
        }
        for (i, j), labels in groups.items()
    }


def initial_domains(words):
    return [[set(word) for _ in word] for word in words]


def prune_arc(domains, relations, changes):
    for (i, j), pairs in sorted(relations.items()):
        left, right = domains[0][i], domains[1][j]
        compatible = [(a, b) for a, b in pairs if a in left and b in right]
        remaining_left = {a for a, _ in compatible}
        remaining_right = {b for _, b in compatible}
        for side, index, available, remaining in (
            (0, i, left, remaining_left),
            (1, j, right, remaining_right),
        ):
            removed = available - remaining
            if removed:
                available.difference_update(removed)
                changes.append(("arc", side, index, sorted(removed), (i, j)))
                if not available:
                    return ("empty", side, index)
    return None


def prune_quotas(domains, capacities, changes):
    for side, subsets in enumerate(capacities):
        for letters, capacity in subsets:
            row = domains[side]
            confined = sum(available <= letters for available in row)
            if confined > capacity:
                return ("hall", side, sorted(letters))
            if confined == capacity:
                for i, available in enumerate(row):
                    if available <= letters:
                        continue
                    removed = available & letters
                    if removed:
                        available.difference_update(removed)
                        changes.append(("quota", side, i, sorted(removed), sorted(letters)))
    return None


def propagate(words, relations):
    domains = initial_domains(words)
    capacities = [subsets_with_capacity(word) for word in words]
    changes = []
    while True:
        before = len(changes)
        failure = prune_arc(domains, relations, changes)
        if failure is None:
            failure = prune_quotas(domains, capacities, changes)
        if failure is not None or len(changes) == before:
            return failure, changes


def replay_deletions(words, forward, failure, changes):
    domains = initial_domains(words)
    quotas = [Counter(word) for word in words]
    for reason, side, index, removed, witness in changes:
        assert domains[side][index] >= set(removed)
        if reason == "arc":
            i, j = witness
            assert index == (i, j)[side]
            other_index = (j, i)[side]
            for rank in removed:
                opposite = domains[1 - side][other_index]
                options = ((rank, b) for b in opposite) if side == 0 else ((a, rank) for a in opposite)
                assert not any(pair in forward[i, j] for pair in options)
        else:
            assert reason == "quota"
            letters = set(witness)
            capacity = sum(quotas[side][rank] for rank in letters)
            assert domains[side][index] - letters
            assert sum(choices <= letters for choices in domains[side]) == capacity
            assert set(removed) <= letters
        domains[side][index].difference_update(removed)
    if failure:
        reason, side, witness = failure
        if reason == "empty":
            assert not domains[side][witness]
        else:
            assert reason == "hall"
            letters = set(witness)
            assert sum(choices <= letters for choices in domains[side]) > sum(
                quotas[side][rank] for rank in letters
            )


def check_relation(groups, words, inventory):
    relation = reverse_relation(groups, words, inventory)
    forward = forward_relation(groups, words, inventory)
    assert relation == forward
    failure, changes = propagate(words, relation)
    replay_deletions(words, forward, failure, changes)
    return relation, failure, changes


def distinct_walks(word):
    walks = sorted({
        tuple(word[(start + direction * t) % len(word)] for t in range(len(word)))
        for start in range(len(word))
        for direction in (1, -1)
    })
    independent = set()
    for linear in (word, word[::-1]):
        for offset in range(len(linear)):
            independent.add(linear[offset:] + linear[:offset])
    assert set(walks) == independent
    return walks


def walk_masks(outer, inner):
    columns = len(inner)
    cell_row = (1 << columns) - 1
    row_repeater = sum(1 << (i * columns) for i in range(len(outer)))
    outer_masks, inner_masks = [], []
    for phase in range(len(outer[0])):
        values = {}
        for i, sequence in enumerate(outer):
            rank = sequence[phase]
            values[rank] = values.get(rank, 0) | (cell_row << (i * columns))
        outer_masks.append(values)
    for phase in range(len(inner[0])):
        values = {}
        for j, sequence in enumerate(inner):
            rank = sequence[phase]
            values[rank] = values.get(rank, 0) | (1 << j)
        inner_masks.append({rank: mask * row_repeater for rank, mask in values.items()})
    return outer_masks, inner_masks


def literal_mask(relation, masks, total):
    surviving = (1 << total) - 1
    for (i, j), pairs in relation.items():
        group_mask = 0
        for a, b in pairs:
            group_mask |= masks[0][i][a] & masks[1][j][b]
        surviving &= group_mask
        if not surviving:
            break
    return surviving


def literal_count_direct(groups, outer, inner):
    for_check = [(i, j, frozenset(labels)) for (i, j), labels in groups.items()]
    return sum(
        all(labels <= FORWARD[(x[i] + y[j]) % SIZE] for i, j, labels in for_check)
        for x in outer
        for y in inner
    )


def observations(bodies, partition):
    return {
        key: [label for _, _, label in values]
        for key, values in split_groups(bodies, partition).items()
    }


def brute_compatible(groups, words, inventory):
    return any(
        all(all((c - a[i] - b[j]) % SIZE in inventory for c in labels) for (i, j), labels in groups.items())
        for a in set(permutations(words[0]))
        for b in set(permutations(words[1]))
    )


def verify_controls():
    cases = (
        (((0, 0, 1), (0,)), {(0, 0): [0], (1, 0): [0], (2, 0): [0]}, {0}, "hall"),
        (((0,), (0, 1)), {(0, 0): [0, 1]}, {0}, "empty"),
        (((0, 1, 1), (0, 1)), {(0, 0): [1], (1, 1): [2]}, {0, 1, 2}, None),
        (((0, 1, 2), (0,)), {(0, 0): [1], (1, 0): [1]}, {0, 1}, None),
    )
    for words, groups, inventory, expected in cases:
        _, reason, changes = check_relation(groups, words, inventory)
        assert (reason[0] if reason else None) == expected
        assert brute_compatible(groups, words, inventory) == (expected is None)
    assert any(step[0] == "quota" for step in changes)

    rng = random.Random(PRIMARY_SEED)
    false_rejections = unresolved_tiny = 0
    for _ in range(96):
        words = ((0, 1, 2), (0, 1))
        inventory = set(rng.sample(range(6), 3))
        groups = {
            (i, j): rng.sample(range(6), rng.choice((1, 1, 2)))
            for i in range(3)
            for j in range(2)
            if rng.randrange(4)
        }
        exact = brute_compatible(groups, words, inventory)
        _, failure, _ = check_relation(groups, words, inventory)
        false_rejections += bool(failure) and exact
        unresolved_tiny += not failure and not exact
    assert false_rejections == 0

    controls = 0
    text = "A calm child can make a bell. " * 7
    for prefix in FRAMES.values():
        for mode, partition in PARTITIONS.items():
            _, _, feedback = partition
            for signs in SIGNS:
                words = words_for(mode, signs)
                x, y = words
                first = tuple(x[(3 + t) % len(x)] for t in range(len(x)))
                second = tuple(y[(1 - t) % len(y)] for t in range(len(y)))
                ranks = []
                previous = 0
                for t, letter in enumerate(text):
                    index = previous if feedback else t
                    previous = (RANK[letter] + first[t % len(first)] + second[index % len(second)]) % SIZE
                    ranks.append(previous)
                raw = [50, 66][:prefix] + ranks
                groups = observations({"plant": raw[prefix:]}, partition)
                relation, failure, _ = check_relation(groups, words, PLAIN_RANKS)
                assert failure is None
                outer, inner = (distinct_walks(word) for word in words)
                mask = literal_mask(relation, walk_masks(outer, inner), len(outer) * len(inner))
                planted_bit = outer.index(first) * len(inner) + inner.index(second)
                assert mask & (1 << planted_bit)
                assert bin(mask).count("1") == literal_count_direct(groups, outer, inner)
                controls += 1
    return {
        "hand_controls": len(cases),
        "tiny_exhaustive_controls": 96,
        "tiny_false_rejections": false_rejections,
        "tiny_unresolved_unsat": unresolved_tiny,
        "supplied_order_plants": controls,
    }


def decide_instances(eyes, chart):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    summaries, logs = [], []
    for framing, prefix in FRAMES.items():
        ranks = {name: [chart_ranks[glyph] for glyph in row[prefix:]] for name, row in eyes.items()}
        for mode, partition in PARTITIONS.items():
            scopes = {name: observations({name: row}, partition) for name, row in ranks.items()}
            scopes["pooled"] = observations(ranks, partition)
            for signs in SIGNS:
                words = words_for(mode, signs)
                outer, inner = (distinct_walks(word) for word in words)
                total = len(outer) * len(inner)
                masks = walk_masks(outer, inner)
                conjunction = (1 << total) - 1
                per_scope = {}
                for name, groups in scopes.items():
                    relation, failure, changes = check_relation(groups, words, PLAIN_RANKS)
                    result = literal_mask(relation, masks, total)
                    compatible_count = bin(result).count("1")
                    assert compatible_count == literal_count_direct(groups, outer, inner)
                    assert not (failure and compatible_count)
                    if name == "pooled":
                        assert result == conjunction
                    else:
                        conjunction &= result
                    per_scope[name] = {
                        "relaxation_failure": failure,
                        "deletions": sum(len(removed) for _, _, _, removed, _ in changes),
                        "literal_compatible_settings": compatible_count,
                    }
                    logs.append({
                        "frame": framing, "mode": mode, "signs": signs, "scope": name,
                        "failure": failure, "changes": changes,
                    })
                summaries.append({
                    "frame": framing, "mode": mode, "signs": signs, "scopes": per_scope,
                    "nominal_settings": 4 * len(words[0]) * len(words[1]),
                    "effective_settings": total,
                })
    return summaries, logs


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 3", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    controls = verify_controls()
    eyes, _, chart, pins = load_inputs()
    summaries, logs = decide_instances(eyes, chart)
    trace = save(BULK / "ring_order_deletions.json", logs)
    receipt = {
        "command": "python3 -B scripts/work/W079/ring_order.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "controls": controls,
        "inventory": INVENTORY,
        "summaries": summaries,
        "deletion_trace": trace,
        "elapsed_seconds": time.perf_counter() - started,
    }
    path = RECEIPTS / "ring_order.json"
    path.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print({"controls": controls, "instances": len(logs), "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
