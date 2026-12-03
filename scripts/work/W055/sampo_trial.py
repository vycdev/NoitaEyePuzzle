"""Replay the three fixed W055 Sampo-title schedules."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from work.W004.replay import read_trigram_digits

CSV_PATH = "data/derived/trigrams.csv"
NOTE_PATH = "notes/work/WORK_W055.md"
RECEIPT_PATH = "results/work/W055/receipt.json"
TITLES = (
    "The Salt",
    "Our Matter",
    "Hermes Bird",
    "White Eagle",
    "The Green Lion",
    "Red Lion",
    "Celestial Ruby",
    "Magnesia",
    "The Vessel of the Philosophers",
    "Our Blessed Stone",
    "Magnum Opus",
    "Philosopher's Stone",
    "Sampo",
    "True Knowledge",
)
HEAD = ascii_uppercase + "ÅÄÖ "
ALPHABET = (HEAD + "".join(chr(code) for code in range(32, 127) if chr(code) not in HEAD))[:83]
MENU = ("printed", "reversed", "no_length")
MODULUS = 83
MASTER_SEED = 20261203055
NULL_COUNT = 99
LETTER_RUN = re.compile(r"[A-Za-zÅÄÖ ]+")
NORMALIZED = tuple(
    "".join(letter for letter in title.upper() if letter in ascii_uppercase)
    for title in TITLES
)


def shift_stream(schedule, length):
    titles = NORMALIZED[::-1] if schedule == "reversed" else NORMALIZED
    title_parameters = [
        (ALPHABET.index(title[0]), 0 if schedule == "no_length" else len(title))
        for title in titles
    ]
    shifts = []
    for cycle_start in range(0, length, len(titles)):
        stage_count = min(len(titles), length - cycle_start)
        cycle_number = cycle_start // len(titles)
        for first_rank, title_length in title_parameters[:stage_count]:
            shifts.append((first_rank + title_length * cycle_number) % MODULUS)
    return shifts


def decrypt(body, schedule, chart):
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return "".join(
        ALPHABET[(glyph_ranks[glyph] - shift) % MODULUS]
        for glyph, shift in zip(body, shift_stream(schedule, len(body)))
    )


def replay_ciphertext(text, schedule, chart):
    """Encode directly from raw titles, without the decoder's shift stream."""
    titles = tuple(re.sub("[^A-Z]", "", title.upper()) for title in TITLES)
    alphabet = HEAD + "".join(
        chr(codepoint) for codepoint in range(33, 127) if chr(codepoint) not in ascii_uppercase
    )[:53]
    ciphertext = []
    for position, char in enumerate(text):
        lap, stage = divmod(position, 14)
        title = titles[13 - stage if schedule == "reversed" else stage]
        progress = 0 if schedule == "no_length" else lap * len(title)
        rank = alphabet.index(char) + ord(title[0]) - ord("A") + progress
        ciphertext.append(chart[rank % 83])
    return ciphertext


def plant_controls():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1]
    texts = (
        "THE KEEPER OPENED THE GATE AT DAWN. TWO RIDERS CROSSED THE BRIDGE "
        "BEFORE THE FOG LIFTED. THE KEEPER MARKED THEIR PASSAGE IN THE LEDGER.",
        "VARTIJA AVASI PORTIN AAMULLA. KAKSI RATSASTAJAA YLITTI SILLAN ENNEN "
        "KUIN SUMU HÄLVENI. VARTIJA MERKITSI HEIDÄN KULKUNSA KIRJAAN.",
        ALPHABET,
    )
    assert len(chart) == len(set(ALPHABET)) == MODULUS
    assert min(map(len, texts)) >= 70 and len(TITLES) == 14
    printed = shift_stream("printed", 51)
    assert [printed[t] for t in (0, 8, 13, 14, 15, 22, 36, 50)] == [
        19, 19, 19, 26, 23, 45, 71, 14
    ]
    reversed_shifts = shift_stream("reversed", 15)
    assert [reversed_shifts[t] for t in (0, 14)] == [19, 32]
    static = shift_stream("no_length", 28)
    assert static[:14] == static[14:]

    for schedule in MENU:
        for plain in texts:
            shifts = shift_stream(schedule, len(plain))
            ciphertext = [
                chart[(ALPHABET.index(char) + shift) % MODULUS]
                for char, shift in zip(plain, shifts)
            ]
            assert replay_ciphertext(plain, schedule, chart) == ciphertext
            assert decrypt(ciphertext, schedule, chart) == plain
            for other in MENU:
                if other != schedule:
                    assert decrypt(ciphertext, other, chart) != plain
    return list(map(len, texts))


