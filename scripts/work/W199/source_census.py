"""Count contiguous source windows satisfying the two literal wire conditions."""

import signal
from array import array
from collections import defaultdict
from dataclasses import replace
from itertools import product
from time import perf_counter

import affine
import equations
from trial import MENU, SHORT_NAMES, body_doubles, digest, now, write_json
from gate import EDITIONS, halves


FIELD = affine.FIELD
INDICATOR = affine.INDICATOR


def forward_table(setting):
    pair_values = [
        equations.emit_pair(pair, setting.matrix, setting.vector, setting.swapped)
        for pair in product(range(FIELD), repeat=2)
    ]
    return tuple(bytes(pair[i] for pair in pair_values) for i in (0, 1))


def encoded_pairs(source, table):
    indexes = [FIELD * a + b for a, b in zip(source, source[1:])]
    return tuple(bytes(coordinates[index] for index in indexes) for coordinates in table)


def next_bad(flags):
    end = len(flags)
    nearest = array("I", [end + 4]) * (end + 2)
    for i in range(end - 1, -1, -1):
        nearest[i] = i if flags[i] else nearest[i + 2]
    return nearest


def next_collision_index(source, setting):
    first, second = encoded_pairs(source, forward_table(setting))
    within = next_bad(bytes(left == right for left, right in zip(first, second)))
    bridge = next_bad(bytes(left == right for left, right in zip(second, first[2:])))
    tail = bytes(wire == (rank + setting.vector[0]) % FIELD for wire, rank in zip(second, source[2:]))
    return first, within, bridge, tail


def next_collision_count(index, source_size, phase, payload_size):
    first, within, bridge, tail = index
    pair_count, residual = divmod(payload_size, 2)
    no_double = bytearray(source_size - payload_size + 1)
    joint = bytearray(len(no_double))
    two_pairs = 2 * pair_count
    for start in range(len(no_double)):
        if within[start] < start + two_pairs or bridge[start] < start + two_pairs - 2:
            continue
        if residual and tail[start + payload_size - 3]:
            continue
        if phase and first[start] == INDICATOR:
            continue
        no_double[start] = 1
        joint[start] = phase or first[start] == INDICATOR
    return no_double, joint


def flags_as_integer(flags):
    # One byte per start lets shifted bits represent shifts of source positions.
    return int.from_bytes(bytes(flags), "little")


def prefix_collision_masks(flags, max_count):
    mask = flags_as_integer(flags)
    prefixes = [0]
    for count in range(max_count):
        prefixes.append(prefixes[-1] | (mask >> (16 * count)))
    return prefixes


def shift_mask_index(source, setting, max_pairs):
    a, b, c, d = setting.matrix
    u, v = setting.vector
    if setting.swapped:
        a, b, c, d = b, a, d, c
    first = bytes((a * x + b * y + u) % FIELD for x, y in zip(source, source[1:]))
    second = bytes((c * x + d * y + v) % FIELD for x, y in zip(source, source[1:]))
    within = prefix_collision_masks((x == y for x, y in zip(first, second)), max_pairs)
    bridges = prefix_collision_masks((x == y for x, y in zip(second, first[2:])), max_pairs)
    tail = flags_as_integer(
        y == (x + u) % FIELD for y, x in zip(second, source[2:])
    )
    leads = flags_as_integer(x == INDICATOR for x in first)
    return within, bridges, tail, leads


def shift_mask_count(index, source_size, phase, payload_size):
    within, bridges, tail, leads = index
    pair_count, residual = divmod(payload_size, 2)
    disallowed = within[pair_count] | bridges[pair_count - 1]
    if residual:
        disallowed |= tail >> (8 * (payload_size - 3))
    start_count = source_size - payload_size + 1
    possible = flags_as_integer([1] * start_count)
    if phase:
        disallowed |= leads
    no_double = possible & ~disallowed
    joint = no_double if phase else (no_double & leads)
    return no_double.to_bytes(start_count, "little"), joint.to_bytes(start_count, "little")


def start_summary(valid):
    marker = b"\x01"
    return {"count": valid.count(marker), "first": valid.find(marker), "last": valid.rfind(marker)}


