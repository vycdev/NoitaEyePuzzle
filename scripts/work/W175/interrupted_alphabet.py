"""Bound palette violations across every reset state, with and without skips."""

from collections import deque
from itertools import product
import json
from math import gcd
import random
import time

import screen
import source
from euler_controls import draw

WIDTH = screen.WIDTH
CAP = 420
LAYER = 12
SEED = screen.SEED + 800
UPPER = screen.precedent.HEAD
ALPHABETS = (UPPER, UPPER + "0123456789.,;:!?-'\"()/&=",
             UPPER + "0123456789.,;:!?-'\"()/&=abcdefghijklmno@")
MODES = ("one", "arbitrary", "J", "space")


def cycle_displacements(schedule, width, sign):
    size = len(schedule)
    phases = [(i % size, sign * (i // size) * sum(schedule)) for i in range(size * width)]
    prefix = [0]
    for distance in schedule:
        prefix.append(prefix[-1] + sign * distance)
    values = [(phase, (cycles + prefix[phase]) % width) for phase, cycles in phases]
    assert len(set(values)) == len(values)
    return [displacement for _, displacement in values]


def ranked_masks(offsets, width):
    by_displacement = [0] * width
    for i, d in enumerate(offsets):
        by_displacement[d] |= 1 << i
    return tuple(tuple(by_displacement[(cipher - letter) % width] for letter in range(width))
                 for cipher in range(width))


def acceptance_masks(ranks, masks):
    return [sum(row[letter] for letter in ranks) for row in masks]


def rotate(mask, count, bits, full):
    return ((mask << count) | (mask >> (bits - count))) & full


def bit_minimum(body, allowed, ranks, mode, trigger, bits, layer):
    full = (1 << bits) - 1
    reachable = [full] * (layer + 1)
    for symbol in body:
        good = allowed[symbol]
        bad = full ^ good
        next_states = []
        trigger_mask = ranks[symbol][trigger] if trigger is not None else 0
        for k, states in enumerate(reachable):
            valid = states & good
            if k:
                valid |= reachable[k - 1] & bad
            if mode == "arbitrary":
                next_states.append(rotate(valid, 1, bits, full) | rotate(valid, 2, bits, full))
            elif mode == "one":
                next_states.append(rotate(valid, 1, bits, full))
            else:
                extra = valid & trigger_mask
                next_states.append(rotate(valid ^ extra, 1, bits, full) | rotate(extra, 2, bits, full))
        if not next_states[-1]:
            return layer + 1
        reachable = next_states
    return next(i for i, states in enumerate(reachable) if states)


def inverse_mechanics(schedule, width, sign):
    phases = len(schedule)
    size = width * phases
    before_one, before_two = [], []
    for state in range(size):
        phase, displacement = divmod(state, width)
        p = (phase - 1) % phases
        q = (phase - 2) % phases
        after_first = displacement - sign * schedule[p]
        before_one.append(p * width + after_first % width)
        before_two.append(q * width + (after_first - sign * schedule[q]) % width)
    return before_one, before_two


def scalar_minimum(body, palette, schedule, width, sign, mode, trigger):
    """Independent shortest-path dynamic program on separate (phase, displacement) states."""
    phases, size = len(schedule), len(schedule) * width
    p, q = inverse_mechanics(schedule, width, sign)
    charged = [tuple(int((cipher - d) % width not in palette) for d in range(width)) * phases
               for cipher in range(width)]
    triggers = [
        tuple((cipher - d) % width == trigger for d in range(width)) * phases
        for cipher in range(width)
    ] if trigger is not None else None
    infinity = len(body) + 1
    cost = [0] * size
    for symbol in body:
        including = [value + charge for value, charge in zip(cost, charged[symbol])]
        if mode == "one":
            cost = [including[i] for i in p]
        elif mode == "arbitrary":
            cost = [a if a < b else b for a, b in zip(
                (including[i] for i in p), (including[i] for i in q))]
        else:
            hit = triggers[symbol]
            cost = [min(including[i] if not hit[i] else infinity,
                        including[j] if hit[j] else infinity)
                    for i, j in zip(p, q)]
    return min(cost)


def brute_force(body, palette, schedule, width, sign, mode, trigger):
    def follow(cell, phase, angle, cost):
        if cell == len(body):
            return cost
        rank = (body[cell] - angle) % width
        charged = cost + (rank not in palette)
        next_phase = (phase + 1) % len(schedule)
        once = (angle + sign * schedule[phase]) % width
        twice = (once + sign * schedule[next_phase]) % width
        if mode == "one" or (mode != "arbitrary" and rank != trigger):
            return follow(cell + 1, next_phase, once, charged)
        after = follow(cell + 1, (next_phase + 1) % len(schedule), twice, charged)
        if mode == "arbitrary":
            return min(after, follow(cell + 1, next_phase, once, charged))
        return after

    return min(follow(0, p, d, 0) for p, d in product(range(len(schedule)), range(width)))


def tiny_cases():
    rng = random.Random(SEED)
    for i in range(96):
        width = 4 + i % 6
        schedule = rng.choices(range(1, 6), k=2 + i % 4)
        while gcd(sum(schedule), width) != 1:
            schedule[-1] += 1
        body = rng.choices(range(width), k=3 + i % 5)
        palette = set(rng.sample(range(width), rng.randrange(width + 1)))
        sign = 1 - 2 * (i % 2)
        mode = MODES[(i // 2) % len(MODES)]
        trigger = rng.randrange(width) if mode in ("space", "J") else None
        offsets = cycle_displacements(schedule, width, sign)
        masks = ranked_masks(offsets, width)
        valid = acceptance_masks(palette, masks)
        expected = brute_force(body, palette, schedule, width, sign, mode, trigger)
        assert expected == bit_minimum(body, valid, masks, mode, trigger, len(offsets), LAYER)
        assert expected == scalar_minimum(body, palette, schedule, width, sign, mode, trigger)
    return 96


def mode_trigger(plain, mode):
    if mode == "J":
        return plain.index("J")
    if mode == "space":
        return plain.index(" ")
    return None


def physical_steps(weights):
    stops = screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[0])
    notch_weights = (1,) * 52 if weights is None else weights
    return tuple(sum(notch_weights[p - 1] for p in visited)
                 for _, (visited, _) in zip(screen.SCREWS, stops))


def arbitrary_plant(text, frame, sign, charts, weights, rng):
    plain, display = chars = charts
    wheel = deque(display)
    wheel.rotate(plain.index("I") - display.index(frame))
    points = screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[frame % len(screen.SCREWS)])
    notches = (1,) * 52 if weights is None else weights
    tape = [frame]
    hops = []
    for char in text:
        tape.append(wheel[chars[0].index(char)])
        advances = rng.choice((1, 2))
        hops.append(advances)
        for _ in range(advances):
            traversed, _ = next(points)
            for p in traversed:
                wheel.rotate(-sign * notches[p - 1])
    # Cross-check using accumulated stop indices and the unmoved wheels.
    phase = frame % len(screen.SCREWS)
    shift = display.index(frame) - plain.index("I")
    expected = [frame]
    steps = physical_steps(weights)
    for char, advances in zip(text, hops):
        expected.append(display[(plain.index(char) + shift) % WIDTH])
        for _ in range(advances):
            shift += sign * steps[phase]
            phase = (phase + 1) % len(steps)
    assert expected == tape and 1 in hops and 2 in hops
    return tape


def controls(menu):
    rng = random.Random(SEED + 1)
    glyphs = screen.SYNTHETIC_GLYPHS
    plain, display = charts = screen.wheel_replay.components(glyphs, screen.COMPONENTS)
    palette = {plain.index(c) for c in UPPER}
    count = 0
    for _, steps, sign, weights in menu:
        offsets = cycle_displacements(steps, WIDTH, sign)
        masks = ranked_masks(offsets, WIDTH)
        allowed = acceptance_masks(palette, masks)
        for mode in MODES:
            cfg = ("frame", sign, "after")
            frames = rng.sample(glyphs, len(screen.PANELS))
            texts = ["".join(rng.choices(UPPER, k=length)) for length in screen.LENGTHS]
            trigger = mode_trigger(plain, mode)
            trigger_char = None if trigger is None else plain[trigger]
            if mode == "arbitrary":
                raw = [arbitrary_plant(text, frame, sign, charts, weights, rng)
                       for text, frame in zip(texts, frames)]
            else:
                raw = [screen.wheel_replay.encode(
                    text, frame, cfg, glyphs, screen.COMPONENTS, screen.SCREWS, weights, trigger_char, "I"
                ) for text, frame in zip(texts, frames)]
                actual, _ = screen.evaluate(raw, cfg, glyphs, steps, weights, trigger_char, "I")
                assert [row.text for row in actual] == texts
            for body in raw:
                tiles, extra = divmod(len(body) - 2, 2)
                rows = screen.rebuild_rows(body, (3, 3, 3 * tiles + 2 * extra, 3 * tiles + extra))
                assert screen.extract_geometry(["".join(map(str, row)) for row in rows]) == body
                ranked = [display.index(glyph) for glyph in body[1:]]
                assert bit_minimum(ranked, allowed, masks, mode, trigger, len(offsets), LAYER) == 0
            count += 1
    return count


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CAP
    assert [len(set(p)) for p in ALPHABETS] == list(map(len, ALPHABETS)) == [30, 54, 70]
    note = screen.NOTE.read_bytes().split(b"### Follow-up 11 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    literal = json.loads((screen.RESULTS / "literal.json").read_bytes())
    weighted = json.loads((screen.RESULTS / "weighted_eye.json").read_bytes())
    teeth = tuple(weighted["schedule"])
    menu = [(name, tuple(steps), sign, weights)
            for name, steps, weights in (("notches", literal["gaps"], None),
                                         ("teeth", teeth, source.fine_weights(teeth)))
            for sign in (1, -1)]
    tiny = tiny_cases()
    plant_count = controls(menu)
    eyes, _, glyphs, _, inputs = screen.read_inputs()
    packet_set = [("eyes", 1, None, eyes)]
    for name, seeds, builder in (
        ("histogram", literal["null_seeds"][:6], lambda raw, seed: screen.precedent.shuffle_packet(raw, seed)[0]),
        ("bigram", weighted["null_seeds"][:6], draw),
    ):
        for index, seed in enumerate(seeds, 1):
            packet_set.append((name, index, seed, builder(eyes, seed)))
    plain, display = screen.charts(glyphs)
    independent_plain, independent_wheel = screen.wheel_replay.components(glyphs, screen.COMPONENTS)
    assert plain == "".join(independent_plain) and display == independent_wheel
    rank = {glyph: i for i, glyph in enumerate(display)}
    ranked = [[[rank[g] for g in raw[1:]] for raw in packet] for _, _, _, packet in packet_set]
    results = []
    for name, steps, sign, weights in menu:
        offsets = cycle_displacements(steps, WIDTH, sign)
        masks = ranked_masks(offsets, WIDTH)
        recalculated = physical_steps(weights)
        assert recalculated == steps
        for alphabet in ALPHABETS:
            palette = {plain.index(letter) for letter in alphabet}
            eligible = acceptance_masks(palette, masks)
            for mode in MODES:
                trigger = mode_trigger(plain, mode)
                entry = {"schedule": name, "sign": sign, "palette": len(alphabet), "law": mode}
                if time.process_time() >= deadline:
                    results.append({**entry, "status": "UNKNOWN at cap"})
                    continue
                output = []
                for (kind, replicate, seed, _), packet in zip(packet_set, ranked):
                    if time.process_time() >= deadline:
                        break
                    minima = [bit_minimum(body, eligible, masks, mode, trigger, len(offsets), LAYER)
                              for body in packet]
                    row = {"packet": kind, "replicate": replicate, "seed": seed,
                           "layered_minima_at_most_13": minima, "sum_lower_bound": sum(minima)}
                    if kind == "eyes":
                        exact = [scalar_minimum(body, palette, recalculated, WIDTH, sign, mode, trigger)
                                 for body in packet]
                        assert minima == [min(n, LAYER + 1) for n in exact]
                        row["scalar_exact_minima"] = exact
                    output.append(row)
                results.append({**entry, "packets": output,
                                "status": "complete" if len(output) == len(packet_set) else "UNKNOWN at cap"})
    record = {
        "command": "python3 -B scripts/work/W175/interrupted_alphabet.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "inputs": inputs,
        "controls": {"tiny": tiny, "positive_packets": plant_count},
        "palettes": ALPHABETS, "layer_cap": LAYER, "cpu_cap": CAP, "results": results,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "interrupted_alphabet.json", record)))


if __name__ == "__main__":
    run()
