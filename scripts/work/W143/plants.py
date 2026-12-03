"""Generate matched no-double controls with the published opening tree."""

import random
from string import ascii_uppercase

from scripts.work.W143 import replay, screen


SEED = 20261203143
CASES = 8
GLYPHS = tuple(range(83))
MULTIPLE = ascii_uppercase + "Ä"


def chart_draw(rng):
    labels = rng.sample(GLYPHS, len(GLYPHS))
    alphabet = {letter: tuple(labels[3 * index : 3 * index + 3]) for index, letter in enumerate(MULTIPLE)}
    alphabet.update({"Å": (labels[-2],), "Ö": (labels[-1],)})
    return alphabet


def reverse_chart(chart):
    return {glyph: (letter, index) for letter, aliases in chart.items() for index, glyph in enumerate(aliases)}


def opening(chart, subject, confirmer, rng, subject_start, confirmer_start):
    fixed = {subject_start + index: letter for index, letter in enumerate(subject)}
    fixed[0] = reverse_chart(chart)[66][0]
    text = []
    for offset in range(confirmer_start):
        forbidden = text[-1:] + [fixed.get(offset + 1)]
        if offset == confirmer_start - 1:
            forbidden.append(confirmer[0])
        text.append(fixed[offset] if offset in fixed else rng.choice([x for x in MULTIPLE if x not in forbidden]))
    assert all(a != b for a, b in zip(text, text[1:]))

    prefixes = [[] for _ in screen.PANELS]
    partition = [tuple(range(len(screen.PANELS)))]
    for offset, letter in enumerate(text):
        next_partition = []
        for parent in partition:
            children = []
            ungrouped = set(parent)
            for first in parent:
                if first in ungrouped:
                    child = tuple(
                        other for other in parent
                        if first == other or screen.expected_fork(first, other) > offset
                    )
                    children.append(child)
                    ungrouped.difference_update(child)
            labels = [66] if offset == 0 else rng.sample(chart[letter], len(children))
            for label, child in zip(labels, children):
                for panel in child:
                    prefixes[panel].append(label)
            next_partition.extend(children)
        partition = next_partition
    return prefixes, "".join(text)


def fill(body, size, rng):
    while len(body) < size:
        draw = rng.randrange(82)
        body.append(draw + (draw >= body[-1]))


def positive(pair, chart, rng, guided=True, subject_start=screen.SUBJECT, confirmer_start=screen.CONFIRMER,
             training_panels=screen.TRAIN):
    subject, confirmer = pair
    bodies, prefix_text = opening(chart, subject, confirmer, rng, subject_start, confirmer_start)
    inverse = reverse_chart(chart)
    trained = {
        glyph for panel in training_panels for glyph in
        bodies[panel][subject_start : subject_start + len(subject)]
    }
    shared = list(dict.fromkeys(letter for letter in confirmer if letter in subject))
    force_known = set(shared[:3]) if guided else set()
    novel = next(letter for letter in confirmer if letter not in subject)
    variant = rng.sample(chart[novel], 2) if guided else None
    texts = []
    for i, body in enumerate(bodies):
        for offset, letter in enumerate(confirmer):
            aliases = chart[letter]
            if guided and i in screen.TEST and letter in force_known:
                aliases = [glyph for glyph in aliases if glyph in trained]
            if guided and i in (4, 5) and offset == confirmer.index(novel):
                aliases = [variant[i - 4]]
            body.append(rng.choice([glyph for glyph in aliases if glyph != body[-1]]))
        fill(body, screen.LENGTHS[i], rng)
        suffix_text = "".join(inverse[glyph][0] for glyph in body[confirmer_start + len(confirmer) :])
        texts.append(prefix_text + confirmer + suffix_text)
    return tuple(map(tuple, bodies)), texts


def unrelated(bodies, texts, chart, rng, confirmer_start=screen.CONFIRMER):
    inverse = reverse_chart(chart)
    replacements, new_texts = list(bodies), texts[:]
    for panel in screen.TEST:
        suffix_replaced = list(bodies[panel][:confirmer_start])
        fill(suffix_replaced, screen.LENGTHS[panel], rng)
        replacements[panel] = tuple(suffix_replaced)
        new_texts[panel] = texts[panel][:confirmer_start] + "".join(
            inverse[glyph][0] for glyph in suffix_replaced[confirmer_start:]
        )
    return tuple(replacements), new_texts


