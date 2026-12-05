"""Recalculate returns on legal word rotations, count multiset controls, and price power."""

import random
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import factorial, prod
from time import perf_counter

import replay
import screen


def no_doubles(word):
    return all(a != b for a, b in zip(word, word[1:]))


def repeat_count(word, exposed):
    first = screen.signature(word)
    return sum(i != first[i] for i in exposed)


def rotated_word_counts(word, exposed):
    return [
        repeat_count(shifted, exposed) if no_doubles(shifted) else None
        for offset in range(len(word))
        for shifted in (word[-offset:] + word[:-offset],)
    ]


def replay_rotations(word, exposed):
    n = len(word)
    equal_pair = [[a == b for a in word] for b in word]
    answer = []
    for offset in range(n):
        order = [(i - offset) % n for i in range(n)]
        if any(equal_pair[i][j] for i, j in zip(order, order[1:])):
            answer.append(None)
        else:
            answer.append(sum(any(equal_pair[order[i]][order[j]] for j in range(i))
                              for i in exposed))
    return answer


def changed_bucket(counts, remove, add=None):
    changed = list(counts)
    if remove:
        changed[remove] -= 1
    if add:
        changed[add] += 1
    return tuple(changed)


def multiset_histogram(multiplicities, exposed):
    n = sum(multiplicities)
    multiplicity_counts = Counter(multiplicities)
    unseen = tuple(multiplicity_counts.get(i, 0) for i in range(max(multiplicities) + 1))
    empty = (0,) * len(unseen)

    @lru_cache(maxsize=None)
    def suffix(i, fresh, seen, last):
        if i == n:
            return (1,)
        total = [0] * (1 + sum(j in exposed for j in range(i, n)))
        for remaining in range(1, len(fresh)):
            unseen_count = fresh[remaining]
            if unseen_count:
                children = suffix(i + 1, changed_bucket(fresh, remaining),
                                  changed_bucket(seen, None, remaining - 1), remaining - 1)
                for points, ways in enumerate(children):
                    total[points] += unseen_count * ways
            seen_count = seen[remaining] - (last == remaining)
            if seen_count:
                children = suffix(i + 1, fresh,
                                  changed_bucket(seen, remaining, remaining - 1), remaining - 1)
                gained = int(i in exposed)
                for points, ways in enumerate(children):
                    total[points + gained] += seen_count * ways
        return tuple(total)

    coefficients = list(suffix(0, unseen, empty, 0))
    while len(coefficients) > 1 and not coefficients[-1]:
        coefficients.pop()
    return coefficients, suffix.cache_info().currsize


def labelled_histogram(multiplicities, exposed):
    # Keep identities for every recurring glyph. One-time glyphs are exchangeable.
    initial = tuple(sorted(count for count in multiplicities if count > 1))
    singles = multiplicities.count(1)
    n = sum(multiplicities)
    base = 1 << factorial(n).bit_length()

    @lru_cache(maxsize=None)
    def finish(singletons, remaining, previous):
        i = n - singletons - sum(remaining)
        if i == n:
            return 1
        total = 0
        if singletons:
            total += singletons * finish(singletons - 1, remaining, -1)
        for label, count in enumerate(remaining):
            if count and label != previous:
                next_counts = list(remaining)
                next_counts[label] -= 1
                score = int(i in exposed and count < initial[label])
                total += base ** score * finish(singletons, tuple(next_counts), label)
        return total

    encoded = finish(singles, initial, -1)
    values = []
    while encoded:
        encoded, next_value = divmod(encoded, base)
        values.append(next_value)
    return values or [0], finish.cache_info().currsize


def small_multiset_audit():
    cases = []
    for word in [(0, 1, 0, 2), (0, 1, 0, 2, 1)]:
        for flags in product((False, True), repeat=len(word)):
            cases.append((word, {i for i, allowed in enumerate(flags) if allowed}))
    rng = random.Random(3904101)
    for _ in range(48):
        n = rng.randint(2, 7)
        cases.append((
            tuple(rng.randrange(4) for _ in range(n)),
            {i for i in range(n) if rng.getrandbits(1)},
        ))
    visited = 0
    for word, exposed in cases:
        candidates = set(permutations(word))
        visited += len(candidates)
        counts = Counter(repeat_count(candidate, exposed) for candidate in candidates
                         if no_doubles(candidate))
        literal = [counts[i] for i in range(max(counts, default=0) + 1)]
        multiplicities = list(Counter(word).values())
        assert multiset_histogram(multiplicities, exposed)[0] == literal
        assert labelled_histogram(multiplicities, exposed)[0] == literal
    return dict(cases=len(cases), unique_permutations=visited)


def summarize(per_core, observed):
    denominator = prod(sum(counts.values()) for counts in per_core)
    joint = screen.convolve(per_core)
    assert sum(joint) == denominator
    assert all(value in counts for value, counts in zip(observed, per_core))
    numerator = sum(joint[sum(observed):])
    contributors = sum(bool(hit) for hit in observed)
    expected = [float(Fraction(sum(i * amount for i, amount in counts.items()), sum(counts.values())))
                for counts in per_core]
    return dict(
        spectrum=joint, observed=observed, expected_by_core=expected, expected=sum(expected),
        p=numerator / denominator, numerator=numerator, denominator=denominator,
        calls=numerator * 100 <= denominator and contributors >= 3,
        max_score=len(joint) - 1, max_p=joint[-1] / denominator,
        capable_cores=sum(max(counts) != 0 for counts in per_core),
    )


