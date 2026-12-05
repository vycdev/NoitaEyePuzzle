"""Finite local certificates for clocks, physical routing and column effects."""

import math
import time
from collections import Counter
from itertools import product

from adapters import ADAPTERS, ALPHABET, decode, encode, menu
from audit import OUTPUT, admissible, fixture_raw, fixtures, write_json
from reference import PINS, SIZE, Trace, block_trace, blocks, changed_positions, clock, physical_check, segments


def keyword_periods():
    source = ADAPTERS["W004"]
    chart = list(range(SIZE))
    rows = []
    for key, schedule in menu("W004"):
        period = len(key) if schedule == "unbroken" else 27 * len(key) // math.gcd(33, len(key))
        extra = int(schedule == "late")
        length = period * 2 + extra + 1
        shifts = [clock(key, schedule, t) for t in range(length)]
        assert shifts == source.trial.key_ranks(key, schedule, length)
        assert shifts[extra:extra + period] == shifts[extra + period:extra + 2 * period]
        assert source.replay.encode("A" * length, key, schedule, chart) == [66] + shifts
        for glyph in chart:
            raw = [66] + [glyph] * length
            assert source.trial.decrypt(raw, key, schedule, chart) == "".join(
                ALPHABET[(glyph - shift) % SIZE] for shift in shifts)
        if schedule == "late":
            assert shifts[0] == shifts[1]
        rows.append({"setting": [key, schedule], "upper_period": period, "prefix": extra,
                     "exact_scalar_cells": length * SIZE})
    return rows


def frame_certificates():
    source = ADAPTERS["W170"]
    chart = tuple(range(SIZE))
    tables = source.trial.inverse(source.trial.chart_pair(chart))
    reference = source.replay.chart_pair(chart)
    assert source.trial.chart_pair(chart) == reference
    shared = {g for g in chart if tables[0][g] == tables[1][g]}
    lower_marker_rank, upper_marker_rank = SIZE - 1 - (124 - 66), 66
    marker_scope = set(range(lower_marker_rank, upper_marker_rank + 1))
    marker_check = []
    for rank in sorted(marker_scope):
        admissible_chart = tuple(list(range(rank)) + [66] + list(range(67, 67 + SIZE - 1 - rank)))
        assert admissible_chart[rank] == 66 and len(admissible_chart) == SIZE and max(admissible_chart) < 125
        a, b = source.trial.inverse(source.trial.chart_pair(admissible_chart))
        assert a[66] == b[66]
        marker_check.append((rank, a[66]))
    assert marker_scope <= shared
    shift_distances = [sum(a != b for a, b in zip(PINS, PINS[d:] + PINS[:d]))
                       for d in range(len(PINS))]
    assert [i for i, d in enumerate(shift_distances) if d == 0] == [0]
    mode_records = []
    for setting in menu("W170"):
        origin, assignment, step = setting
        for frame in range(125):
            position_charts = [
                (frame + t if origin == "frame" else t) % 30 for t in range(30)
            ]
            expected = [(int(PINS[which]) ^ assignment, step * t % SIZE)
                        for t, which in enumerate(position_charts)]
            assert list(source.trial.clocks(30, frame, setting)) == expected
            for glyph in chart:
                actual = source.trial.decode([glyph] * 30, frame, setting, tables)
                assert actual == "".join(ALPHABET[(reference[pin].index(glyph) - wheel) % SIZE]
                                         for pin, wheel in expected)
        mode_records.append({"setting": setting, "full_rank_frame_phase_cells": 125 * 30 * SIZE})
    pairs = Counter()
    for a, b in product(range(125), repeat=2):
        distance = shift_distances[(b - a) % 30]
        direct = sum(PINS[(a + t) % 30] != PINS[(b + t) % 30] for t in range(30))
        assert direct == distance
        pairs[(SIZE - len(shared)) * distance] += 1
    assert sum(pairs.values()) == 125 ** 2

    chart, panels = next(fixtures("W170"))
    examples = []
    for setting in menu("W170"):
        if setting[0] != "frame":
            continue
        p = panels[0]
        raw, text, _ = fixture_raw("W170", p[0], setting, chart, *p[1:])
        for shift in range(1, 30):
            new_frame = (raw[0] + shift) % 125
            if (new_frame - raw[0]) % 30 == 0:
                continue
            variant = encode("W170", p[0], setting, chart, text, new_frame)
            if variant[1:] == raw[1:] or not admissible(variant, chart, "W170"):
                continue
            assert decode("W170", p[0], setting, chart, variant) == text
            trace = Trace("W170", p[0], setting, chart, new_frame)
            assert trace.decode(variant) == text
            physical_check(variant, p[0])
            examples.append({"setting": setting, "frame_before_after": [raw[0], new_frame],
                             "changed_body_glyphs": len(changed_positions(raw[1:], variant[1:]))})
            break
        else:
            raise AssertionError(("no same-text frame compensation", setting))
    return {"modes": mode_records, "shared_rank_labels": sorted(shared),
            "different_rank_labels": sorted(set(range(SIZE)) - shared), "legal_marker_ranks": marker_check,
            "frame_offset_distance": shift_distances, "frame_pair_changed_cell_histogram": pairs,
            "frame_compensation_examples": examples}


