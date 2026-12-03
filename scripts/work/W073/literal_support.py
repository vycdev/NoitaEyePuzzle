"""Certify rank shortages under a supplied literal shift sequence."""

import hashlib
import json
import time
from itertools import islice

import encode
from cursors import SETTINGS, cursor_ranks, forward_word_clock
from envelope import PROFILES, groups
from framing import FRAMES
from replay_copies import MESSAGES, reconstruct
from screen import ALPHABET, CSV_PATH, MENU, MODULUS, NOTE, PLANTS, RESULT, read_bodies, shifts, write_json

PROFILES_CHECKED = ("with_digits", "with_available_lowercase", "all")


def schedule_rows(lengths, words, mode, skip, carry, reference):
    offset = 0
    result = {}
    independent = None
    for name, length in lengths.items():
        length -= int(skip)
        if reference:
            if independent is None or not carry:
                if mode == "restart_in_block":
                    independent = encode.shifts(words)
                else:
                    independent = map(ALPHABET.index, forward_word_clock(words, mode))
            result[name] = list(islice(independent, length))
        else:
            clock = shifts(words, length, offset) if mode == "restart_in_block" else (
                cursor_ranks(words, length, offset, mode)
            )
            result[name] = list(clock)
            if carry:
                offset += length
    return result


def shift_supports(glyphs, row, vocabulary):
    assert len(glyphs) == len(row)
    supports = {shift: 0 for shift in vocabulary}
    for glyph, shift in zip(glyphs, row):
        supports[shift] |= 1 << glyph
    return supports


def intersections(masks, full):
    result = [full]
    for mask in masks:
        result += [previous & mask for previous in result]
    return result


def cardinality(mask):
    return bin(mask).count("1")


def inventory_intersections(allowed, vocabulary, modulus):
    by_shift = [sum(1 << ((rank + shift) % modulus) for rank in allowed) for shift in vocabulary]
    return intersections(by_shift, (1 << modulus) - 1)


def certificate(supports, rank_masks, vocabulary, modulus):
    glyph_intersections = intersections((supports[shift] for shift in vocabulary), (1 << modulus) - 1)
    largest = 0
    selected = 0
    for subset, (glyphs, ranks) in enumerate(zip(glyph_intersections, rank_masks)):
        if subset:
            surplus = cardinality(glyphs) - cardinality(ranks)
            if surplus > largest:
                largest, selected = surplus, subset
    return largest, selected, glyph_intersections[selected], rank_masks[selected]


def superset_totals(profiles, width):
    values = [0] * (1 << width)
    for mask in profiles:
        values[mask] += 1
    for index in range(width):
        bit = 1 << index
        for mask in range(1 << width):
            if mask & bit == 0:
                values[mask] += values[mask | bit]
    return values


def observed_profiles(packet, clock, vocabulary):
    indices = {shift: i for i, shift in enumerate(vocabulary)}
    masks = {}
    for row, shifts_here in zip(packet, clock):
        for glyph, shift in zip(row, shifts_here):
            masks[glyph] = masks.get(glyph, 0) | 2 ** indices[shift]
    return masks


def permissible_profiles(allowed, vocabulary, modulus):
    return {
        rank: sum(2 ** index for index, shift in enumerate(vocabulary)
                  if (rank - shift) % modulus in allowed)
        for rank in range(modulus)
    }


def replay_certificate(observed, permitted, selected, vocabulary, modulus, expected,
                       observed_mask, permitted_mask):
    observed_totals = superset_totals(observed.values(), len(vocabulary))
    permitted_totals = superset_totals(permitted.values(), len(vocabulary))
    difference = [a - b for a, b in zip(observed_totals, permitted_totals)]
    assert max(0, max(difference)) == expected
    if expected:
        glyphs = {glyph for glyph, signature in observed.items() if signature & selected == selected}
        ranks = {rank for rank in range(modulus) if permitted[rank] & selected == selected}
        assert sum(2 ** glyph for glyph in glyphs) == observed_mask
        assert sum(2 ** rank for rank in ranks) == permitted_mask
        assert len(glyphs) - len(ranks) == expected


def make_catalog():
    settings = [("restart_in_block", name, words) for name, words in MENU.items()]
    settings += [(mode, name, words) for mode, name, words, _ in SETTINGS]
    return settings


