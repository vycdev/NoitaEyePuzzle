"""Necessary character-support bounds for the W337 charts and clock laws."""

import json
import random
import time
from collections import Counter
from itertools import combinations, product

from scripts.work.W337 import model, replay, trial


SIZE = model.SIZE
FULL = (1 << SIZE) - 1
TAIL = 29
PUNCT = " .,!?\'\":-"
PALETTE38 = set(model.ALPHABET[:29] + PUNCT)
PALETTE53 = PALETTE38 | {c for c in model.ALPHABET if c.islower()}
PALETTES = {38: PALETTE38, 53: PALETTE53, 66: PALETTE53 | set("0123456789()/")}
SCOPES = ("any-named-chart", "any-uppercase-keyword")
CELLS = tuple(product(("feedback", "unit"), ("encrypted", "external")))
SEED = trial.SEED * 100 + 1


def rotate_mask(mask, distance):
    distance %= SIZE
    return ((mask << distance) | (mask >> (SIZE - distance))) & FULL


def zero_phase_masks(palette, scope):
    chart_sites = tuple(tuple(chart.index(rank) for chart in model.build_charts()) for rank in range(SIZE))
    support = tuple(model.ALPHABET.index(letter) for letter in palette)
    site_masks = tuple(sum(1 << ((rank - plain) % SIZE) for plain in support) for rank in range(SIZE))
    if scope == "any-uppercase-keyword":
        return (FULL,) * TAIL + site_masks[TAIL:]
    masks = []
    for a, b, c in chart_sites:
        masks.append(site_masks[a] | site_masks[b] | site_masks[c])
    return tuple(masks)


def clock_updates(body, clock):
    return (1 for _ in body) if clock == "unit" else (1 + rank % 5 for rank in body)


def mask_sequence(body, clock, masks):
    q, out = 0, []
    for rank, advance in zip(body, clock_updates(body, clock)):
        out.append(rotate_mask(masks[rank], -q))
        q = (q + advance) % SIZE
    return tuple(out)


def phase_profile(masks):
    misses, last_miss = [0] * SIZE, [-1] * SIZE
    longest = 0
    for t, allowed in enumerate(masks):
        rejected = FULL ^ allowed
        while rejected:
            low_bit = rejected & -rejected
            phase = low_bit.bit_length() - 1
            misses[phase] += 1
            longest = max(longest, t - last_miss[phase] - 1)
            last_miss[phase] = t
            rejected ^= low_bit
    longest = max(longest, len(masks) - 1 - min(last_miss))
    return min(misses), longest


def inverse_sites():
    oracle = replay.Encoder(tuple(range(SIZE)), model.MENU[0], {})
    maps = [{rank: position for position, rank in enumerate(chart)} for chart in oracle.charts]
    return tuple(frozenset(index[rank] for index in maps) for rank in range(SIZE))


def verify_masks(body, clock, scope, palette, masks):
    """Use explicit corrected chart addresses and the phase bit at each cell."""
    support = {replay.ORACLE_ALPHABET.index(letter) for letter in palette}
    sites = inverse_sites()
    primary = tuple(masks)
    total = 0
    for t, emitted in enumerate(body):
        addresses = sites[emitted] if scope == "any-named-chart" else (emitted,)
        for phase in range(SIZE):
            allowed = (scope == "any-uppercase-keyword" and emitted < TAIL) or any(
                (address - total - phase) % SIZE in support for address in addresses
            )
            assert bool(primary[t] & (1 << phase)) == allowed
        total += 1 if clock == "unit" else 1 + divmod(emitted, 5)[1]


def running_intersection_profile(masks):
    phase_bits = [1 << p for p in range(SIZE)]
    hits = max(sum(bool(mask & bit) for mask in masks) for bit in phase_bits)
    longest = 0
    for start in range(len(masks)):
        intersect = FULL
        for end in range(start, len(masks)):
            intersect &= masks[end]
            if not intersect:
                break
            longest = max(longest, end - start + 1)
    return len(masks) - hits, longest


def anchor_histogram(body, clock):
    result, q = [0] * SIZE, 0
    for rank, advance in zip(body, clock_updates(body, clock)):
        if rank >= TAIL:
            result[(rank - q) % SIZE] += 1
        q = (q + advance) % SIZE
    return tuple(result)


def pair_minimum(left, right, widths, verify):
    """Fix the left phase by simultaneous cyclic relabeling of the palette."""
    size = len(left)
    best = [sum(left) + sum(right)] * len(widths)
    for shift in range(size):
        r = right[-shift:] + right[:-shift]
        counts = sorted(a + b for a, b in zip(left, r))
        for i, width in enumerate(widths):
            best[i] = min(best[i], sum(counts[:size - width]))
    if verify:
        assert best == verify_pair(left, right, widths, size)
    return best


def verify_pair(left, right, widths, size):
    best = [sum(left) + sum(right)] * len(widths)
    shifted = list(right)
    for _ in range(size):
        multiplicities = Counter(map(sum, zip(left, shifted)))
        for i, width in enumerate(widths):
            needed, total = size - width, 0
            for count, frequency in sorted(multiplicities.items()):
                selected = min(needed, frequency)
                total += selected * count
                needed -= selected
                if needed == 0:
                    break
            best[i] = min(best[i], total)
        shifted.append(shifted.pop(0))
    return best


