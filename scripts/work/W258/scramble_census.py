"""Exact synthetic source ambiguity under W258's within-word scramble law."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import prod
import time

import coverage
import plural
import screen


SINGULAR = (screen.SHORT_WORDS, screen.LONG_WORDS, coverage.TRAINING, coverage.SUFFIX_STARTS)
PLURAL = (plural.SHORT, plural.LONG, plural.TRAINING, plural.SUFFIX_STARTS)


def canonical_labels(text):
    return tuple(2 * (ord(letter) - ord("A")) + text[:i].count(letter) % 2 for i, letter in enumerate(text))


def source_fragments(word_forms):
    fragments = defaultdict(list)
    cursor = 0
    for words in word_forms:
        previous = Counter()
        for word in words:
            fragments[word].append((cursor, previous.copy()))
            previous.update(word)
            cursor += len(word)
    return fragments


def emissions(arranged, offset, prior):
    counts = prior.copy()
    result = []
    for i, letter in enumerate(arranged):
        tag = 2 * (ord(letter) - ord("A")) + counts[letter] % 2
        result.append((offset + i, tag))
        counts[letter] += 1
    return tuple(result)


def prepare(spec):
    short, long, training, suffix_at = spec
    words = (short, long)
    texts = tuple("".join(form) for form in words)
    first_width = len(texts[0])
    training_cells = set(training[0]) | {first_width + i for i in training[1]}
    suffix_cells = tuple(range(suffix_at[0], first_width)) + tuple(range(first_width + suffix_at[1], sum(map(len, texts))))
    reference = canonical_labels(texts[0]) + canonical_labels(texts[1])
    fragments = source_fragments(words)
    possibilities = {
        word: sorted({"".join(arranged) for arranged in permutations(word)})
        for word in short
    }
    by_word = {}
    for word, options in possibilities.items():
        choices = {}
        for choice in options:
            entries = tuple(entry for offset, prior in fragments[word] for entry in emissions(choice, offset, prior))
            # Recompute the same contributions from direct prefix counts after changing just that word.
            changed = tuple("".join(choice if token == word else token for token in leg) for leg in words)
            oracle = canonical_labels(changed[0]) + canonical_labels(changed[1])
            assert all(oracle[position] == label for position, label in entries)
            choices[choice] = entries
        by_word[word] = choices
    return reference, training_cells, suffix_cells, by_word


def domains(parts, target):
    return {
        word: Counter(tuple((index, label) for index, label in cells if index in target) for cells in choices.values())
        for word, choices in parts.items()
    }


def binding_search(reference, parts, target, save_aliases=False):
    words = tuple(parts)
    if save_aliases:
        options = [tuple((choice, cells, 1) for choice, cells in parts[word].items()) for word in words]
    else:
        groups = domains(parts, target)
        options = [tuple((None, cells, weight) for cells, weight in groups[word].items()) for word in words]
    aliases = []

    def visit(depth, forward, reverse, previous, weight):
        if depth == len(options):
            if save_aliases:
                aliases.append(previous)
            return weight
        total = 0
        for choice, assignments, frequency in options[depth]:
            candidate = forward.copy()
            inverse = reverse.copy()
            for i, tag in assignments:
                glyph = reference[i]
                if candidate.get(tag, glyph) != glyph or inverse.get(glyph, tag) != tag:
                    break
                candidate[tag] = glyph
                inverse[glyph] = tag
            else:
                total += visit(depth + 1, candidate, inverse, previous + (choice,), weight * frequency)
        return total

    return visit(0, {}, {}, (), 1), aliases


def within_assignment(reference, cells):
    return all((a == b) == (reference[i] == reference[j]) for (i, a), (j, b) in combinations(cells, 2))


def pair_matrix_search(reference, parts, target):
    groups = domains(parts, target)
    possibilities = [tuple(group.items()) for group in reversed(groups.values())]
    active = [tuple(i for i, (cells, _) in enumerate(group) if within_assignment(reference, cells))
              for group in possibilities]
    pairs = {}
    for first, later in combinations(range(len(possibilities)), 2):
        earlier_group, later_group = possibilities[first], possibilities[later]
        adjacency = {}
        for a in active[first]:
            left = earlier_group[a][0]
            mask = 0
            for b in active[later]:
                right = later_group[b][0]
                if all((t == u) == (reference[i] == reference[j]) for (i, t), (j, u) in product(left, right)):
                    mask |= 1 << b
            adjacency[a] = mask
        pairs[first, later] = adjacency
    initial = tuple(sum(1 << i for i in eligible) for eligible in active)

    def visit(depth, supported):
        if not supported:
            return 1
        current, *rest = supported
        total = 0
        while current:
            bit = current & -current
            current ^= bit
            index = bit.bit_length() - 1
            reduced = tuple(mask & pairs[depth, later][index]
                            for later, mask in enumerate(rest, depth + 1))
            total += possibilities[depth][index][1] * visit(depth + 1, reduced)
        return total

    return visit(0, initial)


def forecast_shape(tags, training, suffix):
    references = {tags[i] for i in training}
    forecasts = [tags[i] for i in suffix if tags[i] in references]
    return len(forecasts), len(set(forecasts))


def count(spec):
    reference, training, suffix, parts = prepare(spec)
    target = set(range(len(reference)))
    baseline = forecast_shape(reference, training, suffix)
    total = prod(map(len, parts.values()))
    trained, _ = binding_search(reference, parts, training)
    full, aliases = binding_search(reference, parts, target, True)
    assert trained == pair_matrix_search(reference, parts, training)
    assert full == pair_matrix_search(reference, parts, target)
    assert tuple(parts) in aliases
    assert len(aliases) == full
    altered = list(reference)
    duplicate = next(i for i in sorted(training) if reference[i] in [reference[j] for j in training if j < i])
    altered[duplicate] = 82
    false_count, _ = binding_search(altered, parts, training)
    assert false_count == pair_matrix_search(altered, parts, training) == 0
    proof = []
    hist = Counter()
    at_least_original = 0
    for variants in aliases:
        mapping = dict(zip(parts, variants))
        pair = tuple("".join(mapping[word] for word in form) for form in spec[:2])
        tags = canonical_labels(pair[0]) + canonical_labels(pair[1])
        assert coverage.blocks(tags) == coverage.blocks(reference)
        shape = forecast_shape(tags, training, suffix)
        hist[shape] += 1
        at_least_original += shape[0] >= baseline[0] and shape[0] >= 4 and shape[1] >= 2
        if len(proof) < 12:
            proof.append(pair)
    return {"word_permutation_counts": {word: len(choices) for word, choices in parts.items()},
            "total": total, "exact_training": trained, "exact_full": full,
            "at_least_original": at_least_original, "false_training_refs": false_count,
            "original_forecast_shape": baseline, "forecast_shapes": [[shape, n] for shape, n in sorted(hist.items())],
            "example_pairs": proof}


def main():
    started = time.monotonic()
    results = {"singular": count(SINGULAR), "plural": count(PLURAL)}
    results["seconds"] = time.monotonic() - started
    screen.dump(screen.RESULTS / "scramble_census.json", results)


if __name__ == "__main__":
    main()
