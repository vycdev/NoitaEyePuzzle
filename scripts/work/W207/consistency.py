"""Verify an occurrence-level grade score on fresh plants and tagged profiles."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
import random
import time

from audit import ALTS, LABELS, all_cuts, direct_sites, independent_score, load, verify_null
from gradation import RESULTS, utc, write
from prose import ROLE_CASE, read_prose
from recurrence import BANK, REPETITIONS, ballast_pool, controls, place
from replay import physical_tokens
from sweep import ALL


TOLERANCES = (0, 1, 2)


def slot_counts(entries, strong, weak):
    correct = [0, 0]
    misplaced = 0
    for stem, is_strong_role in entries:
        if stem == (strong if is_strong_role else weak):
            correct[int(is_strong_role)] += 1
        else:
            misplaced += 1
    return tuple(correct), misplaced


def count_consistent(words):
    primary, actual, roots = independent_score(words, ALL, (1, 1), check_pairs=True)
    roles = defaultdict(list)
    for word in words:
        parse = all_cuts(word)[1]
        if parse:
            stem, _, role = parse
            roles[stem].append((stem, role == 1))
    edges = defaultdict(list)
    for strong, weak, *_ in sorted(actual):
        entries = roles[strong] + roles[weak]
        if {role for _, role in entries} == {False, True}:
            edges[roots[strong]].append((strong, weak, entries))
    counted = []
    for family, options in edges.items():
        if len(options) == 1:
            strong, weak, entries = options[0]
            counted.append((family, *slot_counts(entries, strong, weak)))
    assert sum(all(correct) for _, correct, _ in counted) <= primary["hits"]
    return sorted(counted), roots, (primary["opportunities"], primary["hits"])


def exact(copies):
    errors = Counter()
    for indices in combinations(range(2 * copies), copies):
        correct_anchors = sum(i < copies for i in indices)
        errors[2 * (copies - correct_anchors)] += 1
    formula = {2 * n: comb(copies, n) ** 2 for n in range(copies + 1)}
    assert errors == formula
    denominator = comb(2 * copies, copies)
    result = []
    for tolerance in TOLERANCES:
        valid = sum(multiplicity for n, multiplicity in errors.items()
                    if n <= tolerance and n < 2 * copies)
        result.append(str(Fraction(valid, denominator) ** 5))
    return result


def exercise_plants(pool):
    result = {}
    for copies in REPETITIONS:
        totals = {tolerance: Counter() for tolerance in TOLERANCES}
        evidence = []
        for seed in range(2079501, 2079533):
            rng = random.Random(seed)
            pairs = rng.sample(BANK, 5)
            tokens = place(pairs, copies, pool, rng)
            arms = controls(tokens, pairs, copies, rng)
            scores = {}
            for name, words in arms.items():
                assert sum(map(len, words)) == 1027
                score, roots, primary = count_consistent(words)
                assert len(score) == 5
                scores[name] = score
                if name == "finnish":
                    authentic = roots
                    assert primary == (5, 5) and all(incorrect == 0 for _, _, incorrect in score)
                else:
                    verify_null(arms["finnish"], words, "grade", authentic)
                if name == "near_miss":
                    assert all(incorrect == 2 for _, _, incorrect in score)
                for tolerance in TOLERANCES:
                    totals[tolerance][name] += all(all(correct) and wrong <= tolerance
                                                    for _, correct, wrong in score)
            evidence.append({"seed": seed, "counts": scores})
        result[copies] = {"exact_grade_all_five_pass": exact(copies), "passes": totals, "samples": evidence}
        print(copies, totals, flush=True)
    return result


def annotated_profiles(records):
    tagged = defaultdict(list)
    surface = defaultdict(list)
    for row in records:
        parsed = all_cuts(row[-1])[1]
        if parsed:
            stem, _, role = parsed
            entry = (stem, role == 1)
            surface[stem].append(entry)
            if row[-2] == ROLE_CASE[role] and row[3] != "_" and row[4] != "_":
                tagged[row[3], row[4]].append(entry)
    profiles = []
    for (lemma, part), entries in tagged.items():
        strong_forms = {stem for stem, strong in entries if strong}
        weak_forms = {stem for stem, strong in entries if not strong}
        for strong in sorted(strong_forms):
            for weak in sorted(weak_forms - {strong}):
                for a, b, grade, left, right in direct_sites(strong, weak, 1, 1):
                    if a != strong or b != weak:
                        continue
                    scoped = [entry for entry in entries if entry[0] in {a, b}]
                    untagged = surface[a] + surface[b]
                    tagged_score = slot_counts(scoped, a, b)
                    literal_score = slot_counts(untagged, a, b)
                    start = len(left)
                    grades = (strong[start:len(strong) - len(right)], weak[start:len(weak) - len(right)])
                    assert grades == ALTS[grade]
                    profiles.append([lemma, part, LABELS[grade], a, b, tagged_score, literal_score])
    return profiles


def swap_context(records):
    b = load(RESULTS / "prose.json")
    entry, = b["settings"]["1/1 open"]["examples"]
    _, _, (a, c) = entry
    assert a[3] == c[3] and (a[-2], c[-2]) == ("Par", "Gen") and len(a[-1]) == len(c[-1])
    locations = {(row[1], row[2]): i for i, row in enumerate(records)}
    first, second = [locations[row[1], row[2]] for row in (a, c)]
    assert list(records[first]) == a and list(records[second]) == c
    start, stop = next((start, stop) for start, stop in b["selected"]
                       if start <= first < stop and start <= second < stop)
    old = [row[-1] for row in records[start:stop]]
    new = old.copy()
    x, y = first - start, second - start
    new[x], new[y] = new[y], new[x]
    assert Counter(new) == Counter(old) and list(map(len, new)) == list(map(len, old))
    one, _, score_one = count_consistent(old)
    two, _, score_two = count_consistent(new)
    assert one == two and score_one == score_two
    for row, form in zip((a, c), (new[x], new[y])):
        assert ROLE_CASE[all_cuts(form)[1][-1]] != row[-2]
    return {"bounds": [start, stop], "swapped": [a, c], "wrong_case_slots": 2,
            "presence": score_one, "occurrence": one}


def run():
    started = utc()
    begin = time.monotonic()
    _, records = physical_tokens()
    result = {"started_utc": started, "plants": exercise_plants(ballast_pool(records))}
    prose = read_prose()
    profiles = annotated_profiles(prose)
    result["tagged_profiles"] = profiles
    result["profiles_penalized"] = {
        "tagged": [sum(row[-2][1] > tolerance for row in profiles) for tolerance in TOLERANCES],
        "surface": [sum(row[-1][1] > tolerance for row in profiles) for tolerance in TOLERANCES],
    }
    result["case_context"] = swap_context(prose)
    result["finished_utc"] = utc()
    result["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "consistency.json", result)


if __name__ == "__main__":
    run()
