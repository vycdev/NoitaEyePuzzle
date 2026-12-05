"""Generate and check supplied-setting plants and both conditional null arms."""

import math
import random
from collections import Counter

import replay
from routing import ALPHABET, DIGITS, INDICATOR, NAMES, PREFIX, PRIMARY, blocks, rank, sources, transform

PROSE = {
    "EN": (
        "AT DAWN WE WALKED TO THE BRIDGE TO CHECK THE LEVEL OF THE RIVER. "
        "A SMALL BOAT PASSED US WHILE WE WAITED FOR THE RAIN TO STOP. "
        "WHEN THE SUN CAME OUT WE COULD SEE THE TRACK ACROSS THE FIELD."
    ),
    "FI": (
        "LÄHDIMME AAMULLA SILLALLE TARKISTAMAAN JOEN VEDEN KORKEUDEN. "
        "PIENI VENE KULKI OHITSE KUN ODOTIMME SATEEN LOPPUMISTA. "
        "AURINGON NOUSTESSA NÄIMME VASTARANNALLA KAPEAN POLUN."
    ),
}
MASTER_SEED = 20261203321
NULL_COUNT = 39
PROPOSALS = 4096
MAX_SHUFFLES = 10000


def plants():
    assert ALPHABET == replay.LETTERS and len(set(ALPHABET)) == 83
    results = []
    for setting in PRIMARY:
        for language, prose in PROSE.items():
            width_counts = Counter()
            adjacent_doubles = 0
            wrong_direction_matches = 0
            recovered_cells = 0
            for remainder in range(11):
                segment_lengths = (11 + remainder, 19, 25)
                geometry = replay.synthetic_geometry((segment_lengths[0] + setting.start, 19, 25))
                length = sum(segment_lengths)
                row_pairs = [pair for pair, _ in geometry.metadata]
                probe = list("AROUNDSTONE") if setting.retain else []
                text_len = length - len(probe)
                text = prose[remainder:remainder + text_len]
                assert len(text) + len(probe) == length
                prefix = [50] if setting.retain else [50, INDICATOR]
                scatter = replay.Scatter(geometry, setting.policy == "native", not setting.retain, setting.rule)
                decoded = prefix + [ALPHABET.index(letter) for letter in "".join(probe) + text]
                if setting.retain:
                    # Route the three digits written at ciphertext glyph 66 into
                    # the corresponding independent plaintext probe coordinates.
                    for lane, digit in enumerate(DIGITS[INDICATOR]):
                        source = geometry.cells[1][lane]
                        destination = scatter.target_from_source[source]
                        location, = [i for i, trio in enumerate(geometry.cells) if destination in trio]
                        assert 1 <= location <= len(probe)
                        digits = list(DIGITS[decoded[location]])
                        digits[lane] = digit
                        decoded[location] = rank(digits)
                expected = "".join(ALPHABET[value] for value in decoded[setting.start:])
                raw_physical = scatter.encode_ranks(decoded)
                ciphertext = geometry.extract(raw_physical)
                assert ciphertext[1] == INDICATOR and max(ciphertext[1:]) < len(ALPHABET)
                obtained = transform(ciphertext, sources(row_pairs, setting))
                assert obtained == decoded == scatter.decode(raw_physical)
                assert scatter.encode_text(expected, prefix) == raw_physical
                wrong = replay.Scatter(
                    geometry, setting.policy == "native", not setting.retain,
                    "swapped" if setting.rule == "forward" else "forward",
                )
                wrong_direction_matches += wrong.decode(raw_physical) == decoded
                width_counts.update(map(len, blocks(row_pairs, setting)))
                recovered_cells += length
                adjacent_doubles += sum(a == b for a, b in zip(ciphertext[1:], ciphertext[2:]))
            assert set(width_counts) == set(range(1, 12)) and wrong_direction_matches == 0
            results.append({"setting": setting.label, "language": language, "panels": 11,
                            "block_width_counts": dict(sorted(width_counts.items())),
                            "active_cells": recovered_cells, "ciphertext_adjacent_doubles": adjacent_doubles,
                            "wrong_direction_matches": wrong_direction_matches})
    return results


def change_count(source, trial):
    return sum(a != b for name in NAMES for a, b in zip(source[name][1 + PREFIX:], trial[name][1 + PREFIX:]))


def lane_groups(geometries):
    return [(name, lane, indices) for name in NAMES
            for (_, lane), indices in geometries[name].groups(1 + PREFIX).items() if len(indices) >= 2]


def lane_packet(original, groups, seed):
    rng = random.Random(seed)
    values = {name: list(row) for name, row in original.items()}
    accepted = 0
    for _ in range(PROPOSALS):
        name, lane, indices = rng.choice(groups)
        i, j = rng.sample(indices, 2)
        row = values[name]
        left, right = DIGITS[row[i]][lane], DIGITS[row[j]][lane]
        if left == right:
            continue
        delta = (right - left) * (25, 5, 1)[lane]
        x, y = row[i] + delta, row[j] - delta
        if max(x, y) >= len(ALPHABET):
            continue
        assert min(x, y) >= 0
        old_x, old_y = row[i], row[j]
        row[i], row[j] = x, y
        if any(row[k] == row[k + 1] for k in (i - 1, i, j - 1, j) if k + 1 < len(row)):
            row[i], row[j] = old_x, old_y
        else:
            accepted += 1
    return values, {"accepted_swaps": accepted}


def glyph_packet(original, seed):
    rng = random.Random(seed)
    values = {}
    attempts = []
    for name in NAMES:
        row = original[name]
        anchor = row[PREFIX]
        tail = list(row[1 + PREFIX:])
        for trial in range(1, MAX_SHUFFLES + 1):
            rng.shuffle(tail)
            if anchor != tail[0] and all(a != b for a, b in zip(tail, tail[1:])):
                values[name] = list(row[:1 + PREFIX]) + tail
                attempts.append(trial)
                break
        else:
            raise RuntimeError(f"Whole-glyph shuffle capped for {name} at seed {seed}")
    return values, {"body_shuffle_attempts": attempts}


def verify_packet(original, trial, geometries, physicals, family):
    assert set(original) == set(trial) == set(NAMES)
    physical_trial = {}
    for name in NAMES:
        reference, result = original[name], trial[name]
        assert len(result) == len(reference)
        assert tuple(result[:1 + PREFIX]) == tuple(reference[:1 + PREFIX])
        assert all(0 <= glyph < 83 for glyph in result[1:])
        assert all(a != b for a, b in zip(result[1:], result[2:]))
        geometry = geometries[name]
        physical_trial[name] = geometry.lay_out(result)
        assert geometry.extract(physical_trial[name]) == result
        if family == "lane":
            assert geometry.inventories(physical_trial[name]) == geometry.inventories(physicals[name])
        else:
            assert Counter(result[1:]) == Counter(reference[1:])
    changed = change_count(original, trial)
    mutable = sum(len(row) - 1 - PREFIX for row in original.values())
    floor = math.ceil(mutable / 4)
    return physical_trial, {"changed_cells": changed, "mutable_cells": mutable,
                            "floor_cells": floor, "at_or_above_floor": changed >= floor}
