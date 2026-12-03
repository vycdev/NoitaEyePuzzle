"""Extend the chart-free bound to conventional punctuation and replay P01."""

import json
import random
import time
from itertools import product
from pathlib import Path

import alphabet_bound
import atlas_followup as diagnostic
import physical
import trial


FIELD = trial.MODULUS
SEED = 20261203102
PUNCTUATION = "\"'(),-.:;!?"
DIGITS = "0123456789"
LOWERCASE = "abcdefghijklmno"
PROFILES = (
    trial.HEAD + PUNCTUATION,
    trial.HEAD + PUNCTUATION + DIGITS,
    trial.HEAD + PUNCTUATION + DIGITS + LOWERCASE,
)


def mask_buckets(bodies, masks):
    observed = [[] for _ in range(FIELD)]
    for body in bodies:
        for glyph, mask in zip(body, masks):
            observed[glyph].append(mask)
    return observed


def translation_table(allowed):
    return tuple(tuple((rank + mask) % FIELD for rank in allowed) for mask in range(FIELD))


def bound(buckets, table):
    possible = 0
    for stamps in buckets:
        counts = [0] * FIELD
        for stamp in stamps:
            for candidate in table[stamp]:
                counts[candidate] += 1
        possible += max(counts)
    return sum(map(len, buckets)) - possible


def independently_enumerate(bodies, masks, allowed):
    by_glyph = mask_buckets(bodies, masks)
    return tuple(
        sum(
            len(stamps) - max(
                sum((rank - stamp) % FIELD in permits for stamp in stamps)
                for rank in range(FIELD)
            )
            for stamps in by_glyph
        )
        for permits in allowed
    )


def calibrate(allowed, tables, offsets, stepped):
    rng = random.Random(SEED)
    controls = 0
    for _, source in alphabet_bound.control_sources().items():
        for permitted, table in zip(allowed, tables):
            replacement = bytes(sorted(permit for permit in permitted if permit >= 30))
            modified = (replacement + source[0][len(replacement):],) + source[1:]
            assert tuple(map(len, modified)) == trial.LENGTHS
            for setting in product(trial.KEYWORDS, (0, 31, None)):
                chart = rng.sample(range(FIELD), FIELD)
                glyphs = alphabet_bound.emit(modified, chart, stepped[setting])
                buckets = mask_buckets(glyphs, offsets[setting])
                assert bound(buckets, table) == 0
                assert independently_enumerate(glyphs, stepped[setting], (permitted,)) == (0,)
                controls += 1
    return controls


def p01_witness(bodies, parents, atlas):
    name, left, right = atlas[0]
    assert name == "P01" and (left.start, right.start, left.width) == (52, 64, 25)
    pairs = [(left.start + j, right.start + j) for j in range(left.width)]
    identical = [(a, b) for a, b in pairs if parents[left.body][a] == parents[right.body][b]]
    assert identical == [(a, b) for a, b in pairs if bodies[left.body][a] == bodies[right.body][b]]
    assert len(identical) == 1
    a, b = identical[0]
    reachable_clocks = {11 * (b - a) + 8 * (((b + phase) // 32) - ((a + phase) // 32)) for phase in range(32)}
    assert reachable_clocks == {132, 140}
    for phase in diagnostic.PHASES:
        keyword = trial.KEYWORDS[0]
        replay = diagnostic.stepped_masks((keyword, phase), b + 1)
        key_gap = trial.REPLAY_ALPHABET.index(keyword[b % len(keyword)]) - trial.REPLAY_ALPHABET.index(
            keyword[a % len(keyword)]
        )
        assert (replay[b] - replay[a] - key_gap) % FIELD in {delta % FIELD for delta in reachable_clocks}
    late = tuple(physical.wheel_steps("late", b + 1))
    assert (late[b] - late[a]) % FIELD in {delta % FIELD for delta in reachable_clocks}
    total_gaps = {delta + key for delta in reachable_clocks for key in range(-25, 26)}
    assert all(gap % FIELD for gap in total_gaps)
    return {
        "message_positions": [[trial.BODY_NAMES[left.body], a], [trial.BODY_NAMES[right.body], b]],
        "raw_positions": [a + 1, b + 1],
        "literal_glyph_value": parents[left.body][a],
        "possible_wheel_differences": sorted(reachable_clocks),
        "key_difference_bounds": [-25, 25],
        "possible_total_difference_bounds": [min(total_gaps), max(total_gaps)],
    }


def main():
    start = trial.utc_now()
    tic = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 5", 1)[1].split("## Limits", 1)[0].split(
        "#### Follow-up 5 results", 1
    )[0]
    bodies, parents, atlas, initial = diagnostic.inputs()
    length = max(map(len, bodies))
    offsets = {setting: diagnostic.literal_masks(setting, length) for setting in diagnostic.MASK_MENU}
    stepped = {setting: diagnostic.stepped_masks(setting, length) for setting in diagnostic.MASK_MENU}
    allowed = tuple(frozenset(trial.RANK[c] for c in profile) for profile in PROFILES)
    assert all(len(profile) == len(ranks) for profile, ranks in zip(PROFILES, allowed))
    tables = tuple(translation_table(permits) for permits in allowed)
    control_count = calibrate(allowed, tables, offsets, stepped)
    witness = p01_witness(bodies, parents, atlas)
    eye = []
    for setting in diagnostic.MASK_MENU:
        buckets = mask_buckets(bodies, offsets[setting])
        bounds = tuple(bound(buckets, table) for table in tables)
        assert bounds == independently_enumerate(parents, stepped[setting], allowed)
        eye.append({"setting": diagnostic.setting_label(setting), "lower_bounds": bounds})
    nulls = {}
    for label, packet, provenance in trial.generate_nulls(bodies):
        assert provenance == initial["null_provenance"][label]
        packet_bounds = []
        for setting in diagnostic.MASK_MENU:
            buckets = mask_buckets(packet, offsets[setting])
            packet_bounds.append(tuple(bound(buckets, table) for table in tables))
        minima = tuple(map(min, zip(*packet_bounds)))
        nulls[label] = minima
    summary = {
        "minimum_by_profile": [min(row["lower_bounds"][i] for row in eye) for i in range(len(PROFILES))],
        "maximum_by_profile": [max(row["lower_bounds"][i] for row in eye) for i in range(len(PROFILES))],
    }
    audit = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - tic,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "calibration_seed": SEED,
        "calibration_positives": control_count,
        "profiles": PROFILES,
        "eyes": eye,
        "eye_summary": summary,
        "null_minima": nulls,
        "p01_certificate": witness,
    }
    trial.dump(trial.RESULT / "profile_bound.json", audit)
    print(json.dumps({key: audit[key] for key in
                      ("elapsed_seconds", "calibration_positives", "eye_summary", "p01_certificate")}, indent=2))


if __name__ == "__main__":
    main()
