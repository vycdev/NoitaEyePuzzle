"""Run and replay the four supplied W065 settings and their matched controls."""

import hashlib
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W004"))
from trial import ALPHABET, CSV_PATH, NAMES, read_eye

from corpus import triangles
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W065.md"
OUTPUT = ROOT / "generated/work_W065/scratch/base_outputs.json"
RECEIPT = ROOT / "results/work/W065/base_receipt.json"
MENU = tuple(itertools.product((False, True), repeat=2))
KEYWORD = "KOLMISILMÄ"
WORDS = ("KOIPI", "SILMÄ", "SYDÄN")
SEED = 20261203065
NULL_COUNT = 99
PROSE = frozenset(character for character in ALPHABET if character.isalpha()) | set(" .,!?'\" :-")
PLANT = (
    "THE MAP SHOWED A BRIDGE ABOVE THE FALLS. WE CROSSED IT AT DAWN AND WAITED FOR THE RAIN TO STOP.",
    "THE WIND HAD TORN THE OLD SAIL. I BROUGHT A NEEDLE FROM THE CABIN AND WE MENDED IT BY LAMPLIGHT.",
    "WHEN THE WATER FELL, THE STONES REAPPEARED. THE CHILDREN STEPPED ACROSS AND BROUGHT BACK THE BOAT.",
    "A FOX STOOD AT THE EDGE OF THE FIELD. IT WATCHED US FOR A MOMENT BEFORE IT SLIPPED INTO THE TREES.",
    "AAMULLA JOKI OLI NOUSSUT. KÄVELIMME SILTAA PITKIN JA NÄIMME VEDEN PEITTÄVÄN ALIMMAN ASKELMAN.",
    "KUN TUULI LAANTUI, AVASIMME OVEN. VASTARANNALLA PALOI VALO, JA JOKU ODOTTI MEITÄ LAITURILLA.",
    "VANHA KARTTA OLI KUIVA. TUTKIMME SITÄ LAMPUN VALOSSA JA ETSIMME UUDEN REITIN KOTIIN.",
    "LAPSET LÖYSIVÄT KIVEN LUMESTA. SEN ALLA OLI PIENI AVAIN, JOKA SOPI VAJAN OVEEN.",
    ALPHABET + ALPHABET[::-1],
)


def label(setting):
    keyword_reset, reversed_words = setting
    return f"{'keyword' if keyword_reset else 'ascending'}/{'reverse' if reversed_words else 'forward'}"


def ranks(text):
    return [ALPHABET.index(character) for character in text]


def initial_deck(chart, keyword_reset):
    front = list(dict.fromkeys(ranks(KEYWORD))) if keyword_reset else []
    return [chart[rank] for rank in front] + [
        glyph for rank, glyph in enumerate(chart) if rank not in front
    ]


def partners(reversed_words):
    return ranks("".join(WORDS[::-1] if reversed_words else WORDS))


def swap(deck, first, second):
    deck[first], deck[second] = deck[second], deck[first]


def decrypt(body, chart, setting):
    keyword_reset, reversed_words = setting
    deck = initial_deck(chart, keyword_reset)
    schedule = itertools.cycle(partners(reversed_words))
    decoded = []
    for glyph, partner in zip(body, schedule):
        site = deck.index(glyph)
        decoded.append(ALPHABET[site])
        swap(deck, site, partner)
    return "".join(decoded)


def encrypt(plain, chart, setting):
    keyword_reset, reversed_words = setting
    deck = initial_deck(chart, keyword_reset)
    schedule = itertools.cycle(partners(reversed_words))
    result = []
    for site, partner in zip(ranks(plain), schedule):
        result.append(deck[site])
        swap(deck, site, partner)
    return result


def verify(plain, body, chart, setting):
    assert encrypt(plain, chart, setting) == body
    replayed = replay.encode(plain, chart, *setting)
    assert replayed == body
    schedule = partners(setting[1])
    plain_sites = ranks(plain)
    equal_pairs = 0
    for clock, (first, second) in enumerate(zip(body, body[1:])):
        same_glyph = first == second
        assert same_glyph == (plain_sites[clock + 1] == schedule[clock % len(schedule)])
        equal_pairs += same_glyph
    self_swaps = sum(
        site == schedule[clock % len(schedule)] for clock, site in enumerate(plain_sites)
    )
    return replayed, equal_pairs, self_swaps


