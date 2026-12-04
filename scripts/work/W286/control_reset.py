"""Exhaustive four-card physical qualification of signed reset scoping."""

from collections import Counter
from itertools import permutations, product

from reset_graph import Fold, Unfolded, match_fold, reset_groups, trie_from_csv
from replay_reset import check_proof, replay_witness
from native import solve_many

WORDS = tuple(product((1, 2), repeat=3))
DECKS = tuple(permutations(range(4)))


def canonical(values):
    rename = {}
    return tuple(rename.setdefault(value, len(rename)) for value in values)


def physical_trace(word, push_actions):
    position = list(range(4))
    observed = []
    for action in word:
        position = [push_actions[action - 1][site] for site in position]
        observed.append(position.index(0))
    return tuple(observed)


def four_card_oracle():
    """Use a fixed first reset and enumerate all relative resets for the second."""
    literal = {pair: set() for pair in product(WORDS, repeat=2)}
    for actions in product(DECKS, repeat=2):
        traces = {word: physical_trace(word, actions) for word in WORDS}
        for pair, outputs in literal.items():
            a, b = pair
            outputs.add((traces[a], traces[b]))
    common = {pair: {canonical(a + b) for a, b in outputs} for pair, outputs in literal.items()}
    independent = {pair: {canonical(a + tuple(reset[c] for c in b))
                          for a, b in outputs for reset in DECKS}
                   for pair, outputs in literal.items()}
    assert all(common[pair] <= independent[pair] for pair in literal)
    return {"common": common, "independent": independent}


def tiny_case(words, rows, law):
    groups = reset_groups(law, len(words))
    raw = Unfolded(words, rows, groups)
    fold = Fold(raw)
    trie = trie_from_csv(words, rows, groups)
    graph, translate = match_fold(raw, fold, trie)
    if fold.collisions:
        proof = fold.proof()
        check_proof(proof, rows, groups, lambda a, b: words[a[0]][a[1] - 1] == words[b[0]][b[1] - 1])
    return fold, graph, trie, translate


def exact_controls():
    oracle = four_card_oracle()
    shapes = sorted({canonical(output) for output in product(range(4), repeat=6)})
    assert len(shapes) == 187
    counts = {law: Counter() for law in oracle}
    cases = []
    replays = []
    for law, feasible in oracle.items():
        for words, legal in feasible.items():
            for output in shapes:
                rows = (output[:3], output[3:])
                allowed = output in legal
                fold, graph, trie, translate = tiny_case(words, rows, law)
                counts[law]["queries"] += 1
                if fold.collisions:
                    assert not allowed
                    counts[law]["fold_collisions"] += 1
                else:
                    cases.append((graph, 4, {}))
                    replays.append((law, allowed, words, rows, trie, translate))

    replies = solve_many(cases, "exact", 3, 1, 28600, hard_limit=180)
    for (graph, _, _), (law, allowed, words, rows, trie, translate), (colors, result) in zip(cases, replays, replies):
        assert result["status"] == ("SAT" if allowed else "EMPTY"), (law, words, rows, result)
        if colors is None:
            counts[law]["finite_capacity_only_rejections"] += 1
        else:
            groups = reset_groups(law, len(words))
            replay_witness(graph, colors, trie, translate, words, rows, groups, 4)
            counts[law]["full_witnesses_replayed"] += 1
    return {"words_per_body": len(WORDS), "canonical_output_patterns": len(shapes),
            "action_permutation_pairs": len(DECKS) ** 2, "relative_independent_resets": len(DECKS),
            "arms": counts}


def modified_controls():
    words = ((1, 1, 1),) * 3
    first, changed, impossible = (1, 2, 3), (1, 2, 0), (1, 2, 2)
    cases = (
        ("common_legal", "common", (first, first), True),
        ("common_one_change", "common", (first, changed), False),
        ("independent_same_change", "independent", (first, changed), True),
        ("independent_one_change", "independent", (first, impossible), False),
        ("common_conflicts_side_passes", "common", (first, changed, first), False),
        ("side_legal", "side", (first, changed, first), True),
        ("side_one_change", "side", (first, changed, changed), False),
        ("independent_passes_side_conflict", "independent", (first, changed, changed), True),
    )
    outcome = {}
    for name, law, rows, feasible in cases:
        wt = words[:len(rows)]
        group = reset_groups(law, len(rows))
        fold, graph, trie, crosswalk = tiny_case(wt, rows, law)
        assert bool(fold.collisions) != feasible
        if feasible:
            [(colors, info)] = solve_many([(graph, 4, {})], "exact", 3, 1, 28600, hard_limit=5)
            assert info["status"] == "SAT"
            outcome[name] = replay_witness(graph, colors, trie, crosswalk, wt, rows, group, 4)
            continue
        proof = fold.proof()
        outcome[name] = check_proof(proof, rows, group, lambda _a, _b: True)
        if name == "common_one_change":
            mutations = [
                (proof, reset_groups("independent", len(rows))),
                ({**proof, "merges": proof["merges"][:-1]}, group),
                ({**proof, "pairs": [(0, 0)]}, group),
            ]
            for altered, groups in mutations:
                try:
                    check_proof(altered, rows, groups, lambda _a, _b: True)
                except AssertionError:
                    continue
                raise AssertionError("corrupted conflict certificate was accepted")
            outcome[name]["corruptions_rejected"] = len(mutations)
    return outcome
