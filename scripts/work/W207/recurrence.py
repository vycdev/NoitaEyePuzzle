"""Measure the exact grade-shuffle null when every family repeats."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
import random
import time

from audit import SUFFIXES, all_cuts, direct_sites, independent_score, load, verify_null
from gradation import RESULTS, parse_word, utc, write
from replay import physical_tokens
from sweep import ALL


BANK = (
    ("HAUKIA", "HAUIN"), ("JOKEA", "JOESSA"), ("MÄKEÄ", "MÄEN"), ("VÄKEÄ", "VÄEN"),
    ("UKKOA", "UKON"), ("VIIAKKOA", "VIIAKOSTA"), ("VIIKKOA", "VIIKON"),
    ("AURINKOA", "AURINGON"), ("SOITTOA", "SOITON"), ("KILPARATAA", "KILPARADAN"),
)
REPETITIONS = (1, 2, 4, 8)


def recipe(pair):
    a, b = [all_cuts(word)[1] for word in pair]
    assert a[1] == b[1] and a[2] == 1 and b[2] != 1
    expected = direct_sites(a[0], b[0], 1, 1)
    assert len(set(expected)) == 1
    for word, parse in zip(pair, (a, b)):
        assert parse_word(word) == parse
    return (a[0], b[0]), (SUFFIXES[a[1]][a[2]], SUFFIXES[b[1]][b[2]])


def ballast_pool(records):
    bank = defaultdict(set)
    for rune, _, _, _, word in records:
        if 26 <= rune < 50 and all_cuts(word)[1] is None:
            assert parse_word(word) is None
            bank[len(word)].add(word)
    return {width: sorted(words) for width, words in sorted(bank.items())}


def ballast(length, pool, rng):
    available = [True] + [False] * length
    for remain in range(1, length + 1):
        available[remain] = any(width <= remain and available[remain - width] for width in pool)
    assert available[length]
    words = []
    while length:
        options = [width for width in pool if width <= length and available[length - width]]
        width = rng.choice(options)
        words.append(rng.choice(pool[width]))
        length -= width
    return words


def place(pairs, copies, pool, rng):
    tokens = [(i, role, word) for i, words in enumerate(pairs)
              for role, word in enumerate(words) for _ in range(copies)]
    rest = 1027 - sum(len(word) for _, _, word in tokens)
    tokens.extend((None, None, word) for word in ballast(rest, pool, rng))
    rng.shuffle(tokens)
    return tokens


def controls(tokens, pairs, copies, rng):
    groups = defaultdict(list)
    original = [row[-1] for row in tokens]
    for position, (family, role, _) in enumerate(tokens):
        if family is not None:
            groups[family].append((position, role))
    random_labels = original.copy()
    near_miss = original.copy()
    for family, members in groups.items():
        stem, suffix = recipe(pairs[family])
        grades = [0] * copies + [1] * copies
        rng.shuffle(grades)
        for (i, role), grade in zip(members, grades):
            random_labels[i] = stem[grade] + suffix[role]
        for role in (0, 1):
            index = rng.choice([i for i, observed in members if observed == role])
            near_miss[index] = stem[1 - role] + suffix[role]
    return {"finnish": original, "grade": random_labels, "near_miss": near_miss}


def exact_grade_null(copies):
    reference = None
    for pair in BANK:
        stem, suffix = recipe(pair)
        forms = tuple(tuple(a + b for b in suffix) for a in stem)
        counts = Counter()
        for word in sum(forms, ()):
            assert all_cuts(word)[1] == parse_word(word)
        for occupied in combinations(range(2 * copies), copies):
            heavy = set(occupied)
            tokens = [forms[int(i not in heavy)][int(i >= copies)] for i in range(2 * copies)]
            counted, _, _ = independent_score(tokens, ALL, (1, 1))
            counts[counted["hits"]] += 1
        assert counts == {0: 1, 1: comb(2 * copies, copies) - 1}
        assert reference is None or counts == reference
        reference = counts
    totals = [1]
    for _ in range(5):
        next_totals = [0] * (len(totals) + 1)
        for i, old in enumerate(totals):
            for h, multiplicity in reference.items():
                next_totals[i + h] += old * multiplicity
        totals = next_totals
    denominator = comb(2 * copies, copies) ** 5
    assert sum(totals) == denominator
    return {"family_assignment_count_per_pair": comb(2 * copies, copies), "family_hits": reference,
            "packet_hits": totals, "inclusive_probabilities": [
                str(Fraction(sum(totals[threshold:]), denominator)) for threshold in range(6)]}


def run():
    started = utc()
    begin = time.monotonic()
    _, records = physical_tokens()
    pool = ballast_pool(records)
    witnesses = load(RESULTS / "sweep.json")["settings"]["1/1"]["test"]["witnesses"]
    known = {(row[1][-1], row[2][-1]) for row in witnesses}
    for _, _, pair in load(RESULTS / "prose.json")["settings"]["1/1 open"]["examples"]:
        known.add(tuple(row[-1] for row in pair))
    assert set(BANK) <= known
    output = {"started_utc": started, "bank": BANK, "settings": {}}
    for copies in REPETITIONS:
        exact = exact_grade_null(copies)
        counts = defaultdict(Counter)
        scores = []
        for seed in range(2079001, 2079033):
            rng = random.Random(seed)
            pairs = rng.sample(BANK, 5)
            tokens = place(pairs, copies, pool, rng)
            arms = controls(tokens, pairs, copies, rng)
            oracle, _, roots = independent_score(arms["finnish"], ALL, (1, 1), check_pairs=True)
            assert oracle["opportunities"] == oracle["hits"] == 5
            packet = {"seed": seed, "pairs": pairs, "scores": {}}
            for name, words in arms.items():
                if name != "finnish":
                    verify_null(arms["finnish"], words, "grade", roots)
                assert sum(map(len, words)) == 1027
                assert all(parse_word(word) == all_cuts(word)[1] for word in words)
                score, _, _ = independent_score(words, ALL, (1, 1), check_pairs=True)
                assert score["opportunities"] == 5
                n = score["hits"]
                if name == "near_miss":
                    assert n == (5 if copies > 1 else 0)
                counts[name]["positive"] += n > 0
                counts[name]["all_five"] += n == 5
                packet["scores"][name] = n
            scores.append(packet)
        output["settings"][copies] = {"exact": exact, "counts": counts, "packets": scores}
        print(copies, counts, exact["inclusive_probabilities"][5], flush=True)
    output["finished_utc"] = utc()
    output["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "recurrence.json", output)


if __name__ == "__main__":
    run()
