"""Screen both Beaufort plaintext-autokey conventions with the supplied primers."""

import hashlib
import json
import random
import time
from collections import defaultdict
from itertools import product
from pathlib import Path

from autokey import (
    ALPHABET, CSV_PATH, MASTER_SEED, NAMES, NOTE_PATH, NULL_COUNT, PLANTS, PRIMERS, RESULTS, SCRATCH,
    no_doubles, original_menu, pin, read_eye, read_trigram_digits, summarize_controls, triage, write,
)
from indicator import MESSAGES_PATH, PREFIX, opening_shuffled, physical_bodies
from shape_bound import BODY_LENGTHS, SUPPORTS, anchored_fits, mask_fits, rotated_masks

SIGNS = {"variant_beaufort": 1, "beaufort": -1}
MENU = [(name, start, kind, primer) for name, start, (kind, primer)
        in product(SIGNS, (0, 1), original_menu(PRIMERS))]


def forward(plain, primer, sign, chart):
    p = [ALPHABET.index(ch) for ch in plain]
    key_stream = [ALPHABET.index(ch) for ch in primer] + p
    return [chart[(sign * (rank - key)) % 83] for rank, key in zip(p, key_stream)]


def decrypt(body, primer, sign, ranks):
    plain = []
    lag = len(primer)
    for t, glyph in enumerate(body):
        key = ALPHABET.index(primer[t]) if t < lag else plain[t - lag]
        plain.append((sign * ranks[glyph] + key) % 83)
    return "".join(ALPHABET[rank] for rank in plain)


def replay(body, primer, sign, start, chart, ranks):
    ciphertext = body[start:]
    plain = decrypt(ciphertext, primer, sign, ranks)
    for phase, key in enumerate(primer):
        running = ALPHABET.index(key)
        for t in range(phase, len(ciphertext), len(primer)):
            running = (running + sign * chart.index(ciphertext[t])) % 83
            assert plain[t] == ALPHABET[running]
    if start:
        assert body[0] == 66
    assert body[:start] + forward(plain, primer, sign, chart) == body
    return plain


def literal_plants():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    for name, start, _, primer in MENU:
        for plain in PLANTS:
            sign = SIGNS[name]
            body = [66] * start + forward(plain, primer, sign, chart)
            assert replay(body, primer, sign, start, chart, ranks) == plain
            assert decrypt(body[start:], primer, -sign, ranks) != plain


def literal_packet(bodies, chart):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return [[replay(body, primer, SIGNS[name], start, chart, ranks) for body in bodies]
            for name, start, _, primer in MENU]


def expanded_groups(bodies, lag, sign):
    groups = defaultdict(set)
    for body in bodies:
        for t in range(len(body)):
            phase = t % lag
            groups[phase].add(sign * sum(body[phase:t + 1:lag]) % 83)
    return groups


def streaming_groups(bodies, lag, sign):
    groups = defaultdict(set)
    for body in bodies:
        running = [0] * lag
        for t, rank in enumerate(body):
            phase = t % lag
            running[phase] = (running[phase] + sign * rank) % 83
            groups[phase].add(running[phase])
    return groups


def legal_packet(support, start, lag, sign, rng):
    primer = [rng.randrange(83) for _ in range(lag)]
    sorted_support = sorted(support)
    packet = []
    for length in BODY_LENGTHS:
        c, p = [], []
        previous = 66 if start else -1
        for t in range(length - start):
            key = primer[t] if t < lag else p[t - lag]
            choices = [rank for rank in sorted_support if (sign * (rank - key)) % 83 != previous]
            p.append(rng.choice(choices))
            c.append((sign * (p[-1] - key)) % 83)
            previous = c[-1]
        assert set(p) <= support and no_doubles([66] * start + c)
        for t, rank in enumerate(p):
            phase = t % lag
            assert (rank - sign * sum(c[phase:t + 1:lag])) % 83 == primer[phase]
        packet.append(c)
    return packet


def shape_plants(supports, masks):
    rng = random.Random(MASTER_SEED)
    packets = groups_checked = 0
    for sign in SIGNS.values():
        for name, support in supports.items():
            for start in (0, 1):
                for lag in (1, 15, 19, 20, 39, 83, max(BODY_LENGTHS) - start):
                    bodies = legal_packet(support, start, lag, sign, rng)
                    groups = expanded_groups(bodies, lag, sign)
                    assert groups == streaming_groups(bodies, lag, sign)
                    for shape in groups.values():
                        assert mask_fits(shape, masks[name]) and anchored_fits(shape, support, 83)
                    packets += 1
                    groups_checked += len(groups)
        negative = [[0] + [sign % 83] * 82]
        expected = set(range(83))
        assert expanded_groups(negative, 1, sign)[0] == streaming_groups(negative, 1, sign)[0] == expected
        for name, support in supports.items():
            assert mask_fits(expected, masks[name]) == anchored_fits(expected, support, 83) == (name == "full")
    return {"packets": packets, "groups": groups_checked, "negative_support_checks": len(supports) * len(SIGNS)}