def power(counts):
    table = Counter({(0, 0): 1})
    for orbit in counts:
        next_table = Counter()
        for (total, cores), ways in table.items():
            for value, offsets in orbit.items():
                next_table[total + value, cores + (value > 0)] += ways * offsets
        table = next_table
    denominator = sum(table.values())
    max_hit = max(total for total, _ in table)
    histogram = [sum(count for (h, _), count in table.items() if h == score)
                 for score in range(max_hit + 1)]
    critical = next((h for h in range(max_hit + 1)
                     if 100 * sum(histogram[h:]) <= denominator), None)

    def rejected(h, cores):
        return critical is not None and h >= critical and cores >= 3

    weights = [Fraction(1), Fraction(3, 2), *map(Fraction, (2, 3, 4, 8, 16))]
    result = {}
    for weight in weights:
        weighted = [(h, cores, count * weight ** h) for (h, cores), count in table.items()]
        probability = sum(count for h, cores, count in weighted if rejected(h, cores))
        probability = Fraction(probability, sum(count for _, _, count in weighted))
        result[str(weight)] = float(probability)
    limit = sum(count for (h, cores), count in table.items() if h == max_hit and rejected(h, cores))
    result["infinite"] = limit / histogram[-1]
    return dict(
        by_hits_and_cores=[[h, cores, count] for (h, cores), count in sorted(table.items())],
        critical_hits=critical, power=result,
        first_weight_at_80_percent=next((str(w) for w in weights if result[str(w)] >= .8), None),
    )


def direct_power_check(vectors, logged):
    constants = [vector for vector in vectors if len(set(vector)) == 1]
    variable = [vector for vector in vectors if len(set(vector)) > 1]
    invariant_hits = sum(vector[0] for vector in constants)
    invariant_cores = sum(vector[0] > 0 for vector in constants)
    factor = prod(map(len, constants))
    direct = Counter((sum(options) + invariant_hits,
                      sum(bool(option) for option in options) + invariant_cores)
                     for options in product(*variable))
    assert logged["by_hits_and_cores"] == [
        [h, cores, ways * factor] for (h, cores), ways in sorted(direct.items())
    ]
    return sum(direct.values())


def run():
    start = perf_counter()
    geometry = screen.load("geometry.json")
    eye = screen.load("eye.json")
    rotation_rows = {}
    stored = {}
    for pid, row in geometry["passages"].items():
        word = eye["passages"][pid]["partition"]
        exposed = set(row["exposed"]["joint"])
        rotations = rotated_word_counts(word, exposed)
        assert rotations == replay_rotations(word, exposed)
        assert rotations[0] == eye["passages"][pid]["counts"]["joint"]
        stored[pid] = rotations
        rotation_rows[pid] = Counter(points for points in rotations if points is not None)
    sets = []
    rotation_tries = 0
    for ids in geometry["max_sets"]:
        summary = summarize([rotation_rows[pid] for pid in ids], [stored[pid][0] for pid in ids])
        literal, visited = replay.cartesian_histogram([
            [points for points in stored[pid] if points is not None] for pid in ids
        ])
        assert literal == summary["spectrum"]
        rotation_tries += visited
        sets.append(dict(group=ids, **summary))

    primary = geometry["primary"]
    primary_observed = [stored[pid][0] for pid in primary]
    shuffle_rows = {}
    for pid in primary:
        word = eye["passages"][pid]["partition"]
        multiplicities = list(Counter(word).values())
        exposed = set(geometry["passages"][pid]["exposed"]["joint"])
        grouped, grouped_states = multiset_histogram(multiplicities, exposed)
        labelled, labelled_states = labelled_histogram(multiplicities, exposed)
        assert grouped == labelled
        shuffle_rows[pid] = dict(grouped_states=grouped_states, labelled_states=labelled_states,
                                 multiplicities=sorted(multiplicities), histogram=grouped)
    shuffle = summarize([
        Counter({i: count for i, count in enumerate(shuffle_rows[pid]["histogram"]) if count})
        for pid in primary
    ], primary_observed)
    masks = [set(eye["passages"][pid]["repeats"]) for pid in primary]
    regions = [set(geometry["passages"][pid]["exposed"]["joint"]) for pid in primary]
    lengths = [geometry["passages"][pid]["length"] for pid in primary]
    primary_vectors = replay.orbit_vectors(masks, regions, lengths)
    primary_power = power([Counter(vector) for vector in primary_vectors])
    power_tries = direct_power_check(primary_vectors, primary_power)
    plants = []
    for packet in screen.load("calibration.json")["packets"]:
        vectors = replay.orbit_vectors(list(map(set, packet["plant_masks"])), regions, lengths)
        summary = power([Counter(vector) for vector in vectors])
        power_tries += direct_power_check(vectors, summary)
        plants.append(dict(plant_seed=packet["plant_seed"], **summary))

    screen.dump("shape_controls.json", dict(
        rotations=dict(rows=stored, max_sets=sets, cartesian_tuples=rotation_tries),
        multiset=dict(rows=shuffle_rows, pooled=shuffle, small_audit=small_multiset_audit()),
        power=dict(primary=primary_power, plants=plants, cartesian_tuples=power_tries),
    ), start)
    print("Word-rotation p =", sets[0]["p"], "multiset p =", shuffle["p"])
    print("Primary-orbit power:", primary_power["power"])


if __name__ == "__main__":
    run()
