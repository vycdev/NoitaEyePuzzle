"""Certify a fixed-alphabet obstruction without deriving autokey primers."""

import hashlib
import json
import random
import time
from collections import defaultdict
from string import ascii_lowercase, digits

from autokey import (
    ALPHABET, CSV_PATH, HEAD, MASTER_SEED, NAMES, NOTE_PATH, RESULTS, ROOT,
    no_doubles, pin, read_eye, read_trigram_digits, write,
)

MODULUS = 83
PUNCTUATION = ".,!?;:'\"-()/"
SUPPORTS = {
    "letters_space": HEAD,
    "upper_punct_digits": HEAD + digits + PUNCTUATION,
    "plus_lower_a_o": HEAD + digits + PUNCTUATION + ascii_lowercase[:15],
    "full": ALPHABET,
}
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def rotated_masks(support, modulus):
    return [sum(1 << ((rank + shift) % modulus) for rank in support)
            for shift in range(modulus)]


def mask_fits(shape, masks):
    bits = sum(1 << rank for rank in shape)
    return any(bits & ~mask == 0 for mask in masks)


def anchored_fits(shape, support, modulus):
    if not shape:
        return True
    origin = min(shape)
    offsets = [(rank - origin) % modulus for rank in shape]
    return any(all((rank + offset) % modulus in support for offset in offsets)
               for rank in support)


def expanded_groups(bodies, lag):
    groups = defaultdict(set)
    for body in bodies:
        for t in range(len(body)):
            step, phase = divmod(t, lag)
            residue = sum((-1) ** i * body[t - i * lag] for i in range(step + 1))
            groups[phase, step % 2].add(residue % MODULUS)
    return groups


