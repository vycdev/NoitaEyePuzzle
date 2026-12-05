#!/usr/bin/env python3
"""Count eligible source settings and audit the repeated-position reduction."""

import itertools
import json
import random
from collections import Counter

from petitions import SHARED, STATES, TERMINAL
from replicated import forms_for, repeats
from screen import ROOT, SEED
from shorter import WORDS


OUT = ROOT / "results/work/W320/source_audit.json"
LOCKS = frozenset(("PA", "VE", "AM", "NE", "ER", "ME"))


def consistent(forms, shared):
    seen = {}
    for form in forms:
        for word, mode in form.states:
            if word in shared:
                if seen.get(word, mode) != mode:
                    return False
                seen[word] = mode
    return True


def literal_counts():
    forms = forms_for(WORDS)
    trainable = Counter()
    targets = Counter()
    for triple in itertools.product(*forms[:3]):
        if consistent(triple, {"PATER"}):
            used = set().union(*(f.tokens for f in triple))
            trainable[LOCKS & used] += 1
    for triple in itertools.product(*forms[3:]):
        if consistent(triple, {SHARED, TERMINAL}):
            plain = tuple(f.tokens for f in triple)
            if all(a != b for f in plain for a, b in zip(f, f[1:])):
                targets[tuple(tuple(sorted(t for t in f if t in LOCKS)) for f in plain)] += 1
    return trainable, targets


def keep_first(choice):
    return choice != "last"


def keep_last(choice):
    return choice != "first"


def anchor_counts():
    trainable = Counter()
    for pater, venerabilis, amice, domine, reverendissime, karissime, optime in itertools.product(STATES, repeat=7):
        bound = frozenset(t for t, acquired in (
            ("PA", keep_first(pater)),
            ("ER", keep_last(pater)),
            ("VE", keep_first(venerabilis)),
            ("AM", keep_first(amice)),
            ("NE", keep_last(domine)),
            ("ME", any(map(keep_last, (reverendissime, karissime, optime)))),
        ) if acquired)
        trainable[bound] += 3 ** 3
    targets = Counter()
    for paternitatem, vestram, supplicatione, affectuosissime, prudentiam, cordialiter in itertools.product(STATES, repeat=6):
        if vestram == "last" and keep_last(prudentiam):
            continue
        cardinal = tuple(sorted(t for t, kept in (
            ("PA", keep_first(paternitatem)), ("VE", keep_first(vestram)),
            ("AM", keep_last(vestram)), ("NE", keep_last(supplicatione)),
        ) if kept))
        priest = ("ME",) if keep_last(affectuosissime) else ()
        citizen = tuple(sorted(t for t, kept in (
            ("AM", keep_last(prudentiam)), ("VE", keep_first(vestram)),
            ("AM", keep_last(vestram)), ("ER", keep_last(cordialiter)),
        ) if kept))
        targets[cardinal, priest, citizen] += 3 ** 3
    return trainable, targets


def extremal_position_audit(rng):
    tested = 0
    feasible = 0
    for _ in range(120):
        bodies = tuple(tuple(rng.randrange(3) for _ in range(rng.randrange(5, 15))) for _ in range(3))
        for a, b in itertools.combinations(range(3), 2):
            for hlen, tlen in itertools.product((2, 3, 4), repeat=2):
                by_width = repeats(bodies, sorted({hlen, tlen}))
                heads = [(head, dict(coords)) for head, coords in by_width[hlen].items()
                         if a in dict(coords) and b in dict(coords)]
                tails = [(tail, dict(coords)) for tail, coords in by_width[tlen].items()
                         if a in dict(coords) and b in dict(coords)]
                for (head, hcoords), (tail, tcoords) in itertools.product(heads, tails):
                    candidate = all(hcoords[j][0] + hlen <= tcoords[j][1] for j in (a, b))
                    direct = []
                    for j in (a, b):
                        seq = bytes(bodies[j])
                        fits = any(seq[x:x + hlen] == head and seq[y:y + tlen] == tail
                                   for x in range(len(seq) - hlen + 1)
                                   for y in range(x + hlen, len(seq) - tlen + 1))
                        direct.append(fits)
                    assert candidate == all(direct)
                    tested += 1
                    feasible += candidate
    return tested, feasible


def main():
    heads, tails = literal_counts()
    assert (heads, tails) == anchor_counts()
    eligible = 0
    forecast_menu = Counter()
    for bound, n in heads.items():
        for target, m in tails.items():
            predictions = tuple(tuple(t for t in pattern if t in bound) for pattern in target)
            if all(len(predictions[k]) >= 3 and len(set(predictions[k])) >= 2 for k in (0, 2)):
                eligible += n * m
                forecast_menu[tuple(map(len, predictions))] += n * m
    seed = SEED + 10
    tested, feasible = extremal_position_audit(random.Random(seed))
    result = {
        "nominal_combined_settings": 3 ** 19,
        "head_settings": sum(heads.values()),
        "no_double_tail_settings": sum(tails.values()),
        "no_double_and_forecast_eligible": eligible,
        "eligible_prediction_counts": sorted(forecast_menu.items()),
        "independent_count_agreement": True,
        "placement_audit_seed": seed,
        "literal_location_trials": tested,
        "feasible_location_trials": feasible,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
