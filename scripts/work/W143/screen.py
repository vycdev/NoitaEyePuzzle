"""Compatibility and training-only transfer for the three W143 literal pairs."""

import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from scripts.work.W022.named_subjects import DRAWS, PAIRS, SEED, shuffled_partner
from scripts.work.W003.frame_screen import LENGTHS, MESSAGES, load_bodies


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W143"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRAIN, TEST = range(4), range(4, 9)
CAPS = (3, 1)
SUBJECT, CONFIRMER = 3, 25
MIN_PREDICTED = 3
OPENING_GROUPS = (
    (2, tuple(range(9))),
    (5, (3, 4, 5, 6, 7, 8)),
    (9, (4, 6, 7, 8)),
    (20, (6, 7, 8)),
    (24, (0, 1, 2)),
)


def expected_fork(left, right):
    return max(depth for depth, group in OPENING_GROUPS if left in group and right in group)


def verify_openings(bodies):
    counts = Counter()
    for left, right in combinations(range(len(bodies)), 2):
        depth = expected_fork(left, right)
        assert bodies[left][:depth] == bodies[right][:depth]
        assert bodies[left][depth] != bodies[right][depth]
        counts[depth] += 1
    return counts


def eye_bodies():
    bodies = load_bodies()
    return tuple(tuple(bodies[name]) for name in MESSAGES)


def span(body, start, width):
    selected = tuple(body[start : start + width])
    assert len(selected) == width
    return selected


def observations(bodies, panels, start, word):
    return [
        (glyph, letter, PANELS[panel], start + index)
        for panel in panels
        for index, (glyph, letter) in enumerate(zip(span(bodies[panel], start, len(word)), word))
    ]


def training_evidence(bodies, subject, cap, subject_start, training_panels=TRAIN):
    by_glyph, by_letter = defaultdict(dict), defaultdict(dict)
    for glyph, letter, panel, offset in observations(bodies, training_panels, subject_start, subject):
        by_glyph[glyph].setdefault(letter, [panel, offset])
        by_letter[letter].setdefault(glyph, [panel, offset])
    conflicts = [
        [glyph, [[letter, *point] for letter, point in sorted(letters.items())]]
        for glyph, letters in sorted(by_glyph.items())
        if len(letters) > 1
    ]
    alias_counts = {letter: len(glyphs) for letter, glyphs in sorted(by_letter.items())}
    over_cap = [
        [letter, [[glyph, *point] for glyph, point in sorted(glyphs.items())]]
        for letter, glyphs in sorted(by_letter.items())
        if len(glyphs) > cap
    ]
    chart = [[glyph, next(iter(letters))] for glyph, letters in sorted(by_glyph.items())]
    return {
        "glyph_conflicts": conflicts,
        "alias_counts": alias_counts,
        "over_cap": over_cap,
        "chart": None if conflicts or over_cap else chart,
    }


def prepare(bodies, subject, confirmer_width, cap, subject_start=SUBJECT, confirmer_start=CONFIRMER,
            training_panels=TRAIN):
    """The prediction stage receives the confirmer width only."""
    evidence = training_evidence(bodies, subject, cap, subject_start, training_panels)
    chart = evidence["chart"]
    predictions = {}
    if chart is not None:
        reading = dict(chart)
        predictions = {
            PANELS[panel]: [reading.get(glyph) for glyph in span(bodies[panel], confirmer_start, confirmer_width)]
            for panel in TEST
        }
    return {"training": evidence, "predictions": predictions}


def prepare_menu(bodies, subject_start=SUBJECT, confirmer_start=CONFIRMER):
    return {
        str(cap): [prepare(bodies, subject, len(word), cap, subject_start, confirmer_start)
                   for subject, word in PAIRS]
        for cap in CAPS
    }


def accepts(clauses, cap, chart=()):
    read = dict(chart)
    aliases = Counter(read.values())
    for glyph, letter in clauses:
        known = read.get(glyph)
        if known is None:
            aliases[letter] += 1
            if aliases[letter] > cap:
                return False
            read[glyph] = letter
        elif known != letter:
            return False
    return True