def read_eye(csv_bytes):
    raw = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        values = raw[row["message"]]
        assert int(row["index"]) == len(values)
        values.append(int(row["value"]))
    assert all(len(row) > 1 and row[1] == 66 for row in raw.values())
    return [raw[name][1:] for name in NAMES]


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def decode_packet(bodies, reference, chart):
    outputs = {}
    for schedule in MENU:
        texts = {}
        longest_run = 0
        longest_body = NAMES[0]
        outside_head = 0
        for name, body, expected in zip(NAMES, bodies, reference):
            plain = decrypt(body, schedule, chart)
            assert replay_ciphertext(plain, schedule, chart) == expected, (schedule, name)
            texts[name] = plain
            outside_head += sum(char not in HEAD for char in plain)
            longest = max((len(run) for run in LETTER_RUN.findall(plain)), default=0)
            if longest > longest_run:
                longest_run, longest_body = longest, name
        outputs[schedule] = {
            "texts": texts,
            "outside_head": outside_head,
            "longest_run": longest_run,
            "longest_body": longest_body,
        }
    return outputs


def null_controls(eyes, chart):
    rng = random.Random(MASTER_SEED)
    histograms = [Counter(body) for body in eyes]
    receipts = []
    selections = {}
    for draw in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        bodies, attempts = constrained_shuffle(eyes, seed)
        assert [len(body) for body in bodies] == [len(body) for body in eyes]
        assert [Counter(body) for body in bodies] == histograms
        assert all(map(no_doubles, bodies))
        packet = decode_packet(bodies, bodies, chart)
        metrics = {}
        for schedule, output in packet.items():
            longest = output["longest_run"]
            metrics[schedule] = {
                "outside_head": output["outside_head"],
                "longest_run": longest,
            }
            if schedule not in selections or longest > selections[schedule]["longest_run"]:
                name = output["longest_body"]
                selections[schedule] = {
                    "draw": draw, "body": name, "longest_run": longest, "text": output["texts"][name]
                }
        receipts.append({
            "draw": draw,
            "seed": seed,
            "body_shuffle_attempts": attempts,
            "metrics": metrics,
        })
    return receipts, selections


def main():
    started = time.perf_counter()
    protocol = (ROOT / NOTE_PATH).read_text(encoding="utf-8").split(
        "## Test as fixed before running\n", 1
    )[1].split("## What was run\n", 1)[0].strip()
    plant_lengths = plant_controls()
    csv_bytes = (ROOT / CSV_PATH).read_bytes()
    eyes = read_eye(csv_bytes)
    reference = read_trigram_digits(ROOT / CSV_PATH)
    digit_bodies = [reference[name][1:] for name in NAMES]
    assert eyes == digit_bodies
    assert all(map(no_doubles, eyes))
    chart = sorted({glyph for body in eyes for glyph in body})
    assert len(chart) == MODULUS
    eye_outputs = decode_packet(eyes, digit_bodies, chart)
    null_packets, null_selections = null_controls(eyes, chart)
    receipt = {
        "command": "python3 -B scripts/work/W055/sampo_trial.py",
        "python": sys.version.split()[0],
        "input": {
            "path": CSV_PATH,
            "bytes": len(csv_bytes),
            "sha256": hashlib.sha256(csv_bytes).hexdigest(),
        },
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "titles": TITLES,
        "normalized_titles": NORMALIZED,
        "title_lengths": list(map(len, NORMALIZED)),
        "first_letter_ranks": [ALPHABET.index(title[0]) for title in NORMALIZED],
        "menu": MENU,
        "glyph_chart": chart,
        "alphabet": ALPHABET,
        "body_lengths": dict(zip(NAMES, map(len, eyes))),
        "raw_frame_glyphs": {name: reference[name][0] for name in NAMES},
        "plant_lengths": plant_lengths,
        "plant_roundtrips": len(MENU) * len(plant_lengths),
        "wrong_schedule_plant_differences": len(MENU) * (len(MENU) - 1) * len(plant_lengths),
        "eye_replays": len(MENU) * len(eyes),
        "null_replays": len(MENU) * len(eyes) * len(null_packets),
        "null_master_seed": MASTER_SEED,
        "eye_outputs": eye_outputs,
        "null_selections": null_selections,
        "null_packets": null_packets,
        "runtime_seconds": time.perf_counter() - started,
    }
    (ROOT / RECEIPT_PATH).write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Verified {receipt['eye_replays']} Eye bodies and {receipt['null_replays']} null bodies")


if __name__ == "__main__":
    main()
