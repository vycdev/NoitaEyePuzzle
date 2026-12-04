"""Certify unavoidable out-of-palette cells without searching title orders."""

import json
import re
import time
from collections import Counter
from math import gcd
from string import ascii_lowercase, ascii_uppercase, digits

from work.W304 import replay, trial

RESULT = trial.ROOT / "results/work/W304/palette_bound.json"
STAGES, SIZE = trial.PERIOD, trial.MODULUS
ALL_SHIFTS = (1 << SIZE) - 1
PALETTES = {
    "main": trial.PALETTE,
    "expanded": trial.PALETTE + "".join(
        char for char in digits + ascii_lowercase + "()" if char in trial.ALPHABET
    ),
}


def possible_shifts(alphabet, palette):
    """A ciphertext A–Z may sit anywhere in the first 26 ring positions."""
    allowed = {i for i, char in enumerate(alphabet) if char in palette}
    assert set(range(26)) <= allowed
    return [
        sum(1 << step for step in range(SIZE)
            if any((position - step) % SIZE in allowed for position in positions))
        for positions in [range(26)] * 26 + [(i,) for i in range(26, SIZE)]
    ]


def rotate_oracle(alphabet, palette):
    """Take a union of emissions from explicitly rotated representatives."""
    alphabet_indices = {char: i for i, char in enumerate(alphabet)}
    by_rotation = [set() for _ in alphabet]
    for rotation in range(26):
        ring = ascii_uppercase[rotation:] + ascii_uppercase[:rotation] + alphabet[26:]
        sources = [i for i, char in enumerate(ring) if char in palette]
        for step in range(SIZE):
            moved_ring = ring[step:] + ring[:step]
            for index in sources:
                by_rotation[alphabet_indices[moved_ring[index]]].add(step)
    return by_rotation


def intervals(length, phase):
    stops = [0, *range(STAGES - phase, length, STAGES), length]
    return zip(stops, stops[1:])


def mask_bounds(stream, masks, phase):
    shift_masks = [masks[glyph] for glyph in stream]
    forced = sum(
        min(sum(not (bits & (1 << step)) for bits in shift_masks[start:stop])
            for step in range(SIZE))
        for start, stop in intervals(len(stream), phase)
    )
    longest = 0
    for start in range(len(stream)):
        possible = ALL_SHIFTS
        for end in range(start, len(stream)):
            if (end + phase) % STAGES == 0:
                possible = ALL_SHIFTS
            possible &= shift_masks[end]
            if not possible:
                break
            longest = max(longest, end - start + 1)
    return forced, longest


def oracle_bounds(stream, allowed, phase):
    """Count allowed cells per lap and track feasible suffixes by shift."""
    laps = {}
    for clock, glyph in enumerate(stream, phase):
        laps.setdefault(clock // STAGES, []).append(allowed[glyph])
    forced, longest, boundary_run = 0, 0, 0
    for cells in laps.values():
        hits = Counter(step for cell in cells for step in cell)
        forced += len(cells) - max(hits.values(), default=0)
        endings = [boundary_run] * SIZE
        for cell in cells:
            endings = [count + 1 if step in cell else 0 for step, count in enumerate(endings)]
            longest = max(longest, max(endings))
        boundary_run = max(endings)
    return forced, longest


def check_bounds(stream, masks, allowed, phase):
    observed = mask_bounds(stream, masks, phase)
    assert observed == oracle_bounds(stream, allowed, phase)
    return observed


def plant_stream(text, phase, varied, alphabet):
    """Physical step with changing letter permutations, outside the title set."""
    base_rank = {char: i for i, char in enumerate(alphabet)}
    multipliers = [factor for factor in range(1, 26) if gcd(factor, 26) == 1]
    output = []
    for offset, char in enumerate(text):
        lap = (offset + phase) // STAGES
        factor = multipliers[(offset + phase) % len(multipliers)]
        front = "".join(ascii_uppercase[(factor * i + offset) % 26] for i in range(26))
        ring = front + alphabet[26:]
        step = (7 + lap * (lap + 11)) % SIZE if varied else 5
        output.append(base_rank[(ring[step:] + ring[:step])[ring.index(char)]])
    return output


def plant_checks(alphabet, palette, masks, allowed):
    texts = [trial.PLANT_PASSAGES[0][:112], trial.PLANT_PASSAGES[8][:120]]
    if palette == PALETTES["expanded"]:
        texts = [text + " (10 am)" for text in texts]
    checked = 0
    for text in texts:
        assert set(text) <= set(palette)
        for phase in range(STAGES):
            for varied in (False, True):
                plant = plant_stream(text, phase, varied, alphabet)
                assert check_bounds(plant, masks, allowed, phase) == (0, len(text))
                checked += 1
    return checked


def main():
    start = time.perf_counter()
    initial = json.loads(trial.RESULT.read_text(encoding="utf-8"))
    _, alphabet, _ = replay.source_rings(trial.SOURCE)
    assert alphabet == initial["alphabet"]
    physical = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    chart = sorted({glyph for name in trial.NAMES for glyph in physical[name][1:]})
    assert chart == initial["chart"]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    results = {}
    for label, palette in PALETTES.items():
        masks = possible_shifts(alphabet, palette)
        allowed = rotate_oracle(alphabet, palette)
        assert masks == [sum(1 << step for step in shifts) for shifts in allowed]
        plants = plant_checks(alphabet, palette, masks, allowed)
        eye = {}
        checking_palette = re.compile(f"[{re.escape(palette)}]+")
        for name in trial.NAMES:
            assert physical[name][1] == 66
            eye[name] = {}
            for framing, start_cell in (("data", 1), ("indicator", 2)):
                stream = [ranks[glyph] for glyph in physical[name][start_cell:]]
                phase_grid = [check_bounds(stream, masks, allowed, phase) for phase in range(STAGES)]
                eye[name][framing] = {
                    "payload_length": len(stream),
                    "forced_over_phases": min(forced for forced, _ in phase_grid),
                    "longest_over_phases": max(longest for _, longest in phase_grid),
                    "per_phase_forced_and_longest": phase_grid,
                }

        checks = 0
        for setting in trial.MENU:
            framing = "indicator" if setting.indicator else "data"
            for name, text in zip(trial.NAMES, initial["fixed_eye"][setting.label]["texts"]):
                bound = eye[name][framing]
                forced, longest = bound["per_phase_forced_and_longest"][0]
                literal_outside = sum(char not in palette for char in text)
                literal_longest = max(map(len, checking_palette.findall(text)), default=0)
                assert len(text) == bound["payload_length"]
                assert literal_outside >= forced and literal_longest <= longest
                checks += 1

        results[label] = {
            "palette": palette, "synthetic_positives": plants,
            "cell_shift_memberships_independently_replayed": SIZE ** 2,
            "fixed_body_bounds_checked": checks, "eye": eye,
        }

    receipt = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.palette_bound",
        "alphabets": results, "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for label, findings in results.items():
        print(label, len(findings["palette"]), "positive controls", findings["synthetic_positives"])
        for name, framings in findings["eye"].items():
            print(name, [(item["forced_over_phases"], item["longest_over_phases"])
                         for item in framings.values()])
    print("seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
