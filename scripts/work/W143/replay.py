"""Rebuild physical trigrams and check compatibility by incidence sets."""

import csv
import random
from itertools import combinations

from scripts.corpus import load as load_derived
from scripts.work.W143 import screen


def physical_trigrams(rows):
    assert len(rows) % 2 == 0
    glyphs = []
    for top, bottom in zip(rows[::2], rows[1::2]):
        assert len(top) % 3 in (0, 2)
        assert len(bottom) == len(top) - (len(top) % 3 == 2)
        for column in range(0, len(bottom) - 2, 3):
            up = top[column : column + 2] + [bottom[column]]
            down = bottom[column + 1 : column + 3][::-1] + [top[column + 2]]
            glyphs.extend(int("".join(map(str, triangle)), 5) for triangle in (up, down))
        if len(top) % 3 == 2:
            glyphs.append(int("".join(map(str, top[-2:] + bottom[-1:])), 5))
    assert 3 * len(glyphs) == sum(map(len, rows))
    return tuple(glyphs)


def physical_eye():
    source = load_derived()
    csv_frames = {name: [] for name in screen.MESSAGES}
    path = screen.ROOT / "data/derived/trigrams.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            stream = csv_frames[row["message"]]
            assert int(row["index"]) == len(stream)
            assert int(row["digits_base5"], 5) == int(row["value"])
            stream.append(int(row["value"]))
    physical = []
    for name in screen.MESSAGES:
        data = source[name]
        raw = physical_trigrams(data["rows"])
        assert raw == tuple(data["values"]) == tuple(csv_frames[name])
        physical.append(raw[1:])
    return tuple(physical)


def clauses(body, start, word):
    return [(body[start + offset], letter) for offset, letter in enumerate(word)]


def consistent(cells, cap):
    edges = set(cells)
    if len(edges) != len({glyph for glyph, _ in edges}):
        return False
    return max((sum(value == letter for _, value in edges) for letter in {x[1] for x in edges}),
               default=0) <= cap


def training(bodies, subject, cap, subject_start, training_panels=screen.TRAIN):
    rows = [
        (bodies[panel][subject_start + index], letter, screen.PANELS[panel], subject_start + index)
        for panel in training_panels
        for index, letter in enumerate(subject)
    ]
    cells = [(glyph, letter) for glyph, letter, _, _ in rows]
    distinct_cells = sorted(set(cells))
    conflict_labels = sorted({
        glyph for (glyph, letter), (other, second) in combinations(cells, 2)
        if glyph == other and letter != second
    })
    first = {}
    for glyph, letter, panel, offset in reversed(rows):
        first[glyph, letter] = [panel, offset]
    conflicts = [
        [glyph, [[letter, *first[glyph, letter]] for value, letter in distinct_cells if glyph == value]]
        for glyph in conflict_labels
    ]
    letter_rows = {
        letter: [[glyph, *first[glyph, letter]] for glyph, other in distinct_cells if letter == other]
        for letter in sorted(set(subject))
    }
    return cells, {
        "glyph_conflicts": conflicts,
        "alias_counts": {letter: len(sites) for letter, sites in letter_rows.items()},
        "over_cap": [[letter, sites] for letter, sites in letter_rows.items() if len(sites) > cap],
        "chart": [list(edge) for edge in distinct_cells] if consistent(cells, cap) else None,
    }


def examine(bodies, subject, width, cap, subject_start=screen.SUBJECT, confirmer_start=screen.CONFIRMER,
            training_panels=screen.TRAIN):
    cells, evidence = training(bodies, subject, cap, subject_start, training_panels)
    predictions = {}
    if evidence["chart"] is not None:
        for panel in range(4, 9):
            predictions[screen.PANELS[panel]] = [
                next((letter for glyph, letter in cells if glyph == bodies[panel][offset]), None)
                for offset in range(confirmer_start, confirmer_start + width)
            ]
    return cells, {"training": evidence, "predictions": predictions}


def grade(bodies, subject, confirmer, cap, state, subject_start=screen.SUBJECT,
          confirmer_start=screen.CONFIRMER):
    initial, prepared = state
    train_ok = prepared["training"]["chart"] is not None
    panels, eligible = {}, []
    data = {}
    for index in range(4, 9):
        name = screen.PANELS[index]
        left = clauses(bodies[index], subject_start, subject)
        right = clauses(bodies[index], confirmer_start, confirmer)
        full = left + right
        compatible = train_ok and consistent(initial + full, cap)
        matches, seen, letters = [], 0, set()
        if train_ok:
            for position, (glyph, letter) in enumerate(right):
                training_letters = {value for value_glyph, value in initial if value_glyph == glyph}
                if training_letters:
                    seen += 1
                if training_letters == {letter}:
                    matches.append(position)
                    letters.add(letter)
        qualifies = compatible and seen == len(matches) and len(letters) >= screen.MIN_PREDICTED
        panels[name] = {
            "local_subject": consistent(left, cap),
            "local_confirmer": consistent(right, cap),
            "local_joint": consistent(full, cap),
            "joint_with_training": compatible,
            "predicted_positions": seen,
            "correct_positions": matches,
            "correct_distinct_letters": sorted(letters),
            "qualifies": qualifies,
        }
        if qualifies:
            eligible.append(name)
            data[name] = (tuple(glyph for glyph, _ in right), full)

    groups = []
    for width in range(2, len(eligible) + 1):
        for group in combinations(eligible, width):
            if len({data[name][0] for name in group}) != width:
                continue
            union = initial + [clause for name in group for clause in data[name][1]]
            if consistent(union, cap):
                groups.append(list(group))
    return {
        "panels": panels,
        "compatible_groups": groups,
        "score": max([len(group) for group in groups] + [int(bool(eligible))]),
    }


def verifier(bodies, prepared, subject_start=screen.SUBJECT, confirmer_start=screen.CONFIRMER):
    states = {}
    for cap in screen.CAPS:
        for index, (subject, word) in enumerate(screen.PAIRS):
            state = examine(bodies, subject, len(word), cap, subject_start, confirmer_start)
            assert state[1] == prepared[str(cap)][index]
            states[cap, index] = state

    def verify(pairs, result):
        for cap in screen.CAPS:
            for index, (subject, confirmer) in enumerate(pairs):
                expected = grade(bodies, subject, confirmer, cap, states[cap, index],
                                 subject_start, confirmer_start)
                assert result[str(cap)][index] == expected, (cap, index, pairs)

    return verify


def replay_null_order():
    """Recreate the W022 draws without its shuffle helper."""
    rng = random.Random(screen.SEED)
    for pairs in screen.null_pairs():
        independently_drawn = []
        for subject, word in screen.PAIRS:
            letters = sorted(set(word))
            substitution = {}
            for count in sorted({word.count(letter) for letter in letters}):
                choices = [letter for letter in letters if word.count(letter) == count]
                images = choices[:]
                rng.shuffle(images)
                substitution.update(zip(choices, images))
            independently_drawn.append((subject, "".join(substitution[letter] for letter in word)))
        assert pairs == tuple(independently_drawn)