def streaming_groups(bodies, lag):
    groups = defaultdict(set)
    for body in bodies:
        partial = [0] * lag
        for t, rank in enumerate(body):
            phase = t % lag
            partial[phase] = (rank - partial[phase]) % MODULUS
            groups[phase, (t // lag) & 1].add(partial[phase])
    return groups


def subset_checks():
    checks = 0
    for modulus in (3, 5, 7):
        subsets = [{r for r in range(modulus) if bits & 1 << r}
                   for bits in range(1 << modulus)]
        for support in subsets:
            masks = rotated_masks(support, modulus)
            for shape in subsets:
                # Direct test of every translation of the observed set.
                allowed = any({(r + k) % modulus for r in shape} <= support
                              for k in range(modulus))
                assert mask_fits(shape, masks) == anchored_fits(shape, support, modulus) == allowed
                checks += 1
    return checks


def synthesize(support, offset, lag, rng):
    primer = [rng.randrange(MODULUS) for _ in range(lag)]
    bodies = []
    for length in BODY_LENGTHS:
        p, c = [], []
        previous = 66 if offset else -1
        for t in range(length - offset):
            key = primer[t] if t < lag else p[t - lag]
            choices = [rank for rank in sorted(support) if (rank + key) % MODULUS != previous]
            p.append(rng.choice(choices))
            c.append((p[t] + key) % MODULUS)
            previous = c[-1]
        assert set(p) <= support
        assert no_doubles([66] * offset + c)
        for t, rank in enumerate(p):
            step, phase = divmod(t, lag)
            u = sum((-1) ** i * c[t - i * lag] for i in range(step + 1))
            assert (u - rank) % MODULUS == (-1) ** step * primer[phase] % MODULUS
        bodies.append(c)
    return bodies


def plant_checks(supports):
    rng = random.Random(MASTER_SEED)
    plants = shapes = 0
    for support in supports.values():
        masks = rotated_masks(support, MODULUS)
        for offset in (0, 1):
            for lag in (1, 15, 19, 20, 39, 83, max(BODY_LENGTHS) - offset):
                bodies = synthesize(support, offset, lag, rng)
                groups = expanded_groups(bodies, lag)
                assert groups == streaming_groups(bodies, lag)
                for shape in groups.values():
                    assert mask_fits(shape, masks) and anchored_fits(shape, support, MODULUS)
                    shapes += 1
                plants += 1

    negative = [[i % MODULUS for i in range(165)]]
    assert no_doubles(negative[0])
    negative_groups = expanded_groups(negative, 1)
    assert negative_groups == streaming_groups(negative, 1)
    assert negative_groups[0, 0] == set(range(MODULUS))
    for key, support in supports.items():
        expected = key == "full"
        assert mask_fits(negative_groups[0, 0], rotated_masks(support, MODULUS)) == expected
        assert anchored_fits(negative_groups[0, 0], support, MODULUS) == expected
    return {"packets": plants, "positive_groups": shapes, "negative_support_checks": len(supports)}


def eye_checks(bodies, independent, supports):
    masks = {key: rotated_masks(support, MODULUS) for key, support in supports.items()}
    cases = []
    for offset in (0, 1):
        streams = [body[offset:] for body in bodies]
        replay = [body[offset:] for body in independent]
        for lag in range(1, max(map(len, streams)) + 1):
            groups = expanded_groups(streams, lag)
            assert groups == streaming_groups(replay, lag)
            failures = {name: 0 for name in supports}
            witness = {}
            for phase_and_parity, shape in sorted(groups.items()):
                for name, support in supports.items():
                    fits = mask_fits(shape, masks[name])
                    assert fits == anchored_fits(shape, support, MODULUS)
                    if not fits:
                        failures[name] += 1
                        if name not in witness:
                            witness[name] = [*phase_and_parity, sorted(shape)]
            assert failures["full"] == 0
            cases.append({"start": offset, "lag": lag, "groups": len(groups),
                          "failed_groups": failures, "first_failed_group": witness})
    return cases


def summarize(cases):
    summary = {}
    for offset in (0, 1):
        frame = [case for case in cases if case["start"] == offset]
        frame_summary = {}
        for key in SUPPORTS:
            tested = [case["failed_groups"][key] for case in frame]
            frame_summary[key] = {
                "rejected_lags": sum(count > 0 for count in tested),
                "surviving_lags": [i for i, count in enumerate(tested, 1) if not count],
                "failed_groups_range": [min(tested), max(tested)],
                "failed_groups_at_literal_lags": {i: tested[i - 1] for i in (15, 19, 20, 39)},
            }
        summary[offset] = frame_summary
    return summary


def main():
    started = time.perf_counter()
    protocol = NOTE_PATH.read_bytes().split(b"### Follow-up 2", 1)[1]
    protocol = protocol.split(b"\n### Follow-up ", 1)[0].split(b"\n## Results\n", 1)[0].strip()
    supports = {key: {ALPHABET.index(ch) for ch in text} for key, text in SUPPORTS.items()}
    assert all(len(supports[key]) == len(text) for key, text in SUPPORTS.items())
    small_checks = subset_checks()
    plants = plant_checks(supports)
    raw, _, bodies, chart = read_eye()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    by_value = [[ranks[glyph] for glyph in row] for row in bodies]
    digit_rows = read_trigram_digits(CSV_PATH)
    by_digits = [[chart.index(glyph) for glyph in digit_rows[name][1:]] for name in NAMES]
    assert list(map(len, bodies)) == list(BODY_LENGTHS)
    cases = eye_checks(by_value, by_digits, supports)
    summary = summarize(cases)
    receipt = {
        "command": "python3 -B scripts/work/W088/shape_bound.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "input": pin(CSV_PATH, raw),
        "implementation": pin(ROOT / "scripts/work/W088/shape_bound.py",
                              (ROOT / "scripts/work/W088/shape_bound.py").read_bytes()),
        "inventory": SUPPORTS,
        "inventory_sizes": {key: len(support) for key, support in supports.items()},
        "seed": MASTER_SEED,
        "tiny_shape_checks": small_checks,
        "plant_checks": plants,
        "frame_lag_checks": len(cases),
        "groups_replayed": sum(case["groups"] for case in cases),
        "summary": summary,
        "cases": cases,
        "elapsed_seconds": time.perf_counter() - started,
    }
    write(RESULTS / "shape_bound.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
