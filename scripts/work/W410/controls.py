"""Fresh matched positive, renamed-gap and splash-only packets for W410."""

from collections import Counter
from dataclasses import dataclass
from random import Random
from string import ascii_uppercase

from screen import (ARMS, PANELS, REALITY, SEED, SPLASH, Panel, blocks, check_packet, eligible,
                    evaluate, no_doubles, pattern, profile, scan)

VISIBLE = "ACDEHLNOPRSU"
LATENT = "JKQVXZ"
SHAPES = {2: ((0, 1),), 3: ((0, 1, 0), (0, 1, 2)),
          4: ((0, 1, 0, 1), (0, 1, 0, 2), (0, 1, 2, 0), (0, 1, 2, 3))}
EXTRA_ALIAS = "AFHIR"


@dataclass(frozen=True)
class Plant:
    left_panel: int
    left_start: int
    right_panel: int
    right_start: int
    mirror: int
    names: tuple
    different: tuple
    first: tuple
    second: tuple
    left_slot: tuple
    right_slot: tuple
    different_slot: tuple
    mask: tuple


def head_tokens():
    seen = Counter()
    tokens = []
    for letter in SPLASH:
        tokens.append((letter, seen[letter] % 2))
        seen[letter] += 1
    return tuple(tokens)


def tail_tokens(exposure, rng, taught):
    overlap = [i for i, letter in enumerate(REALITY) if letter in SPLASH]
    mask = tuple(sorted(rng.sample(overlap, exposure)))
    tokens = []
    for i, letter in enumerate(REALITY):
        aliases = range(4 if letter in EXTRA_ALIAS else 3)
        choices = [(letter, j) for j in aliases if ((letter, j) in taught) == (i in mask)]
        tokens.append(rng.choice([token for token in choices if not tokens or token != tokens[-1]]))
    return tuple(tokens), mask


def plant_pair(left, right, packet, arm, width, visible, exposure, rng):
    a = rng.choice(eligible(packet[left], width + len(SPLASH)))
    b = rng.choice(eligible(packet[right], width + len(REALITY)))
    mirror = b - width - 1 if b - width - 1 >= 1 else b + width + len(REALITY) + 1
    first = head_tokens()
    second, mask = tail_tokens(exposure, rng, set(first))
    choices = SHAPES[width]
    shape = rng.choice(choices if arm == "literal" else choices[:-1])
    classes = max(shape) + 1
    pool = VISIBLE if visible else LATENT
    names = tuple(rng.sample(pool, classes))
    for _ in range(10_000):
        different = tuple(rng.sample(pool, classes))
        if different != names:
            break
    else:
        raise RuntimeError("renamed slot draw cap")
    left_slot = tuple((names[k], 0) for k in shape)
    right_slot = tuple((names[k], int(arm == "pattern")) for k in shape)
    different_slot = tuple((different[k], int(arm == "pattern")) for k in shape)
    return Plant(left, a, right, b, mirror, names, different, first, second,
                 left_slot, right_slot, different_slot, mask)


def encode(tokens, encoder):
    return tuple(encoder[token] for token in tokens)


def make_chart(plants, inventory, rng):
    tokens = tuple((letter, i) for letter in ascii_uppercase
                   for i in range(4 if letter in EXTRA_ALIAS else 3))
    marker_joins = {p.first[0] for p in plants if p.left_start == 1}
    marker_joins.update(p.right_slot[0] for p in plants if p.right_start == 1)
    marker_joins.update(p.different_slot[0] for p in plants if p.right_start == 1)
    for _ in range(10_000):
        encoder = dict(zip(tokens, rng.sample(inventory, len(inventory))))
        if all(encoder[join] != 66 for join in marker_joins):
            return encoder
    raise RuntimeError("chart draw cap")


def place(body, start, wire):
    stop = start + len(wire)
    assert 0 < start and stop <= len(body)
    assert all(value is None for value in body[start:stop])
    body[start:stop] = wire


def shuffled_tail(wire, incoming, rng):
    shuffled = list(wire)
    for draws in range(1, 10_001):
        rng.shuffle(shuffled)
        if no_doubles((incoming, *shuffled)):
            return tuple(shuffled), draws
    raise RuntimeError("synthetic negative shuffle cap")


