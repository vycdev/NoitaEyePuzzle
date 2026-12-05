"""Bilingual supplied-setting round trips and W326-style rank interventions."""

import random
from collections import Counter
from itertools import chain

from scripts.work.W337.trial import PROSE, no_doubles
from scripts.work.W360 import model, oracle

WIDTHS = ((65,), (7, 58), (19, 45), (8, 56), (1, 63), (32, 31),
          (65,), (17, 47), (1, 101, 103, 106, 99, 90))
CHART = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:model.SIZE]
FRAME = 123
CAP = 256


def hand_checks():
    assert model.RANK_WORDS == oracle.SUFFIX_RANKS
    key = (11, 17, 12)
    coupled = oracle.forward_matrix(3, key, False)
    assert oracle.transform((2, 3, 5), *coupled) == (35, 5, 10)
    assert model.decode_block((35, 5, 10), key, False) == (2, 3, 5)
    assert model.decode_block((35, 3), key, False) == (2, 3)
    assert model.decode_block((13, 20, 17), key, True) == (2, 3, 5)
    assert len(model.ALPHABET) == len(set(model.ALPHABET)) == len(CHART) == 83
    assert 66 in CHART and CHART != tuple(range(83))

    panel = oracle.plant_panel((6,))
    geom = panel[1]
    late = model.Setting("late", "body", 0)
    assert oracle.replay((2, 3, 5, 7), geom, late, tuple(range(83)), FRAME) == (
        FRAME, 66, 2, 58, 41, 39,
    )
    # A nonzero three-shear cycle can cancel the first coordinate in the inverse.
    assert model.decode_block((1, 0, 0), (1, 1, 1), False) == (0, 1, 82)
    assert inverse_column(3, (1, 1, 1), False, 0) == (0, 1, -1)


def generate(setting, chart_index, rng):
    bodies, attempts = [], []
    for index, widths in enumerate(WIDTHS):
        panel = oracle.plant_panel(widths)
        geom = panel[1]
        row_ids = tuple(row[0] for row in geom[2:])
        n = len(row_ids)
        for draw in range(1, CAP + 1):
            if index < len(PROSE):
                # Retain exact authored text. Redraw only the fragment start.
                bank = " ".join(PROSE[index::2])
                start = rng.randrange(len(bank) - n + 1)
                plain = tuple(model.ALPHABET.index(char) for char in bank[start:start + n])
                raw = oracle.replay(plain, geom, setting, CHART, FRAME)
                if not no_doubles(raw[1:]):
                    continue
            else:
                assert n == 6 * len(CHART)
                glyphs = []
                for _ in range(6):
                    cycle = rng.sample(CHART, len(CHART))
                    if cycle[0] == (glyphs[-1] if glyphs else 66):
                        cycle[0], cycle[1] = cycle[1], cycle[0]
                    glyphs.extend(cycle)
                raw = (FRAME, 66, *glyphs)
                plain = oracle.replay(raw, geom, setting, CHART)
                if len(set(plain)) != model.SIZE:
                    continue
            assert len(plain) == n
            assert model.decode(raw, row_ids, setting, chart_index) == plain
            assert oracle.replay(plain, geom, setting, CHART, FRAME) == raw
            assert oracle.replay(raw, geom, setting, CHART) == plain
            assert oracle.physical_values(oracle.draw_rows(raw, panel)) == raw
            bodies.append((plain, raw, row_ids, panel))
            attempts.append(draw)
            break
        else:
            raise RuntimeError(f"Plant enrollment capped for {setting.label}, panel {index + 1}")
    assert set(chain.from_iterable(body[0] for body in bodies)) == set(range(model.SIZE))
    assert set(chain.from_iterable(body[1][2:] for body in bodies)) == set(CHART)
    assert all(no_doubles(raw[1:]) for _, raw, _, _ in bodies)
    return bodies, attempts


def inverse_column(width, key, parallel, column):
    if width == 1 or parallel:
        return tuple(int(i == column) for i in range(width))
    a, d, e = key
    if width == 2:
        return ((1, 0), (-a, 1))[column]
    return ((1 - a * d * e, d * e, -e), (-a, 1, 0), (a * d, -d, 1))[column]


def forward_column(width, key, parallel, column):
    if width == 1 or parallel:
        return tuple(int(i == column) for i in range(width))
    a, d, e = key
    if width == 2:
        return ((1, 0), (a, 1))[column]
    return ((1, 0, e), (a, 1, a * e), (0, d, 1))[column]


def shift_expected(values, column, delta):
    return tuple((value + coefficient * delta) % model.SIZE
                 for value, coefficient in zip(values, column))