def switched(bodies, chart, rng, confirmer_start=screen.CONFIRMER):
    while True:
        labels = rng.sample(GLYPHS, len(GLYPHS))
        if all(body[confirmer_start - 1] != labels[body[confirmer_start]] for body in bodies[4:]):
            changed = tuple(
                body if panel in screen.TRAIN else
                body[:confirmer_start] + tuple(labels[glyph] for glyph in body[confirmer_start:])
                for panel, body in enumerate(bodies)
            )
            switch_chart = {letter: tuple(labels[glyph] for glyph in aliases) for letter, aliases in chart.items()}
            return changed, switch_chart


def materialize_rows(raw):
    """Write physical rows from the inverse triangle placement."""
    digits = [divmod(glyph, 5) for glyph in raw]
    digits = [(*divmod(top, 5), last) for top, last in digits]
    rows = []
    for block_start in range(0, len(raw), 16):
        block = digits[block_start : block_start + 16]
        top, bottom = [], []
        for index in range(0, len(block), 2):
            a, b, c = block[index]
            top.extend((a, b))
            bottom.append(c)
            if index + 1 < len(block):
                d, e, f = block[index + 1]
                top.append(f)
                bottom.extend((e, d))
        rows.extend((top, bottom))
    return rows


def audited_bodies(bodies, texts, chart, altered=None, confirmer_start=screen.CONFIRMER, upper_chart=None):
    physical = []
    assert tuple(map(len, bodies)) == screen.LENGTHS
    for panel, (body, text) in enumerate(zip(bodies, texts)):
        raw = (panel,) + body
        assert all(left != right for left, right in zip(raw, raw[1:]))
        restored = replay.physical_trigrams(materialize_rows(raw))
        assert restored == raw
        first = restored[1:confirmer_start + 1]
        second = restored[confirmer_start + 1:]
        first_chart = upper_chart if upper_chart is not None and panel < 3 else chart
        tail_chart = altered if panel in screen.TEST and altered is not None else first_chart
        first_inverse = reverse_chart(first_chart)
        tail_inverse = reverse_chart(tail_chart)
        assert len(text) == len(body)
        first_choices = [first_inverse[glyph] for glyph in first]
        second_choices = [tail_inverse[glyph] for glyph in second]
        assert "".join(letter for letter, _ in first_choices + second_choices) == text
        assert tuple(first_chart[letter][index] for letter, index in first_choices) == first
        assert tuple(tail_chart[letter][index] for letter, index in second_choices) == second
        physical.append(restored[1:])
    screen.verify_openings(physical)
    return tuple(physical)


def controls():
    rng = random.Random(SEED)
    result = []
    for serial in range(CASES):
        nomination = serial % len(screen.PAIRS)
        pair = screen.PAIRS[nomination]
        chart = chart_draw(rng)
        bodies, text = positive(pair, chart, rng)
        other, other_text = unrelated(bodies, text, chart, rng)
        changed, new_chart = switched(bodies, chart, rng)
        arms = (
            ("positive", bodies, text, None),
            ("unrelated", other, other_text, None),
            ("chart_switch", changed, text, new_chart),
        )
        packet = {"serial": serial + 1, "nominated_pair": nomination + 1}
        for kind, input_bodies, plaintext, altered in arms:
            physical = audited_bodies(input_bodies, plaintext, chart, altered)
            prepared = screen.prepare_menu(input_bodies)
            menu = screen.grade_menu(input_bodies, screen.PAIRS, prepared)
            replay.verifier(physical, prepared)(screen.PAIRS, menu)
            packet[kind] = {
                "pair_scores": [row["score"] for row in menu["3"]],
                "injective_pair_scores": [row["score"] for row in menu["1"]],
                "nominated_supported_panels": [
                    panel for panel, row in menu["3"][nomination]["panels"].items() if row["qualifies"]
                ],
            }
            if kind == "positive":
                null = screen.null_menus(input_bodies, prepared, menu)
                packet[kind]["null"] = null["arms"]["3"]
        result.append(packet)
    passed = all(
        row["positive"]["pair_scores"][row["nominated_pair"] - 1] >= 2
        and max(row["unrelated"]["pair_scores"]) < 2
        and max(row["chart_switch"]["pair_scores"]) < 2
        for row in result
    )
    return {"passed": passed, "seed": SEED, "audited_body_cells": CASES * 3 * sum(screen.LENGTHS), "packets": result}
