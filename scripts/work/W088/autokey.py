"""Replay the literal W088 plaintext-autokey trial and matched controls."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W004"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from replay import read_trigram_digits

CSV_PATH = ROOT / "data/derived/trigrams.csv"
BOOK_PATH = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
NOTE_PATH = ROOT / "notes/work/WORK_W088.md"
SCRATCH = ROOT / "generated/work_W088/scratch"
RESULTS = ROOT / "results/work/W088"
LETTERS = ascii_uppercase + "ÅÄÖ"
HEAD = LETTERS + " "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
PLAIN_RANK = {letter: rank for rank, letter in enumerate(ALPHABET)}
LETTERS_SPACES = re.compile(f"[{HEAD}]+")
SOURCE_LINES = (6633, 7555, 7556)
PRIMERS = ("UUPUIKOLMEASANOA", "SAINSANATSALASTAILMI", "JULKILUOTTEHETLOVESTA")
MASTER_SEED = 20261203088
NULL_COUNT = 99
PLANTS = (
    "WHEN THE RAIN STOPPED, WE UNLOCKED THE CABIN AND CARRIED THE LANTERNS TO "
    "THE BRIDGE. THE WIND HAD DROPPED. WE COULD HEAR THE RIVER UNDER THE BOARDS.",
    "SATEEN LAKATTUA AVASIMME MÖKIN OVEN JA VEIMME LYHDYT SILLALLE. TUULI "
    "OLI TYYNTYNYT. KUULIMME JOEN KOHDINAN LAUTOJEN ALLA.",
    ALPHABET * 2,
)


def original_menu(primers):
    return [(kind, text) for primer in primers
            for kind, text in (("printed", primer), ("reversed", primer[::-1]))]


def read_book():
    raw = BOOK_PATH.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    sources = [lines[index - 1].strip() for index in SOURCE_LINES]
    normalized = tuple("".join(
        letter for letter in unicodedata.normalize("NFC", source).upper()
        if not (letter.isspace() or unicodedata.category(letter).startswith("P"))
    ) for source in sources)
    assert normalized == PRIMERS
    return raw, sources


def decrypt(body, primer, glyph_rank):
    shifts = [PLAIN_RANK[letter] for letter in primer]
    length = len(shifts)
    plain = []
    for t, glyph in enumerate(body):
        key_value = shifts[t] if t < length else plain[t - length]
        plain.append((glyph_rank[glyph] - key_value) % 83)
    return "".join(ALPHABET[i] for i in plain)


def forward(plain, primer, chart):
    # Construct the key stream directly from the supplied whole plaintext.
    message = [PLAIN_RANK[letter] for letter in plain]
    key_stream = [PLAIN_RANK[letter] for letter in primer] + message
    return [chart[(p + k) % 83] for p, k in zip(message, key_stream)]


def plant_controls(menu):
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    assert len(chart) == len(set(ALPHABET)) == 83
    for kind, primer in menu:
        for plain in PLANTS:
            expected = []
            for i, plain_char in enumerate(plain):
                offset_char = primer[i] if i < len(primer) else plain[i - len(primer)]
                expected.append(chart[(ALPHABET.index(plain_char) + ALPHABET.index(offset_char)) % 83])
            assert forward(plain, primer, chart) == expected
            assert decrypt(expected, primer, ranks) == plain, (kind, primer)
            for other_kind, other in menu:
                if (other_kind, other) != (kind, primer):
                    assert decrypt(expected, other, ranks) != plain


def read_eye():
    raw = CSV_PATH.read_bytes()
    values = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        body = values[row["message"]]
        assert int(row["index"]) == len(body)
        body.append(int(row["value"]))
    independent = read_trigram_digits(CSV_PATH)
    assert values == independent
    bodies = [values[name][1:] for name in NAMES]
    assert all(body[0] == 66 and no_doubles(body) for body in bodies)
    chart = sorted({glyph for body in bodies for glyph in body})
    assert len(chart) == 83
    return raw, independent, bodies, chart


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def trial(bodies, menu, chart, raw_reference=None):
    assert len(bodies) == len(NAMES)
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    outputs = []
    for kind, primer in menu:
        texts = []
        for name, body in zip(NAMES, bodies):
            plain = decrypt(body, primer, ranks)
            replayed = forward(plain, primer, chart)
            assert replayed == body, (name, kind, primer)
            if raw_reference is not None:
                reference = raw_reference[name]
                assert [reference[0], *replayed] == reference, (name, kind, primer)
            texts.append(plain)
        outputs.append(texts)
    return outputs


def triage(texts):
    longest = max((len(run) for text in texts for run in LETTERS_SPACES.findall(text)), default=0)
    filler = sum(char not in HEAD for text in texts for char in text)
    return longest, -filler


def check_shuffle(bodies, shuffled):
    return len(bodies) == len(shuffled) and all(
        Counter(base) == Counter(new) and no_doubles(new) for base, new in zip(bodies, shuffled)
    )


def summarize_controls(all_nulls, menu):
    summaries = []
    for i, (kind, primer) in enumerate(menu):
        scores = [triage(packet[i]) for packet in all_nulls]
        selected = max(range(len(scores)), key=scores.__getitem__)
        summaries.append({
            "kind": kind, "primer": primer, "selected_packet": selected + 1,
            "selected_longest_run": scores[selected][0], "selected_filler": -scores[selected][1],
            "null_filler_range": [-max(score[1] for score in scores), -min(score[1] for score in scores)],
            "null_run_range": [min(score[0] for score in scores), max(score[0] for score in scores)],
        })
    return summaries


def pin(path, data):
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def write(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return pin(path, payload)


def main():
    start = time.perf_counter()
    protocol = NOTE_PATH.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"## What was run\n", 1)[0].strip()
    menu = original_menu(PRIMERS)
    book_bytes, sources = read_book()
    plant_controls(menu)
    csv_bytes, reference, bodies, chart = read_eye()
    eye = trial(bodies, menu, chart, raw_reference=reference)
    rng = random.Random(MASTER_SEED)
    nulls, draws = [], []
    for _ in range(NULL_COUNT):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(bodies, seed)
        assert check_shuffle(bodies, shuffled)
        nulls.append(trial(shuffled, menu, chart))
        draws.append({"seed": seed, "attempts": attempts})
    control_summary = summarize_controls(nulls, menu)
    transcript = write(SCRATCH / "trial.json", {"bodies": NAMES, "menu": menu, "eye": eye, "nulls": nulls})
    receipt = {
        "command": "python3 -B scripts/work/W088/autokey.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "inputs": [pin(CSV_PATH, csv_bytes), pin(BOOK_PATH, book_bytes)],
        "implementation": [pin(path, path.read_bytes()) for path in (
            Path(__file__).resolve(), ROOT / "scripts/work/W004/replay.py",
            ROOT / "scripts/latin_homophonic_search.py",
        )],
        "source_lines": list(zip(SOURCE_LINES, sources, PRIMERS)),
        "alphabet": ALPHABET,
        "chart": chart,
        "raw_frame": {name: reference[name][0] for name in NAMES},
        "body_lengths": dict(zip(NAMES, map(len, bodies))),
        "menu": menu,
        "plant_lengths": list(map(len, PLANTS)),
        "plant_roundtrips": len(menu) * len(PLANTS),
        "wrong_setting_inequalities": len(menu) * (len(menu) - 1) * len(PLANTS),
        "eye_replays": len(menu) * len(bodies),
        "null_replays": len(menu) * len(bodies) * len(nulls),
        "master_seed": MASTER_SEED,
        "shuffle_draws": draws,
        "eye_display_diagnostics": [triage(row) for row in eye],
        "null_reading_selection": control_summary,
        "transcript": transcript,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write(RESULTS / "trial.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "shuffle_draws"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