def plant_triplet(packet, plants, inventory, encoder, rng):
    bodies = [[[66] + [None] * (len(panel.body) - 1) for panel in packet] for _ in range(3)]
    shuffles = []
    for p in plants:
        splash = encode(p.first + p.left_slot, encoder)
        reality = encode(p.second, encoder)
        right_slot = encode(p.right_slot, encoder)
        changed_slot = encode(p.different_slot, encoder)
        changed_tail, draws = shuffled_tail(reality, right_slot[-1], rng)
        shuffles.append(draws)
        for variant, slot, mirror, tail in zip(bodies,
                                                (right_slot, changed_slot, right_slot),
                                                (changed_slot, right_slot, changed_slot),
                                                (reality, reality, changed_tail)):
            place(variant[p.left_panel], p.left_start, splash)
            place(variant[p.right_panel], p.right_start, slot + tail)
            place(variant[p.right_panel], p.mirror, mirror)

    missing = set(inventory) - {value for body in bodies[0] for value in body}
    for lanes in zip(*bodies):
        for i in range(1, len(lanes[0])):
            if lanes[0][i] is not None:
                assert all(lane[i] is not None for lane in lanes)
                continue
            assert all(lane[i] is None for lane in lanes)
            forbidden = {lane[j] for lane in lanes for j in (i - 1, i + 1) if j < len(lane)}
            choices = (missing - forbidden) or (set(inventory) - forbidden)
            value = rng.choice(sorted(choices))
            for lane in lanes:
                lane[i] = value
            missing.discard(value)
    assert not missing
    packets = tuple(tuple(Panel(tuple(body), frame.starts) for body, frame in zip(lane, packet))
                    for lane in bodies)
    for mate in packets:
        check_packet(mate)
        assert [Counter(panel.body) for panel in mate] == [Counter(panel.body) for panel in packets[0]]
    return packets, shuffles


def grade_at_anchor(packet, p, width):
    left = next(b for b in blocks(packet, width, True, len(SPLASH))
                if (b.panel, b.start) == (p.left_panel, p.left_start))
    right = next(b for b in blocks(packet, width, False, len(REALITY))
                 if (b.panel, b.start) == (p.right_panel, p.right_start))
    outcome = evaluate(left, right, profile(left.text, SPLASH), profile(right.text, REALITY))
    return left, right, outcome


def controls_iter(packet, seed=SEED, count=24):
    rng = Random(seed)
    inventory = sorted({glyph for panel in packet for glyph in panel.body})
    for case in range(count):
        arm = ARMS[(case % 24) // 12]
        index = case % 12
        width_count = 3 if arm == "literal" else 2
        width = 5 - width_count + index % width_count
        visible = index // width_count % 2 == 0
        exposure = (8, 11, 14)[case % 3]
        a, b, c, d = rng.sample(range(len(packet)), 4)
        plants = tuple(plant_pair(x, y, packet, arm, width, visible, exposure, rng)
                       for x, y in ((a, b), (c, d)))
        encoder = make_chart(plants, inventory, rng)
        mates, attempts = plant_triplet(packet, plants, inventory, encoder, rng)
        yield case, arm, width, visible, plants, encoder, mates, attempts


def run_controls(packet, row_lengths):
    from replay import audit_planted_wires

    receipts = []
    for case, arm, width, visible, plants, encoder, mates, attempts in controls_iter(packet):
        setting = f"{arm}_{width}"
        audit_planted_wires(mates, plants, width, encoder, row_lengths, visible)
        expected = (2, 2 if arm == "pattern" and not visible else 0)
        anchor_receipts = []
        for mate_index, mate in enumerate(mates):
            count = 0
            details = []
            for p in plants:
                left, right, outcome = grade_at_anchor(mate, p, width)
                phase, mask, correct, arms = outcome
                count += phase == "hit" and arm in arms
                if mate_index in (0, 1):
                    assert mask == correct == p.mask
                    assert pattern(left.slot) == pattern(right.slot)
                details.append({"splash": [PANELS[p.left_panel], p.left_start],
                                "reality": [PANELS[p.right_panel], p.right_start],
                                "phase": phase, "arms": arms, "mask": mask, "correct": correct})
            if mate_index < 2:
                assert count == expected[mate_index], (case, mate_index, details)
            summary = scan(mate)
            anchor_receipts.append({"anchor_hits": count, "anchors": details,
                                    "menu_disjoint": summary["settings"][setting]["disjoint"],
                                    "menu_score": summary["score"],
                                    "menu_hits": summary["settings"][setting]["placements"]})
        receipts.append({"case": case + 1, "arm": arm, "width": width, "visible": visible,
                         "attempts": attempts, "mates": anchor_receipts})
    assert sum(row["mates"][2]["anchor_hits"] > 0 for row in receipts) <= 2
    return receipts
