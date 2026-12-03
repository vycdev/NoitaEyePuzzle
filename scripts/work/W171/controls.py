"""Physical four-card oracle and edge-matched separated-link controls."""

from itertools import combinations, permutations, product
from random import Random

from fold import ObservationFold, needed_operation_links
from returns import consecutive_conflicts, return_check
from verify import replay_certificate

CARDS = tuple(range(4))
PERMUTATIONS = tuple(permutations(CARDS))
RESETS = (CARDS, (1, 2, 3, 0))


def emit(word, operators, deck):
    observed = [deck[0]]
    for label in word[1:]:
        moved = [None] * len(deck)
        for site, destination in enumerate(operators[label]):
            moved[destination] = deck[site]
        deck = moved
        observed.append(deck[0])
    return tuple(observed)


def equality_partition(row):
    first = {}
    return tuple(first.setdefault(card, len(first)) for card in row)


def matches(words, rows, expected=None):
    primary = ObservationFold(words, rows)
    alternative = return_check(words, rows)
    assert (primary.first is not None) == bool(alternative["forced_returns"]), (words, rows)
    if expected is not None:
        assert (primary.first is not None) == expected, (words, rows)
    return primary


def exhaustive():
    # Labels 3 and 4 are the first private moves, absorbed by the given reset.
    words = [word for length in range(4) for word in product((1, 2), repeat=length)]
    seen = [[set() for _ in words] for _ in words]
    physical_pairs = 0
    for a, b in product(PERMUTATIONS, repeat=2):
        operators = {1: a, 2: b}
        emitted = [[emit((3,) + word, operators, reset) for reset in RESETS] for word in words]
        for i, j in product(range(len(words)), repeat=2):
            seen[i][j].update(product(emitted[i], emitted[j]))
            physical_pairs += len(RESETS) ** 2

    partitions = {
        length: sorted({equality_partition(row) for row in product(CARDS, repeat=length)})
        for length in range(1, 5)
    }
    tests = legal = partition_pairs = without_witness = proved_impossible = 0
    for i, j in product(range(len(words)), repeat=2):
        actions = (3,) + words[i], (4,) + words[j]
        for rows in sorted(seen[i][j]):
            matches(actions, rows, expected=False)
            tests += 1
        physical_partitions = {tuple(map(equality_partition, rows)) for rows in seen[i][j]}
        domains = [partitions[len(word)] for word in actions]
        for rows in product(*domains):
            partition_pairs += 1
            possible = rows in physical_partitions
            legal += possible
            proved = matches(actions, rows, expected=False if possible else None).first is not None
            proved_impossible += proved
            without_witness += not possible and not proved
    return {
        "decks": 4, "operation_permutation_pairs": len(PERMUTATIONS) ** 2,
        "reset_choices_per_body": len(RESETS), "word_pairs": len(words) ** 2,
        "physical_pairs": physical_pairs, "unique_literal_trace_pairs": tests,
        "partition_pairs": partition_pairs, "realized_partition_pairs": legal,
        "impossible_by_folding": proved_impossible,
        "unresolved_when_no_four_card_witness": without_witness,
        "false_conflicts": 0,
    }


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def split(words, body, index):
    free = max(map(max, words)) + 1
    return tuple(word[:index] + (free,) + word[index + 1:] if panel == body else word
                 for panel, word in enumerate(words))


def separated(seed=17103, limit=50000):
    rng = Random(seed)
    for layout in range(1, limit + 1):
        words = [
            (30 + panel,) + tuple(
                rng.choice((1, 2, 3)) if rng.randrange(4) else 4 + panel * 10 + index
                for index in range(rng.randint(4, 8))
            )
            for panel in range(2)
        ]
        operators = {label: rng.choice(PERMUTATIONS) for label in sorted(set().union(*words))}
        resets = [rng.choice(PERMUTATIONS) for _ in words]
        legal = tuple(emit(word, operators, reset) for word, reset in zip(words, resets))
        if not all(map(no_doubles, legal)):
            continue
        panel = rng.randrange(2)
        index = rng.randrange(len(legal[panel]))
        value = rng.choice([card for card in CARDS if card != legal[panel][index]])
        changed = list(legal)
        row = changed[panel]
        changed[panel] = row[:index] + (value,) + row[index + 1:]
        changed = tuple(changed)
        if not no_doubles(changed[panel]) or consecutive_conflicts(words, changed):
            continue
        if not return_check(words, changed)["forced_returns"]:
            continue

        singly_necessary = [
            (p, i) for p, word in enumerate(words) for i, label in enumerate(word)
            if label in words[1 - p]
            and not return_check(split(words, p, i), changed)["forced_returns"]
        ]
        candidates = [
            (p, i, j) for (p, i), (q, j) in combinations(singly_necessary, 2)
            if p == q and j - i > 1 and words[p][i] != words[p][j]
            and any(label not in words[1 - p] for label in words[p][i + 1:j])
        ]
        if not candidates:
            continue
        matches(words, legal, expected=False)
        proof = matches(words, changed, expected=True).certificate()
        links = needed_operation_links(proof)
        assert all(words[p][i - 1] == words[q][j - 1] for (p, i), (q, j) in links)
        replayed = replay_certificate(changed, proof, set(links))
        p, i, j = candidates[0]
        for necessary in (i, j):
            matches(split(words, p, necessary), changed, expected=False)
        return {
            "seed": seed, "layouts_examined": layout, "operation_words": words,
            "legal_rows": legal, "collision_rows": changed,
            "substitution": [panel, index + 1, legal[panel][index], value],
            "physical_permutations": operators, "physical_resets": resets,
            "necessary_cells": [[p, i + 1], [p, j + 1]], "consecutive_conflicts": 0,
            "replayed_merges": replayed, "certificate": proof, "operation_links": links,
        }
    raise AssertionError("no separated-link control found inside the frozen menu")
