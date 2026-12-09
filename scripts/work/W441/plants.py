"""Matched archive fixtures with independently decoded physical positions."""

import random

from replay import chart_witness, physical_triangles
from screen import LENGTHS, TRAIN, WIDTH, Leg

CAP = 10_000
LABELS = tuple(range(83))
NAME_AT = 24


def random_row(rng, length, forbidden=()):
    row = []
    for _ in range(length):
        value = rng.choice([glyph for glyph in LABELS if glyph not in forbidden])
        row.append(value)
        forbidden = (value,)
    return row


def draw_training(rng):
    labels = rng.sample(LABELS, 17)
    values = labels + rng.sample(labels, 3)
    for _ in range(CAP):
        rng.shuffle(values)
        if no_double(values):
            return values
    raise TimeoutError("synthetic training cap")


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def continued(rng, training):
    known = rng.sample(sorted(set(training) - {training[-1]}), 7)
    novel = iter(rng.sample(sorted(set(LABELS) - set(training)), 3))
    bound_positions = set(rng.sample(range(10), 7))
    template = [None if pos in bound_positions else next(novel) for pos in range(10)]
    tails = []
    for shift in range(3):
        order = iter(known[shift:] + known[:shift])
        tails.append([next(order) if token is None else token for token in template])
    return tails


def pack(raw):
    rows = []
    at = 0
    sizes = (23, 24)
    while at < len(raw):
        chunk = raw[at:at + sizes[(len(rows) // 2) % 2]]
        upper, lower = [], []
        for i, glyph in enumerate(chunk):
            first, third = divmod(glyph, 5)
            first, second = divmod(first, 5)
            if i % 2 == 0:
                upper.extend((first, second))
                lower.append(third)
            else:
                upper.append(third)
                lower.extend((second, first))
        rows.extend((upper, lower))
        at += len(chunk)
    return rows


def generate(case):
    rng = random.Random(f"W441|plant|{case}")
    dev_n, transfer_n = ((4, 2), (5, 2), (6, 3))[case % 3]
    sharing = sorted(rng.sample(range(6), dev_n) + rng.sample(range(6, 9), transfer_n))
    anchor = rng.choice([p for p in sharing if p < 6])
    short, long = rng.sample([p for p in sharing if p != anchor], 2)
    base = rng.randint(31, 62)
    widths = [rng.randint(1, 7) for _ in LENGTHS]
    widths[anchor], widths[short], widths[long] = 4, 1, 7
    prefix = [0, *random_row(rng, NAME_AT - 1, (0,))]
    middle = draw_training(rng)
    tails = continued(rng, middle)
    physical = {"parallel": [], "crossed": []}
    panels = []
    for p, (n, name_width) in enumerate(zip(LENGTHS, widths)):
        name = random_row(rng, name_width, (prefix[-1],))
        training = middle if p in sharing else draw_training(rng)
        bridge = random_row(rng, base - NAME_AT - 5, (name[-1],))
        bridge += random_row(rng, 1, (bridge[-1], training[0]))
        start = base + name_width - 4
        pair = [tails[0], tails[sharing.index(p) % 3]] if p in sharing else [continued(rng, training)[0]] * 2
        padding = random_row(rng, n - start - WIDTH, {b[-1] for b in pair})
        bank = rng.sample([g for g in LABELS if g != 66], 82)
        chart = [66, *bank]
        frame = rng.choice([g for g in LABELS if g != 66])
        panels.append({"start": start, "name": name, "bridge": bridge, "padding": padding,
                       "chart": chart, "training": training, "holdouts": pair, "frame": frame})
        for arm, tail in zip(physical, pair):
            source = prefix + name + bridge + training + tail + padding
            assert len(source) == n and no_double(source)
            physical[arm].append(pack([frame, *(chart[token] for token in source)]))
    return {"anchor": anchor, "base": base, "sharing": sharing, "physical": physical,
            "panels": panels, "prefix": prefix}


def replay_plant(fixture):
    body = {}
    starts = []
    frame_coordinates = []
    for a, (arm, panel_rows) in enumerate(fixture["physical"].items()):
        body[arm] = []
        for panel, rows in zip(fixture["panels"], panel_rows):
            cells = physical_triangles(rows)
            chart = panel["chart"]
            source = [chart.index(row[-1]) for row in cells[1:]]
            head = fixture["prefix"] + panel["name"] + panel["bridge"]
            tail = panel["holdouts"][a]
            assert cells[0][-1] == panel["frame"]
            assert source == head + panel["training"] + tail + panel["padding"]
            assert len(head) == panel["start"]
            before, after = cells[len(head)], cells[len(head) + 1]
            assert before[2] != after[2]
            if not a:
                starts.append(len(head))
                frame_coordinates.append(after[2])
            body[arm].append(bytes(cell[-1] for cell in cells[1:]))
    reference = fixture["anchor"]
    assert starts[reference] == fixture["base"]
    assert all(abs(starts[p] - starts[reference]) <= 3 for p in fixture["sharing"])
    assert {starts[p] - starts[reference] for p in fixture["sharing"]} >= {-3, 0, 3}
    for p, (left, right) in enumerate(zip(body["parallel"], body["crossed"])):
        begin = starts[p] + TRAIN
        end = starts[p] + WIDTH
        assert left[:begin] == right[:begin] and left[end:] == right[end:]
        assert sorted(left) == sorted(right) and no_double(left) and no_double(right)
    true_legs = {Leg(reference, starts[reference], panel, starts[panel])
                 for panel in fixture["sharing"] if panel != reference}
    for leg in true_legs:
        left, right = (fixture["panels"][i] for i in (reference, leg.panel))
        chart = sorted((left["chart"][t], right["chart"][t]) for t in set(left["training"]))
        fit = chart_witness(body["parallel"], (reference, leg.start, leg.panel, leg.target))
        assert chart == fit["training_chart"] and len(fit["forecasts"]) == 7
    return {arm: tuple(rows) for arm, rows in body.items()}, true_legs, frame_coordinates
