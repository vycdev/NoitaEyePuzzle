"""Enroll later verse cuts and create separately routed synthetic packets."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate

from common import (
    CASES, GEN, ROOT, TRAIN, answer_path, digest, input_path, oracle_path,
    relaxed_capacity, rng, utc, w150, write,
)
from shadows import matching


@dataclass(frozen=True)
class Head:
    crib: w150.Crib
    prefix: str
    line_size: int


def enroll(edition):
    path = ROOT / w150.CORPUS[edition]
    text = path.read_text(encoding="utf-8-sig")
    runes = w150.verse(edition, text)
    assert runes == w150.independent_verse(edition, text)
    units = w150.inventory(edition, runes)
    early = defaultdict(set)
    line_head = {}
    for rune, lines in runes.items():
        for line, words in lines:
            joined = "".join(words)
            if len(joined) >= 12:
                line_head[line] = (joined[:12], len(joined))
                if rune <= 25:
                    early[joined[:12]].add(rune)
    _, candidates = w150.late_book(runes, units)
    heads = [Head(crib, *line_head[crib.first_line]) for crib in candidates
             if crib.first_line in line_head]
    formula = defaultdict(list)
    ordinary = defaultdict(list)
    for head in heads:
        if head.prefix not in early:
            ordinary[head.line_size].append(head)
        elif len(early[head.prefix]) >= 2:
            formula[head.prefix].append(head)

    def available(head, taken):
        row = head.crib
        return not w150.overlapping(row.start, row.stop, taken[row.rune])

    taken = defaultdict(list)

    def reserve(head):
        row = head.crib
        assert available(head, taken)
        taken[row.rune].append((row.start, row.stop))

    def mates(head, excluded):
        row = head.crib
        compatible = []
        for other in ordinary[head.line_size]:
            rival = other.crib
            overlaps = rival.rune == row.rune and rival.start < row.stop and row.start < rival.stop
            if other.prefix not in excluded and available(other, taken) and not overlaps:
                compatible.append(other)
        return compatible

    selected = []
    uses = Counter()
    for case in range(CASES):
        chooser = rng(edition, case, "source")
        holdouts = []
        for _ in range(2):
            held_heads = {head.prefix for head in holdouts}
            today = {}
            for prefix in sorted(formula.keys() - held_heads):
                choices = []
                for head in formula[prefix]:
                    if available(head, taken):
                        options = mates(head, held_heads)
                        if options:
                            choices.append((head, options))
                if choices:
                    today[prefix] = choices
            fewest = min(uses[prefix] for prefix in today)
            spelling = chooser.choice([prefix for prefix in today if uses[prefix] == fewest])
            head, options = chooser.choice(today[spelling])
            local = [rival for rival in options if rival.crib.rune == head.crib.rune]
            rival = chooser.choice(local or options)
            reserve(head)
            reserve(rival)
            holdouts.extend((head, rival))
            uses[spelling] += 1
        training = []
        for _ in range(TRAIN):
            head = chooser.choice([head for head in heads if available(head, taken)])
            reserve(head)
            training.append(head)
        selected.append(training + holdouts)

    receipt = dict(
        edition=edition, input=w150.CORPUS[edition], source_sha=digest(path),
        units=units, early_distinct=len(early),
        early_formula_spellings=sum(len(rows) >= 2 for rows in early.values()),
        later_eligible=len(heads), later_formula_spellings=len(formula),
        later_formula_occurrences=sum(map(len, formula.values())),
        later_ordinary_occurrences=sum(map(len, ordinary.values())),
        enrolled_formula_uses=dict(uses),
        selected=[[head.crib.location for head in case] for case in selected],
    )
    return units, selected, receipt


def homogeneous_pools(edition, generator):
    alphabet = w150.ALPHABET[edition]
    cap = relaxed_capacity(edition)
    labels = w150.chart(generator)
    offsets = list(accumulate(w150.capacity(edition), initial=0))
    pools = {letter: labels[a:b] for letter, a, b in zip(alphabet, offsets, offsets[1:])}
    for glyph in labels[offsets[-1]:]:
        options = [letter for letter, limit in zip(alphabet, cap) if len(pools[letter]) < limit]
        pools[generator.choice(options)].append(glyph)
    return pools


def omission(blocks, pools, generator):
    widths = list(map(len, blocks))
    generator.shuffle(widths)
    stops = list(accumulate(widths, initial=0))
    source = "".join(blocks)
    chunks = [source[a:b] for a, b in zip(stops, stops[1:])]
    emitted = [generator.randrange(len(chunk)) for chunk in chunks]
    glyphs = []
    for chunk, offset in zip(chunks, emitted):
        choices = [glyph for glyph in pools[chunk[offset]] if glyphs[-1:] != [glyph]]
        glyphs.append(generator.choice(choices))
    return chunks, emitted, glyphs


def surround(glyphs, shift, generator):
    def pick(other):
        n = generator.randrange(82)
        return n + (n >= other)

    left = pick(glyphs[0])
    right = pick(glyphs[-1])
    field = [pick(left), left, *glyphs, right, pick(right)]
    start = 1 + shift
    return field, start, field[start:start + 22]


def deterministic_alias(edition, rows, generator):
    choices = {}
    glyph_for_unit = {}
    for row in rows:
        for unit, glyph in zip(row["blocks"], row["glyphs"]):
            choices[glyph] = tuple(sorted(set(unit)))
            glyph_for_unit[unit] = glyph
    cap = dict(zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
    fit = matching(choices, cap)
    within_cap = fit["status"] == "SAT"
    code = fit.get("key")
    if code is None:
        code = {glyph: chars[0] for glyph, chars in choices.items()}
    pools = {letter: [] for letter in cap}
    for glyph, letter in sorted(code.items()):
        pools[letter].append(glyph)
    used = set(code)
    spare = [glyph for glyph in w150.chart(generator) if glyph not in used]
    for letter, slots in pools.items():
        if spare and not slots:
            slots.append(spare.pop())
    for glyph in spare:
        possible = [letter for letter, slots in pools.items()
                    if not within_cap or len(slots) < cap[letter]]
        pools[generator.choice(possible)].append(glyph)
    selector = {unit: [code[glyph], glyph] for unit, glyph in glyph_for_unit.items()}
    return dict(selector=selector, pools=pools, within_cap=within_cap, hall=fit.get("hall"),
                max_pool=max(map(len, pools.values())))


def generate(edition):
    units, sources, enrollment = enroll(edition)
    enrollment_path = GEN / f"primary_{edition}_enrollment.json"
    write(enrollment_path, dict(time=utc(), **enrollment))
    public = []
    secret = []
    exact = []
    for case, heads in enumerate(sources):
        chart = dict(zip(units, w150.chart(rng(edition, case, "unit-chart"))))
        pools = homogeneous_pools(edition, rng(edition, case, "omission-chart"))
        hints = rng(edition, case, "shifts")
        arms = {"variable": [], "stochastic": []}
        for i, head in enumerate(heads):
            blocks = list(head.crib.units)
            shift = hints.randrange(-1, 2)
            stochastic = omission(blocks, pools, rng(edition, case, f"omission-{i}"))
            for arm, (pieces, offsets, glyphs) in zip(
                arms, ((blocks, None, [chart[unit] for unit in blocks]), stochastic),
            ):
                field, crop, view = surround(glyphs, shift, rng(edition, case, f"margin-{arm}-{i}"))
                arms[arm].append(dict(
                    location=head.crib.location, head=head.prefix, line_size=head.line_size,
                    blocks=pieces, offsets=offsets, glyphs=glyphs, field=field, crop=crop, view=view,
                ))
        shadow = deterministic_alias(edition, arms["variable"], rng(edition, case, "shadow"))
        opaque = rng(edition, case, "routing")
        order = list(arms)
        opaque.shuffle(order)
        for arm in order:
            rows = arms[arm]
            tag = f"{opaque.getrandbits(80):020x}"
            public.append(dict(id=tag, windows=[
                dict(view=row["view"], source="".join(row["blocks"])) if i < TRAIN
                else dict(view=row["view"]) for i, row in enumerate(rows)
            ]))
            exact.append(dict(id=tag, starts=[2 - row["crop"] for row in rows]))
            secret.append(dict(
                id=tag, case=case, arm=arm, windows=rows, key=chart if arm == "variable" else pools,
                **({"shadow": shadow} if arm == "variable" else {}),
            ))
    write(input_path(edition), dict(edition=edition, units=units, capacity=relaxed_capacity(edition),
                                    packets=public))
    write(oracle_path(edition), exact)
    write(answer_path(edition), secret)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=w150.ALPHABET)
    generate(parser.parse_args().edition)