def grade(bodies, subject, confirmer, cap, prediction, subject_start=SUBJECT, confirmer_start=CONFIRMER):
    chart = prediction["training"]["chart"]
    panel_results, joint_clauses, strings = {}, {}, {}
    for panel in TEST:
        name = PANELS[panel]
        subject_glyphs = span(bodies[panel], subject_start, len(subject))
        confirmer_glyphs = span(bodies[panel], confirmer_start, len(confirmer))
        clauses = tuple(zip(subject_glyphs + confirmer_glyphs, subject + confirmer))
        local = accepts(clauses, cap)
        legal = chart is not None and local and accepts(clauses, cap, chart)
        predicted = prediction["predictions"].get(name, [])
        correct = [
            index for index, (found, expected) in enumerate(zip(predicted, confirmer))
            if found == expected
        ]
        predicted_count = sum(letter is not None for letter in predicted)
        distinct = sorted({confirmer[index] for index in correct})
        qualified = legal and len(correct) == predicted_count and len(distinct) >= MIN_PREDICTED
        panel_results[name] = {
            "local_subject": accepts(tuple(zip(subject_glyphs, subject)), cap),
            "local_confirmer": accepts(tuple(zip(confirmer_glyphs, confirmer)), cap),
            "local_joint": local,
            "joint_with_training": legal,
            "predicted_positions": predicted_count,
            "correct_positions": correct,
            "correct_distinct_letters": distinct,
            "qualifies": qualified,
        }
        if qualified:
            joint_clauses[name] = clauses
            strings[name] = confirmer_glyphs
    groups = []
    for width in range(2, len(joint_clauses) + 1):
        for group in combinations(joint_clauses, width):
            if len({strings[name] for name in group}) == width and accepts(
                (clause for name in group for clause in joint_clauses[name]), cap, chart
            ):
                groups.append(list(group))
    return {
        "panels": panel_results,
        "compatible_groups": groups,
        "score": max(map(len, groups), default=int(bool(joint_clauses))),
    }


def grade_menu(bodies, pairs, prepared, subject_start=SUBJECT, confirmer_start=CONFIRMER):
    return {
        str(cap): [
            grade(bodies, subject, confirmer, cap, prediction, subject_start, confirmer_start)
            for (subject, confirmer), prediction in zip(pairs, prepared[str(cap)])
        ]
        for cap in CAPS
    }


def max_score(menu, cap):
    return max(result["score"] for result in menu[str(cap)])


def null_pairs():
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        yield tuple((subject, shuffled_partner(word, rng)) for subject, word in PAIRS)


def menu_totals(menu, cap):
    panels = [panel for cell in menu[str(cap)] for panel in cell["panels"].values()]
    return {
        "local_joint": sum(panel["local_joint"] for panel in panels),
        "joint_with_training": sum(panel["joint_with_training"] for panel in panels),
        "qualifying_panels": sum(panel["qualifies"] for panel in panels),
    }


def null_menus(bodies, prepared, observed, independent=None):
    scores = {str(cap): Counter() for cap in CAPS}
    joints = {str(cap): Counter() for cap in CAPS}
    variants = [Counter() for _ in PAIRS]
    for pairs in null_pairs():
        replay = grade_menu(bodies, pairs, prepared)
        if independent is not None:
            independent(pairs, replay)
        for cap in CAPS:
            scores[str(cap)][max_score(replay, cap)] += 1
            joints[str(cap)][menu_totals(replay, cap)["joint_with_training"]] += 1
        for count, (_, confirmer) in zip(variants, pairs):
            count[confirmer] += 1
    arms = {}
    for cap in CAPS:
        key = str(cap)
        tail_count = sum(count for score, count in scores[key].items() if score >= max_score(observed, cap))
        arms[key] = {
            "score_histogram": dict(scores[key]),
            "joint_with_training_histogram": dict(joints[key]),
            "inclusive_tail_count": tail_count,
            "p": (1 + tail_count) / (DRAWS + 1),
        }
    return {
        "draws": DRAWS,
        "seed": SEED,
        "distinct_variants": [len(counts) for counts in variants],
        "identity_draws": [counts[word] for counts, (_, word) in zip(variants, PAIRS)],
        "arms": arms,
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, payload):
    data = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