def changed(sequence, index, value):
    return sequence[:index] + (value,) + sequence[index + 1:]


def physical_pulse(raw, raw_index, replacement, direction_slot, panel, observed):
    physical_rows = [list(row) for row in oracle.draw_rows(raw, panel)]
    r, c = panel[1][raw_index][2][direction_slot]
    physical_rows[r][c] = replacement
    assert oracle.physical_values(physical_rows) == observed
    assert oracle.draw_rows(observed, panel) == tuple(map(tuple, physical_rows))


def pulse(setting, bodies, chart_index):
    counters = Counter()
    physical_roles = set()
    parallel = setting.law == "parallel"
    for plain, raw, row_ids, panel in bodies:
        raw_frame = changed(raw, 0, (raw[0] + 1) % 125)
        assert model.decode(raw_frame, row_ids, setting, chart_index) == plain
        physical_pulse(raw, 0, 4, 2, panel, raw_frame)
        counters["raw frame ignored"] += 1
        invalid = changed(raw, 1, 67)
        physical_pulse(raw, 1, 2, 2, panel, invalid)
        try:
            model.decode(invalid, row_ids, setting, chart_index)
        except AssertionError:
            counters["external 66 rejected"] += 1
        else:
            raise AssertionError("an invalid leading indicator was accepted")
        placement = list(model.blocks(row_ids, setting))
        other = [(tuple(i - 2 for i in cells), key)
                 for cells, key, _ in oracle.layout(panel[1], setting)]
        assert placement == other
        for indices, key in placement:
            first, width = indices[0] + 2, len(indices)
            last = first + width
            within = tuple(chart_index[glyph] for glyph in raw[first:last])
            expected = plain[first - 2:last - 2]
            matrix, offset = oracle.forward_matrix(width, key, parallel)
            for column, z in enumerate(within):
                inv = inverse_column(width, key, parallel, column)
                fwd = forward_column(width, key, parallel, column)
                i = first + column
                for rank, glyph in enumerate(CHART):
                    if rank != z and glyph != raw[i - 1] and (
                        i + 1 == len(raw) or glyph != raw[i + 1]
                    ):
                        updated = changed(within, column, rank)
                        found = model.decode_block(updated, key, parallel)
                        assert found == shift_expected(expected, inv, rank - z)
                        counters["inverse rank pulses"] += 1

                        before, after = oracle.digits(raw[i]), oracle.digits(glyph)
                        differences = [slot for slot in range(3) if before[slot] != after[slot]]
                        if len(differences) == 1:
                            slot = differences[0]
                            seam = row_ids[first - 2] != row_ids[last - 3]
                            role = (width, column, slot, seam)
                            if role not in physical_roles:
                                altered = changed(raw, i, glyph)
                                physical_pulse(raw, i, after[slot], slot, panel, altered)
                                restored = oracle.replay(altered, panel[1], setting, CHART)
                                assert restored == model.decode(altered, row_ids, setting, chart_index)
                                assert restored[first - 2:last - 2] == found
                                assert restored[:first - 2] == plain[:first - 2]
                                assert restored[last - 2:] == plain[last - 2:]
                                physical_roles.add(role)

                    if rank != expected[column]:
                        updated = changed(expected, column, rank)
                        found = oracle.transform(updated, matrix, offset)
                        emitted = tuple(CHART[value] for value in found)
                        seam = raw[first - 1:first] + emitted + raw[last:last + 1]
                        if no_doubles(seam):
                            assert found == shift_expected(within, fwd, rank - expected[column])
                            counters["forward rank pulses"] += 1

    counters["single-pupil physical replays"] = len(physical_roles)
    counters["roles in crossing blocks"] = sum(seam for _, _, _, seam in physical_roles)
    return dict(counters)


def qualify(menu=model.MENU, seed=model.SEED * 100 + 1):
    hand_checks()
    rng = random.Random(seed)
    chart_index = {glyph: rank for rank, glyph in enumerate(CHART)}
    reports = {}
    for setting in menu:
        bodies, attempts = generate(setting, chart_index, rng)
        counts = pulse(setting, bodies, chart_index)
        block_widths = Counter(len(indices) for _, _, row_ids, _ in bodies
                               for indices, _ in model.blocks(row_ids, setting))
        assert set(block_widths) == {1, 2, 3}
        reports[setting.label] = {
            "plant_draws": attempts,
            "plant_bodies": len(bodies),
            "plant_characters": sum(len(plain) for plain, *_ in bodies),
            "block_widths": dict(block_widths),
            **counts,
        }
    return reports