def direct_starts(source, setting, payload_size):
    qualified = bytearray()
    joint = bytearray()
    for start in range(len(source) - payload_size + 1):
        output = equations.encode(source[start:start + payload_size], setting)
        no_double = not body_doubles(output)
        qualified.append(no_double)
        joint.append(no_double and output[0] == INDICATOR)
    return qualified, joint


def tiny_controls():
    total_windows = 0
    expected_cases = (
        ((1, 2, 3, 4, 5), (True, True)),
        ((1, 1, 3, 4, 5), (False, False)),
        ((1, 2, 2, 4, 5), (False, False)),
        ((INDICATOR, 2, 3, 4, 5), (True, False)),
        ((1, 2, 3, 4, 4), (False, False)),
    )
    for setting in MENU:
        source = []
        for payload, no_double in expected_cases:
            wire = ((INDICATOR,) if setting.phase else ()) + payload
            assert (not body_doubles(wire)) == no_double[setting.phase]
            local = affine.decode(wire, setting)
            assert equations.encode(local, setting) == wire
            source.extend(local)
        source.extend(range(FIELD))
        primary = next_collision_index(source, setting)
        independent = shift_mask_index(source, setting, 5)
        for width in (4, 5, 6, 7, 9, 10):
            expected = direct_starts(source, setting, width)
            assert next_collision_count(primary, len(source), setting.phase, width) == expected
            assert shift_mask_count(independent, len(source), setting.phase, width) == expected
            total_windows += len(source) - width + 1
    return total_windows


def sample_replay(source, setting, width, flags, joint_flags):
    summaries = tuple(start_summary(array) for array in (flags, joint_flags))
    starts = set()
    for index, info in enumerate(summaries):
        if info["count"] == 0:
            continue
        for start in (info["first"], info["last"]):
            output = equations.encode(source[start:start + width], setting)
            assert len(output) == width + setting.phase and not body_doubles(output)
            assert int(output[0] == INDICATOR) == joint_flags[start]
            assert not index or output[0] == INDICATOR
            starts.add(start)
    return summaries, len(starts)


def cell_counts(source):
    rows = {}
    settings_by_pair = defaultdict(list)
    for setting in MENU:
        settings_by_pair[setting.transform[:3]].append(setting)
    for settings in settings_by_pair.values():
        base = replace(settings[0], phase=0)
        primary = next_collision_index(source, base)
        alternate = shift_mask_index(source, base, max(affine.LENGTHS) // 2)
        cached = {}
        for setting in settings:
            if setting.phase not in cached:
                body_rows = []
                for name, length in zip(SHORT_NAMES, affine.LENGTHS):
                    width = length - setting.phase
                    found = next_collision_count(primary, len(source), setting.phase, width)
                    checked = shift_mask_count(alternate, len(source), setting.phase, width)
                    assert found == checked, (setting.label, width)
                    (clean, joint), examples = sample_replay(source, setting, width, *checked)
                    body_rows.append({
                        "body": name, "source_length": width, "windows": len(found[0]),
                        "no_doubles": clean, "both_conditions": joint, "sample_replays": examples,
                    })
                cached[setting.phase] = body_rows
            rows[setting.label] = cached[setting.phase]
    return rows


def main():
    signal.alarm(360)
    started = now()
    timer = perf_counter()
    toy_windows = tiny_controls()
    trials = []
    for language in ("EN", "FI"):
        for half, ranks in enumerate(halves(language), start=1):
            for projection in ("normalized", "letters_only"):
                source = ranks if projection == "normalized" else bytes(x for x in ranks if x < 29)
                trials.append({
                    "language": language, "half": half, "projection": projection,
                    "source_characters": len(source), "settings": cell_counts(source),
                })
                print(language, half, projection, len(source), flush=True)
    record = {
        "started_utc": started,
        "finished_utc": now(),
        "seconds": perf_counter() - timer,
        "tiny_windows_checked_by_three_routes": toy_windows,
        "source_sha256": {language: digest(path) for language, path in EDITIONS.items()},
        "trials": trials,
    }
    write_json("source_census", record)
    print({"seconds": record["seconds"], "tiny_windows": toy_windows})


if __name__ == "__main__":
    main()