def plant_controls():
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    assert ALPHABET == replay.LETTERS and len(set(ALPHABET)) == len(chart) == 83
    assert ranks("KOIPISILMÄSYDÄN") == [rank for word in replay.WORDS for rank in word]
    assert initial_deck(tuple(range(83)), True)[:7] == list(replay.FRONT)
    assert encrypt("AKOIPIK", chart, (False, False)) == [chart[0]] * 6 + [chart[14]]
    assert encrypt("K", chart, (False, False)) == [chart[10]]
    assert len(PLANT) == 9 and min(map(len, PLANT)) > 30
    controls = {}
    for setting in MENU:
        bodies = [replay.encode(plain, chart, *setting) for plain in PLANT]
        equal_pairs = self_swaps = 0
        for plain, body in zip(PLANT, bodies):
            assert decrypt(body, chart, setting) == plain
            _, equal, self_swap = verify(plain, body, chart, setting)
            equal_pairs += equal
            self_swaps += self_swap
        differences = {
            label(other): sum(
                decrypt(body, chart, other) != plain for body, plain in zip(bodies, PLANT)
            )
            for other in MENU
            if other != setting
        }
        assert min(differences.values()) > 0 and self_swaps > 0 and equal_pairs > 0
        controls[label(setting)] = {
            "plant_body_lengths": list(map(len, PLANT)),
            "wrong_setting_bodies_changed": differences,
            "adjacent_doubles_exercised": equal_pairs,
            "self_swaps_exercised": self_swaps,
        }
    return controls


def run_menu(raw, reference, chart):
    outputs = {}
    details = {}
    for setting in MENU:
        name = label(setting)
        outputs[name] = {}
        details[name] = {}
        for panel in NAMES:
            frame, *body = raw[panel]
            plain = decrypt(body, chart, setting)
            replayed, equal_pairs, self_swaps = verify(plain, body, chart, setting)
            assert [frame] + replayed == reference[panel]
            assert equal_pairs == 0
            outputs[name][panel] = plain
            details[name][panel] = {
                "characters": len(plain),
                "outside_prose_diagnostic": sum(character not in PROSE for character in plain),
                "self_swaps": self_swaps,
            }
    return outputs, details


def shuffle_packets(raw):
    rng = random.Random(SEED)
    input_bodies = [raw[panel][1:] for panel in NAMES]
    for _ in range(NULL_COUNT):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(input_bodies, seed)
        for source, body in zip(input_bodies, shuffled):
            assert Counter(source) == Counter(body)
            assert all(a != b for a, b in zip(body, body[1:]))
        packet = {panel: [raw[panel][0]] + body for panel, body in zip(NAMES, shuffled)}
        yield packet, seed, attempts


def summarize_nulls(nulls):
    summary = {}
    for setting in MENU:
        name = label(setting)
        counts = sorted(
            (details[name][panel]["outside_prose_diagnostic"], number, panel)
            for number, details in enumerate(nulls, start=1)
            for panel in NAMES
        )
        zero_counts = Counter(number for count, number, _ in counts if count == 0)
        summary[name] = {
            "outside_prose_range": [counts[0][0], counts[-1][0]],
            "closest_two_bodies": counts[:2],
            "packets_with_two_zero_count_bodies": [
                number for number, count in sorted(zero_counts.items()) if count >= 2
            ],
        }
    return summary


def write_json(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def main():
    start = time.perf_counter()
    note_bytes = NOTE.read_bytes()
    protocol = note_bytes.split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"## What was run\n", 1)[0].strip()
    plants = plant_controls()
    print("All supplied-key plant controls passed.", flush=True)
    csv_bytes = CSV_PATH.read_bytes()
    raw = read_eye(csv_bytes)
    physical = replay.physical_panels(NAMES, triangles)
    assert raw == physical
    chart = sorted({glyph for panel in NAMES for glyph in raw[panel][1:]})
    assert len(chart) == 83
    eye_text, eye_details = run_menu(raw, physical, chart)
    null_text = []
    null_details = []
    draws = []
    for packet, seed, attempts in shuffle_packets(raw):
        outputs, details = run_menu(packet, packet, chart)
        null_text.append(outputs)
        null_details.append(details)
        draws.append({
            "seed": seed,
            "attempts": attempts,
            "changed_cells": sum(
                a != b for panel in NAMES for a, b in zip(raw[panel][1:], packet[panel][1:])
            ),
        })
    output_pin = write_json(OUTPUT, {"eye": eye_text, "nulls": null_text})
    write_json(RECEIPT, {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        "plant_controls": plants,
        "body_lengths": {panel: len(raw[panel]) - 1 for panel in NAMES},
        "raw_frames": {panel: raw[panel][0] for panel in NAMES},
        "chart": chart,
        "alphabet": ALPHABET,
        "prose_diagnostic_alphabet": "".join(c for c in ALPHABET if c in PROSE),
        "eye_replay": eye_details,
        "null_seed_draws": draws,
        "null_summary": summarize_nulls(null_details),
        "output": output_pin,
        "runtime_seconds": time.perf_counter() - start,
    })
    print(f"Replayed {len(MENU) * len(NAMES) * (1 + len(draws))} Eye and null bodies.")


if __name__ == "__main__":
    main()