def swap_support():
    source = ADAPTERS["W222"]
    layouts = list(product(range(1, 7), repeat=3))
    layouts.extend(p[0].widths for _, panels in fixtures("W222") for p in panels)
    counts, witnesses = Counter(), {}
    for widths in layouts:
        n = sum(widths) - 1
        layout = source.replay.layout(widths)
        stencil = source.replay.reconstruct(layout)
        row_ids = [slot.row_pair for slot in stencil[1:]]
        pairs, singletons = source.trial.physical_plan(row_ids)
        assert (pairs, singletons) == source.replay.plan(stencil)
        spans = segments([widths[0] - 1, *widths[1:]])
        identity = list(range(n))
        for reset in ("body", "row"):
            options = {}
            for mask in ("original", "zero", "complement"):
                actual = source.trial.undo_swaps(identity, pairs, reset, mask)
                reference = identity.copy()
                for start, end in spans:
                    for raw in range(start, end - 1, 2):
                        if reset == "row":
                            phase = (raw - start) // 2
                        else:
                            phase = sum((b - a) // 2 for a, b in spans if b <= start) + (raw - start) // 2
                        bit = PINS[phase % 30]
                        if (mask, bit) in (("original", "1"), ("complement", "0")):
                            reference[raw:raw + 2] = [raw + 1, raw]
                assert actual == reference
                assert all(actual[pos] == pos for pos in singletons)
                assert all(actual[actual[pos]] == pos for pos in identity)
                options[mask] = actual
                counts["routing_laws"] += 1
            assert options["zero"] == identity
            for a, b, _, _ in pairs:
                assert {options["original"][a], options["complement"][a]} == {a, b}
                assert {options["original"][b], options["complement"][b]} == {a, b}
            if reset == "body":
                body = options
            else:
                for mask in options:
                    sites = changed_positions(options[mask], body[mask])
                    counts[f"{mask}_different_positions_across_reset"] += len(sites)
                    if sites and mask not in witnesses:
                        witnesses[mask] = {"raw_row_widths": widths, "changed_destinations": sites}
    return {"layouts": len(layouts), "counts": counts, "reset_witnesses": witnesses}


def transfer(value, loan, place, delta, digitwise):
    shift = (111 // SIZE ** place) % SIZE
    signed_shift = shift if delta > 0 else -shift
    advance, out = divmod(value + signed_shift + loan, SIZE)
    return (0 if digitwise else advance), out


def paired_states(length, source_index, delta, digitwise):
    """Count all ordered blocks differing only at the given input digit."""
    states = {(0, 0, 0): 1}
    for place in range(length):
        later = Counter()
        for (loan_a, loan_b, mask), paths in states.items():
            first = [transfer(value, loan_a, place, delta, digitwise) for value in range(SIZE)]
            second = [transfer(value, loan_b, place, delta, digitwise) for value in range(SIZE)]
            offsets = (product(range(SIZE), repeat=2) if place == source_index else
                       ((value, value) for value in range(SIZE)))
            for value_a, value_b in offsets:
                if place == source_index and value_a == value_b:
                    continue
                new_a, out_a = first[value_a]
                new_b, out_b = second[value_b]
                later[new_a, new_b, mask | ((out_a != out_b) << place)] += paths
        states = later
    counts = Counter()
    for (_, _, footprint), weight in states.items():
        counts[footprint] += weight
    return counts


def threshold_count(length, source, target, delta, digitwise):
    population = SIZE ** length * (SIZE - 1)
    if source == target:
        return population
    if target < source or digitwise:
        return 0
    boundary = (-delta) % (SIZE ** target)
    half = SIZE ** source
    band = half * SIZE
    pairs = 0
    for high in range(SIZE ** (target - source - 1)):
        for low in range(half):
            # For fixed other lower digits, count values of d with high*band + d*half + low < boundary.
            below = min(SIZE, max(0, -((high * band + low - boundary) // half)))
            pairs += 2 * below * (SIZE - below)
    return pairs * SIZE ** (length - target)


def packed_support():
    result = []
    source = ADAPTERS["W279"]
    for length in range(1, 5):
        for mode, delta in (("subtract", -111), ("add", 111), ("digitwise", -111)):
            digitwise = mode == "digitwise"
            for origin in range(length):
                counts = paired_states(length, origin, delta, digitwise)
                assert sum(counts.values()) == SIZE ** length * (SIZE - 1)
                assert all(mask & (1 << origin) for mask in counts)
                for target in range(length):
                    measured = sum(count for mask, count in counts.items() if mask & (1 << target))
                    assert measured == threshold_count(length, origin, target, delta, digitwise)
                result.append({"actual_length": length, "mode": mode, "input_significance": origin,
                               "footprint_mask_lsb_first": dict(sorted(counts.items()))})
            # Two independent finite routes and both actual arithmetic implementations on carry boundaries.
            modulus = SIZE ** length
            values = [0, 1, 27, 28, 54, 55, 81, 82, 83, 110, 111, 112,
                      modulus + 109, modulus + 110, modulus - 112, modulus - 111, modulus - 1]
            for value, endian in product(set(n % modulus for n in values), ("big", "little")):
                digits = source.trial.unpack(value, length, endian)
                expected = block_trace(digits, endian, delta, digitwise)
                actual = source.trial.transform(digits, endian, mode, 1 if delta > 0 else -1)
                assert actual == source.replay.column_shift(digits, endian, delta, not digitwise) == expected
    return result


def same_block_compensations():
    receipts = []
    for arm in ("W279", "W279-row"):
        chart, panels = next(fixtures(arm))
        p = panels[0]
        for setting in menu(arm):
            width, endian, mode = setting
            if mode == "digitwise":
                continue
            raw, _, trace = fixture_raw(arm, p[0], setting, chart, *p[1:])
            if mode == "subtract":
                variants = ((28, 1), (27, 1), (28, 2), (27, 2))
            else:
                variants = ((54, 81), (55, 81), (54, 80), (55, 80))
            for start, end in blocks(arm, p[0], width):
                if start < 1 or end - start != width or end >= len(raw) - SIZE:
                    continue
                inputs = []
                texts = []
                for lower in variants:
                    digits = list(lower) + [7, 8][:width - 2]
                    if endian == "big":
                        digits.reverse()
                    changed = raw[:start + 1] + [chart[d] for d in digits] + raw[end + 1:]
                    if not admissible(changed, chart, arm):
                        break
                    expected = trace.decode(changed)
                    assert decode(arm, p[0], setting, chart, changed) == expected
                    assert encode(arm, p[0], setting, chart, expected, raw[0]) == changed
                    physical_check(changed, p[0])
                    inputs.append(changed)
                    texts.append(expected)
                if len(inputs) != 4:
                    continue
                effects = [changed_positions(texts[0], text) for text in texts[1:]]
                low = start if endian == "little" else end - 1
                assert low in effects[0] and len(effects[0]) >= 2
                assert effects[2] == [low]
                assert all(start <= pos < end for positions in effects for pos in positions)
                receipts.append({"arm": arm, "setting": setting, "output_block": [start, end],
                                 "low_order_input_pairs": variants, "changed_output_positions": effects})
                break
            else:
                raise AssertionError(("no same-block compensation witness", arm, setting))
    return receipts


def full_width_propagation():
    report = []
    for arm in ("W279", "W279-row"):
        chart, panels = next(fixtures(arm))
        g, frame, text, cover = panels[0]
        for setting in (s for s in menu(arm) if s[0] == 4):
            width, endian, mode = setting
            old = (54, 81, 82, 7) if mode == "add" else (27, 1, 0, 7)
            new = (old[0] + 1, *old[1:])
            raw, _, trace = fixture_raw(arm, g, setting, chart, frame, text, cover)
            for a, b in blocks(arm, g, width):
                if a < 1 or b - a != width or b >= len(raw) - SIZE:
                    continue
                candidates = [list(digits) if endian == "little" else list(reversed(digits))
                              for digits in (old, new)]
                raws = [raw[:a + 1] + [chart[x] for x in digits] + raw[b + 1:] for digits in candidates]
                if not all(admissible(value, chart, arm) for value in raws):
                    continue
                outputs = [trace.decode(value) for value in raws]
                for values, expected in zip(raws, outputs):
                    assert decode(arm, g, setting, chart, values) == expected
                    assert encode(arm, g, setting, chart, expected, frame) == values
                    physical_check(values, g)
                sites = changed_positions(*outputs)
                assert len(sites) == (1 if mode == "digitwise" else 4)
                assert all(a <= t < b for t in sites)
                report.append({"arm": arm, "setting": setting, "block": [a, b],
                               "low_first_before_after": [old, new], "changed_text_positions": sites})
                break
            else:
                raise AssertionError(("full width case lacks an admitted site", arm, setting))
    return report


def main():
    start = time.monotonic()
    report = {"W004": keyword_periods(), "W170": frame_certificates(), "W222": swap_support(),
              "W279_paired_carry_states": packed_support(), "W279_same_block_compensation": same_block_compensations()}
    report["W279_full_width_propagation"] = full_width_propagation()
    report["runtime_seconds"] = time.monotonic() - start
    print(write_json(OUTPUT / "finite_certificate.json", report), flush=True)
    print("Elapsed seconds:", report["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