def qualify():
    assert tuple(map(len, PALETTES.values())) == tuple(PALETTES)
    rng = random.Random(SEED)
    named = model.build_charts()
    assert all(chart[TAIL:] == tuple(range(TAIL, SIZE)) for chart in named)
    positive = 0
    for clock, frame in CELLS:
        for case in range(24):
            chart_group = named
            if case >= 12:
                fronts = [rng.sample(range(TAIL), rng.randrange(1, TAIL + 1)) for _ in range(3)]
                chart_group = [tuple(front + [j for j in range(SIZE) if j not in front]) for front in fronts]
            text = trial.PROSE[case % len(trial.PROSE)]
            assert set(text) <= PALETTE38
            q = rng.randrange(SIZE)
            plant_phase = q
            emitted = [66] if frame == "external" else []
            for character in text:
                chart = rng.choice(chart_group)
                read_order = chart[q:] + chart[:q]
                rank = read_order[replay.ORACLE_ALPHABET.index(character)]
                emitted.append(rank)
                q = (q + (rank % 5 if clock == "feedback" else 0) + 1) % SIZE
            body = tuple(emitted[int(frame == "external"):])
            for scope in (SCOPES if case < 12 else SCOPES[1:]):
                masks = mask_sequence(body, clock, zero_phase_masks(PALETTE38, scope))
                assert all(mask & (1 << plant_phase) for mask in masks)
                assert phase_profile(masks) == running_intersection_profile(masks) == (0, len(body))
                verify_masks(body, clock, scope, PALETTE38, masks)
            positive += 1
    incompatible = 0
    for case in range(96):
        left_values = (0, 1, 2, 3) if case == 0 else tuple(rng.randrange(7) for _ in range(4))
        right_values = tuple(rng.randrange(7) for _ in range(4))
        left, right = (tuple(values.count(i) for i in range(7)) for values in (left_values, right_values))
        expected = min(
            sum((rank + q_left) % 7 not in palette for rank in left_values)
            + sum((rank + q_right) % 7 not in palette for rank in right_values)
            for palette in combinations(range(7), 3) for q_left, q_right in product(range(7), repeat=2)
        )
        assert pair_minimum(left, right, (3,), True) == [expected]
        incompatible += expected > 0
    assert incompatible > 0
    return {"positive_bodies": positive, "tiny_pairs": 96, "incompatible_tiny_pairs": incompatible}


def load_inputs():
    literal = json.loads((model.RESULTS / "literal.json").read_bytes())
    csv_data, native = model.CSV.read_bytes(), model.JSON.read_bytes()
    assert all(trial.sha256(data) == literal["inputs"][str(path.relative_to(model.ROOT))]
               for path, data in ((model.CSV, csv_data), (model.JSON, native)))
    raw, records = model.read_csv(csv_data)
    replay.read_physical(native, model.NAMES, records)
    eye = tuple(tuple(panel[1:]) for panel in raw)
    artifact = (model.ROOT / literal["bulk"]["file"]).read_bytes()
    assert trial.sha256(artifact) == literal["bulk"]["sha256"]
    controls = json.loads(artifact)["ciphertext_controls"]
    ranks = {glyph: rank for rank, glyph in enumerate(literal["glyphs_in_rank_order"])}
    return eye, controls, ranks


def profile(packet, ranks, masks, direct=False):
    ranked = [tuple(ranks[glyph] for glyph in panel) for panel in packet]
    cases = {}
    for clock, frame in CELLS:
        bodies = [panel[int(frame == "external"):] for panel in ranked]
        measurements = {}
        for scope in SCOPES:
            measurements[scope] = {}
            for width, palette in PALETTES.items():
                scans = []
                for body in bodies:
                    allowed = mask_sequence(body, clock, masks[scope, width])
                    result = phase_profile(allowed)
                    assert result == running_intersection_profile(allowed)
                    if direct:
                        verify_masks(body, clock, scope, palette, allowed)
                    scans.append(result)
                measurements[scope][width] = scans
        hist = [anchor_histogram(body, clock) for body in bodies]
        pairs = [pair_minimum(hist[a], hist[b], tuple(PALETTES), True)
                 for a, b in combinations(range(len(bodies)), 2)]
        cases[f"{clock}/{frame}"] = {
            "panels": measurements, "anchor_counts": list(map(sum, hist)), "pairs": pairs,
        }
    return cases


def metrics(result):
    overview = {}
    for case, values in result.items():
        for scope, profiles in values["panels"].items():
            for width, rows in profiles.items():
                prefix = f"{case}/{scope}/{width}"
                overview[prefix + "/total_misses"] = sum(misses for misses, _ in rows)
                overview[prefix + "/max_interval"] = max(length for _, length in rows)
        for column, width in enumerate(PALETTES):
            overview[f"{case}/common-palette/{width}/zero_pairs"] = sum(
                pair[column] == 0 for pair in values["pairs"]
            )
    return overview


def main():
    start = time.perf_counter()
    checks = qualify()
    eye, controls, ranks = load_inputs()
    masks = {(scope, width): zero_phase_masks(palette, scope)
             for scope, (width, palette) in product(SCOPES, PALETTES.items())}
    observed = profile(eye, ranks, masks, direct=True)
    null_ranges = {}
    for arm, packets in controls.items():
        scans = [metrics(profile(packet, ranks, masks)) for packet in packets]
        null_ranges[arm] = {key: [min(row[key] for row in scans), max(row[key] for row in scans)]
                            for key in scans[0]}
    result = {"regenerate": "python3 -B -m scripts.work.W337.support", "seed": SEED,
              "checks": checks, "null_copies_per_arm": trial.COUNT,
              "palettes": {k: "".join(sorted(v)) for k, v in PALETTES.items()},
              "eye_by_case": observed, "eye_metrics": metrics(observed), "null_ranges": null_ranges,
              "seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "support.json", result)
    print(result["checks"], result["seconds"])


if __name__ == "__main__":
    main()