def check_shapes(bodies, digit_bodies, chart, supports, masks):
    all_cases = {}
    for name, sign in SIGNS.items():
        cases = []
        for start in (0, 1):
            by_value = [[chart.index(glyph) for glyph in body[start:]] for body in bodies]
            by_digits = [[chart.index(glyph) for glyph in body[start:]] for body in digit_bodies]
            for lag in range(1, max(map(len, by_value)) + 1):
                groups = expanded_groups(by_value, lag, sign)
                assert groups == streaming_groups(by_digits, lag, sign)
                rejected = dict.fromkeys(supports, 0)
                witnesses = {}
                for phase, shape in sorted(groups.items()):
                    for inv, support in supports.items():
                        fits = mask_fits(shape, masks[inv])
                        assert fits == anchored_fits(shape, support, 83)
                        if not fits:
                            rejected[inv] += 1
                            if inv not in witnesses:
                                witnesses[inv] = [phase, sorted(shape)]
                assert rejected["full"] == 0
                cases.append({"start": start, "lag": lag, "groups": len(groups),
                              "rejected_groups": rejected, "first_failed_group": witnesses})
        all_cases[name] = cases
    return all_cases


def summarize(all_cases):
    output = {}
    for name, cases in all_cases.items():
        output[name] = {}
        for start in (0, 1):
            frame = [case for case in cases if case["start"] == start]
            output[name][start] = {
                key: {
                    "rejected_lags": sum(case["rejected_groups"][key] > 0 for case in frame),
                    "rejected_groups_range": [min(case["rejected_groups"][key] for case in frame),
                                              max(case["rejected_groups"][key] for case in frame)],
                    "rejected_groups_at_primer_lengths": {
                        case["lag"]: case["rejected_groups"][key] for case in frame if case["lag"] in (15, 19, 20)
                    },
                } for key in SUPPORTS
            }
    return output


def main():
    start_time = time.perf_counter()
    protocol = NOTE_PATH.read_bytes().split(b"### Follow-up 3", 1)[1]
    protocol = protocol.split(b"\n### Follow-up ", 1)[0].split(b"\n## Results\n", 1)[0].strip()
    supports = {name: {ALPHABET.index(ch) for ch in text} for name, text in SUPPORTS.items()}
    masks = {name: rotated_masks(support, 83) for name, support in supports.items()}
    literal_plants()
    plants = shape_plants(supports, masks)
    physical_bytes, physical = physical_bodies()
    csv_bytes, csv_raw, bodies, chart = read_eye()
    assert physical == csv_raw
    eye = literal_packet(bodies, chart)
    for (name, start, _, primer), plaintexts in zip(MENU, eye):
        for body_name, plain in zip(NAMES, plaintexts):
            expected = physical[body_name]
            assert expected[:1 + start] + forward(plain, primer, SIGNS[name], chart) == expected

    earlier = json.loads((RESULTS / "indicator.json").read_bytes())
    rng = random.Random(MASTER_SEED)
    for _ in range(NULL_COUNT):
        rng.getrandbits(64)
    nulls = []
    for expected in earlier["shuffle_draws"]:
        shuffled, draws = opening_shuffled(bodies, rng)
        assert draws == expected
        nulls.append(literal_packet(shuffled, chart))
    tails = [[[text[PREFIX - start:] for text in row]
              for (_, start, _, _), row in zip(MENU, packet)] for packet in nulls]
    selected = summarize_controls(tails, [(kind, primer) for _, _, kind, primer in MENU])
    transcript = write(SCRATCH / "beaufort.json", {
        "bodies": NAMES, "menu": MENU, "eye": eye, "nulls": nulls,
    })

    digit_rows = read_trigram_digits(CSV_PATH)
    cases = check_shapes(bodies, [digit_rows[name][1:] for name in NAMES], chart, supports, masks)
    receipt = {
        "command": "python3 -B scripts/work/W088/beaufort.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "implementation": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "inputs": [pin(CSV_PATH, csv_bytes), pin(MESSAGES_PATH, physical_bytes)],
        "literal_plant_replays": len(MENU) * len(PLANTS),
        "eye_replays": len(MENU) * len(NAMES),
        "null_replays": len(MENU) * len(NAMES) * len(nulls),
        "null_reading_selection": selected,
        "eye_full_diagnostics": [triage(row) for row in eye],
        "transcript": transcript,
        "shape_plants": plants,
        "shape_frame_lag_checks": sum(map(len, cases.values())),
        "groups_replayed": sum(case["groups"] for arm in cases.values() for case in arm),
        "shape_summary": summarize(cases),
        "shape_cases": cases,
        "elapsed_seconds": time.perf_counter() - start_time,
    }
    write(RESULTS / "beaufort.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "shape_cases"}, indent=2))


if __name__ == "__main__":
    main()