def controls(settings):
    tiny = [
        ({0, 1}, {0: 0b11, 1: 0b11}, 1),
        ({0}, {0: 0b01, 1: 0b01}, 1),
        ({0, 1}, {0: 0b11, 1: 0b110}, 0),
    ]
    for inventory, supplied, expected in tiny:
        masks = inventory_intersections(inventory, (0, 1), 7)
        deficit, _, _, _ = certificate(supplied, masks, (0, 1), 7)
        assert deficit == expected
    repeats = 0
    for mode, _, words in settings:
        for profile in PROFILES_CHECKED:
            allowed = {ALPHABET.index(letter) for letter in PROFILES[profile]}
            tail = PROFILES[profile]
            texts = dict(zip(("A", "B", "C"), (2 * PLANTS[0] + tail, 3 * PLANTS[1] + tail, tail * 4)))
            lengths = {name: len(row) for name, row in texts.items()}
            for skip, carry in FRAMES.values():
                framed_lengths = {name: length + int(skip) for name, length in lengths.items()}
                actual = schedule_rows(framed_lengths, words, mode, skip, carry, False)
                expected = schedule_rows(framed_lengths, words, mode, skip, carry, True)
                assert actual == expected
                vocabulary = sorted(set().union(*actual.values()))
                rank_masks = inventory_intersections(allowed, vocabulary, MODULUS)
                for relabel in (False, True):
                    supports = {shift: 0 for shift in vocabulary}
                    for name, row in texts.items():
                        glyphs = [(ALPHABET.index(char) + shift) % MODULUS
                                  for char, shift in zip(row, expected[name])]
                        if relabel:
                            glyphs = [(7 * rank + 29) % MODULUS for rank in glyphs]
                        body_support = shift_supports(glyphs, actual[name], vocabulary)
                        for shift, labels in body_support.items():
                            supports[shift] |= labels
                    result = certificate(supports, rank_masks, vocabulary, MODULUS)
                    assert result[0] == 0
                    repeats += 1
    return {"tiny_cases": len(tiny), "positive_packets": repeats}


def scope_supports(observations, names, vocabulary):
    merged = dict.fromkeys(vocabulary, 0)
    for name in names:
        for shift in vocabulary:
            merged[shift] |= observations[name][shift]
    return merged


def analyze_settings(bodies, physical, settings):
    output = {}
    lengths = {name: len(row) for name, row in bodies.items()}
    for frame, (skip, carry) in FRAMES.items():
        for mode, setting, words in settings:
            key = f"{frame}/{mode}/{setting}"
            enumerated = schedule_rows(lengths, words, mode, skip, carry, False)
            streamed = schedule_rows(lengths, words, mode, skip, carry, True)
            assert enumerated == streamed
            vocabulary = sorted(set().union(*enumerated.values()))
            observed = {name: shift_supports(row[int(skip):], enumerated[name], vocabulary)
                        for name, row in bodies.items()}
            output[key] = {}
            for profile in PROFILES_CHECKED:
                allowed = {ALPHABET.index(letter) for letter in PROFILES[profile]}
                rank_masks = inventory_intersections(allowed, vocabulary, MODULUS)
                permitted = permissible_profiles(allowed, vocabulary, MODULUS)
                output[key][profile] = {}
                for group in groups(bodies):
                    supports = scope_supports(observed, group, vocabulary)
                    result = certificate(supports, rank_masks, vocabulary, MODULUS)
                    largest, selected, glyphs, ranks = result
                    membership = observed_profiles(
                        [physical[name][int(skip):] for name in group],
                        [streamed[name] for name in group],
                        vocabulary,
                    )
                    replay_certificate(membership, permitted, selected, vocabulary, MODULUS,
                                       largest, glyphs, ranks)
                    entry = {"deficit": largest}
                    if largest > 0:
                        entry.update({
                            "shifts": [shift for i, shift in enumerate(vocabulary) if selected & 1 << i],
                            "glyph_mask_hex": hex(glyphs),
                            "rank_mask_hex": hex(ranks),
                        })
                    output[key][profile]["+".join(group)] = entry
    return output


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 7 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    settings = make_catalog()
    planted = controls(settings)
    _, bodies, _ = read_bodies(CSV_PATH.read_bytes())
    physical = reconstruct()
    assert tuple(physical.values()) == tuple(bodies.values())
    physical = dict(zip(bodies, physical.values()))
    cases = analyze_settings(bodies, physical, settings)
    summary = {}
    for profile in PROFILES_CHECKED:
        summary[profile] = {}
        for width in (1, 2, 9):
            per_setting = [
                sum(group.count("+") == width - 1 and entry["deficit"] > 0
                    for group, entry in results[profile].items())
                for results in cases.values()
            ]
            summary[profile][width] = {"min_rejected": min(per_setting), "max_rejected": max(per_setting),
                                       "total_rejected": sum(per_setting)}
    receipt = {
        "command": "python3 -B scripts/work/W073/literal_support.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "messages_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "controls": planted,
        "settings": len(cases),
        "summary": summary,
        "cases": cases,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "literal_support.json", receipt)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
