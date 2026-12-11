"""Exhaust forward chart and no-double compatibility on two fixed public books."""

import argparse
import json
import random
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from trial import (
    ALPHABET, INDICATOR, MENU, NOTE, RAW_PAYLOAD, RESULTS, SEED, clock, coeff,
    doubles, pin, protocol_hash, scalar, utc, write_json,
)
from gate import EDITIONS, halves
from physical import FORWARD, INVERSE


def clocks_for(tags):
    return {setting.label: [coeff(setting, j) for j in clock(setting, tags)] for setting in MENU}


def orbit_conflicts(schedules):
    """Rank pairs which encrypt to the same glyph under two successive phases."""
    transitions = set()
    for keys in schedules:
        transitions.update(zip(keys, keys[1:]))
    contrary = {}
    for left, right in transitions:
        pairs = []
        for plain in range(83):
            image = FORWARD[left][plain]
            other = INVERSE[right][image]
            if other < 83:
                pairs.append((plain, other))
        contrary[left, right] = pairs
    return contrary


def set_bit(bitmap, index):
    bitmap[index // 8] |= 1 << (index % 8)


def mark_source(text, needed_pairs):
    """Store masks indexed by source offset, including overlapping bigrams."""
    n_bytes = (len(text) + 7) // 8
    one = [bytearray(n_bytes) for _ in range(83)]
    two = {}
    for i, plain in enumerate(text):
        set_bit(one[plain], i)
        if i:
            pair = text[i - 1], plain
            if pair in needed_pairs:
                if pair not in two:
                    two[pair] = bytearray(n_bytes)
                set_bit(two[pair], i - 1)
    return ([int.from_bytes(bitmap, "little") for bitmap in one],
            {pair: int.from_bytes(bitmap, "little") for pair, bitmap in two.items()})


def failure_masks(text, schedules):
    keys = {key for sequence in schedules for key in sequence}
    conflicts = orbit_conflicts(schedules)
    needed = {pair for pairs in conflicts.values() for pair in pairs}
    one, two = mark_source(text, needed)
    chart, leader, pair_masks = {}, {}, {}
    for key in keys:
        invalid = 0
        for rank, image in enumerate(FORWARD[key][:83]):
            if image >= 83:
                invalid |= one[rank]
        chart[key] = invalid
        start_rank = INVERSE[key][INDICATOR]
        leader[key] = one[start_rank] if start_rank < 83 else 0
    for transition, pairs in conflicts.items():
        bad = 0
        for pair in pairs:
            bad |= two.get(pair, 0)
        pair_masks[transition] = bad
    return chart, leader, pair_masks


def exact_masks(length, keys, masks):
    chart, leader, pair_masks = masks
    total = length - len(keys) + 1
    domain = (1 << total) - 1
    chart_ok, doubles_ok = domain, domain & ~leader[keys[0]]
    for j, key in enumerate(keys):
        chart_ok &= ~(chart[key] >> j)
        if j:
            doubles_ok &= ~(pair_masks[keys[j - 1], key] >> (j - 1))
        if chart_ok == doubles_ok == 0:
            break
    return chart_ok, doubles_ok


def scalar_window(text, start, keys):
    wire = [INDICATOR] + [scalar(p, *key) for p, key in zip(text[start:start + len(keys)], keys)]
    return all(glyph < 83 for glyph in wire), not doubles(wire)


def confirm_mask(text, keys, bitmaps, start):
    actual = scalar_window(text, start, keys)
    assert actual == tuple(bool((bitmap >> start) & 1) for bitmap in bitmaps)


def small_control():
    sentence = "AA ZZ, THE RIVER SWELLS. KALEVA, KALEVA. VESI ON KORKEALLA. ÄÄ ÖÖ. "
    text = bytes(ALPHABET.index(letter) for letter in sentence + ALPHABET + sentence)
    tags = [0] * 7 + [1] * 9 + [2] * 19 + [3] * 8
    schedules = clocks_for(tags)
    masks = failure_masks(text, list(schedules.values()))
    checks = 0
    for keys in schedules.values():
        bitmaps = exact_masks(len(text), keys, masks)
        for start in range(len(text) - len(keys) + 1):
            confirm_mask(text, keys, bitmaps, start)
            checks += 1
    return checks


def raw_pairs(widths):
    tags = []
    for pair, (upper, lower) in enumerate(zip(widths[::2], widths[1::2])):
        count, leftover = divmod(upper + lower, 3)
        assert not leftover
        tags.extend([pair] * count)
    return tags


def note_pin():
    note = NOTE.read_bytes()
    protocol = note.split("### Follow-up E —".encode(), 1)[1].split(
        b"### Follow-up E outcome", 1
    )[0]
    return sha256(protocol).hexdigest()


def popcount(value):
    return bin(value).count("1")


def run():
    start = utc()
    timer = perf_counter()
    frozen = note_pin()
    control_count = small_control()
    original = json.loads((RESULTS / "trial.json").read_bytes())
    assert original["protocol_sha256"] == protocol_hash()
    settings = {}
    for panel in original["panels"]:
        tags = raw_pairs(panel["native_row_lengths"])
        assert len(tags) == panel["payload_length"] + RAW_PAYLOAD
        settings[panel["name"]] = clocks_for(tags)
    schedules = [keys for model in settings.values() for keys in model.values()]
    repeat_invariants = {}
    for setting in MENU:
        transitions = {(left, right) for model in settings.values()
                       for left, right in zip(model[setting.label], model[setting.label][1:])}
        repeat_invariants[setting.label] = "".join(
            ALPHABET[rank] for rank in range(29)
            if all(FORWARD[left][rank] == FORWARD[right][rank] for left, right in transitions)
        )
    rng = random.Random(SEED)
    records = []
    for language in ("EN", "FI"):
        for half, text in enumerate(halves(language), 1):
            masks = failure_masks(text, schedules)
            runs = []
            for name, models in settings.items():
                for setting, keys in models.items():
                    masks_here = exact_masks(len(text), keys, masks)
                    chart, no_doubles = masks_here
                    both = chart & no_doubles
                    starts = len(text) - len(keys) + 1
                    positions = {i for i in (0, starts - 1, 7, 8, 63, 64) if i < starts}
                    positions.update(rng.sample(range(starts), 16))
                    if both:
                        first = (both & -both).bit_length() - 1
                        assert scalar_window(text, first, keys) == (True, True)
                    else:
                        first = None
                    for probe in positions:
                        confirm_mask(text, keys, masks_here, probe)
                    runs.append({
                        "setting": setting,
                        "panel_geometry": name,
                        "payload_length": len(keys),
                        "all_windows": starts,
                        "chart_legal": popcount(chart),
                        "no_doubles": popcount(no_doubles),
                        "both": popcount(both),
                        "first_qualifier": first,
                        "scalar_crosschecks": len(positions) + (first is not None),
                    })
            records.append({
                "language": language, "half": half, "normalized_characters": len(text),
                "normalized_sha256": sha256(text).hexdigest(), "settings": runs,
            })
    assert note_pin() == frozen
    output = {
        "start": start, "end": utc(), "elapsed_seconds": perf_counter() - timer,
        "test_protocol_sha256": frozen,
        "primary_protocol_sha256": protocol_hash(),
        "code": pin(Path(__file__).resolve()),
        "editions": [pin(EDITIONS[lang]) for lang in ("EN", "FI")],
        "small_exhaustive_checks": control_count,
        "always_repeated_doubles": repeat_invariants,
        "halves": records,
    }
    write_json(RESULTS / "source_windows.json", output)
    print(json.dumps({key: output[key] for key in
                      ("start", "end", "elapsed_seconds", "small_exhaustive_checks")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "run"))
    if parser.parse_args().command == "preflight":
        print(json.dumps({"small_exhaustive_checks": small_control()}))
    else:
        run()
