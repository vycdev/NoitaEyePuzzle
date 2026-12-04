"""The synthetic evaluator and language-model preparation."""

import bisect
import itertools
import re
import sys
import unicodedata
from collections import Counter

from core import (
    ALPHABET, HOLDOUT, LENGTHS, MOD, PALETTES, ROOT, SOURCES, TAPS,
    digest, dumps, no_doubles, rng_for, validate_packet,
)

sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler

ROMAN = """
I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX
XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII
XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI XLII XLIII XLIV XLV XLVI
XLVII XLVIII XLIX L
""".split()
RUNE_EN = re.compile(r"(?m)^RUNE ([IVXL]+)\.[ \t]*$")
RUNE_FI = re.compile(r"(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$")
BODY_CAP = 256
DRAW_CAP = 10_000


class Exhausted(RuntimeError):
    pass


def load_books():
    books = {}
    for language, path in SOURCES.items():
        verse = path.read_text(encoding="utf-8-sig")
        if language == "EN":
            sections = RUNE_EN.split(verse.split("\nEPILOGUE\n", 1)[0])
            assert sections[1::2] == ROMAN
            chunks = [section.lstrip().split("\n", 1)[1] for section in sections[2::2]]
        else:
            chunks = RUNE_FI.split(verse.split("\n*** END OF THE PROJECT GUTENBERG", 1)[0])[1:]
            assert len(chunks) == 50
        pattern = r"[A-Z]+" if language == "EN" else r"[A-ZÅÄÖ]+"
        poems = [
            " ".join(re.findall(pattern, unicodedata.normalize("NFC", section).upper()))
            for section in chunks
        ]
        assert len(poems) == 50 and min(map(len, poems)) > max(LENGTHS)
        ranks = {letter: value for value, letter in enumerate(ALPHABET)}
        books[language] = {
            n: bytes(ranks[letter] for letter in poem) for n, poem in enumerate(poems, 1)
        }
    return books


def train(books, numbers):
    models = {}
    for language, runes in books.items():
        counts = Counter()
        for n in numbers:
            body = runes[n]
            counts.update(zip(body, body[1:], body[2:]))
        models[language] = [[*ranks, count] for ranks, count in sorted(counts.items())]
    return models


def encrypt(body, key, history=None):
    i, j, u, v, a, b = key
    c = [0] * j if history is None else list(history)
    assert len(c) == j
    for t, p in enumerate(body, j):
        c.append((p + u * c[t - i] + v * c[t - j]) % MOD)
    return bytes((a * value + b) % MOD for value in c[j:])


def random_key(rng, taps=None):
    if taps is None:
        taps = rng.choice(TAPS)
    return (*taps, rng.randrange(1, MOD), rng.randrange(MOD))


def draw_window(runes, numbers, length, used, rng):
    totals = list(itertools.accumulate(len(runes[n]) - length + 1 for n in numbers))
    for _ in range(DRAW_CAP):
        draw = rng.randrange(totals[-1])
        slot = bisect.bisect_right(totals, draw)
        rune = numbers[slot]
        start = draw - (totals[slot - 1] if slot else 0)
        end = start + length
        if all(rune != other or end <= lo or start >= hi for other, lo, hi in used):
            return (rune, start, end), runes[rune][start:end]
    raise Exhausted("Nonoverlapping start draw cap")


def offset_compatible(body, key, palette):
    i, j, u, v, _, _ = key
    assert u + v == 1
    return all((body[t] + (1 if t < i else 1 - u)) % MOD in palette for t in range(j))


def plant(runes, numbers, language, key, rng, used=None, offset_alias=False):
    used = [] if used is None else used
    text, cipher, windows, proposals = [], [], [], []
    for length in LENGTHS:
        for attempt in range(1, BODY_CAP + 1):
            window, body = draw_window(runes, numbers, length, used, rng)
            if offset_alias and not offset_compatible(body, key, PALETTES[language]):
                continue
            y = encrypt(body, key)
            if no_doubles(y):
                break
        else:
            raise Exhausted(f"Body proposal cap at body {len(text) + 1}")
        used.append(window)
        text.append(list(body))
        cipher.append(list(y))
        windows.append(window)
        proposals.append(attempt)
    validate_packet(cipher)
    return {
        "language": language, "key": key, "text": text, "cipher": cipher,
        "windows": windows, "proposals": proposals,
    }


def histogram_null(bodies, rng):
    nulls, proposals = [], []
    for body in bodies:
        middle = list(body[1:-1])
        for attempt in range(1, DRAW_CAP + 1):
            rng.shuffle(middle)
            trial = [body[0], *middle, body[-1]]
            if no_doubles(trial):
                break
        else:
            raise Exhausted("Histogram null shuffle cap")
        nulls.append(trial)
        proposals.append(attempt)
    return nulls, proposals


def euler_null(bodies, rng):
    return [EulerSampler(body).draw(rng) for body in bodies]


def matched_rows(row, namespace, label):
    return {kind: matched_row(row, namespace, label, kind)
            for kind in ("plant", "histogram", "euler")}


def matched_row(row, namespace, label, kind):
    cipher = row["cipher"]
    if kind == "plant":
        return {"cipher": cipher}
    rng = rng_for(namespace, label, kind)
    if kind == "histogram":
        null, attempts = histogram_null(cipher, rng)
        return {"cipher": null, "proposals": attempts}
    assert kind == "euler"
    return {"cipher": euler_null(cipher, rng)}


def fresh(books):
    cases = {}
    hidden = {}
    ids = [f"P{index:02d}" for index in range(1, 13)]
    rng_for("gate", "packet-order").shuffle(ids)
    labels = [(language, band) for language in SOURCES for band in range(len(HOLDOUT))]
    for group, (language, band) in enumerate(labels, 1):
        label = f"{language}-{band + 1}"
        key = random_key(rng_for("gate", label, "key"))
        try:
            row = plant(books[language], HOLDOUT[band], language, key,
                        rng_for("gate", label, "source"))
        except Exhausted as exc:
            row, source_error = None, str(exc)
        for kind in ("plant", "histogram", "euler"):
            packet_id = ids.pop()
            if row is None:
                packet = {"cipher": None, "error": source_error}
            else:
                try:
                    packet = matched_row(row, "gate", label, kind)
                except RuntimeError as exc:
                    packet = {"cipher": None, "error": str(exc)}
            cases[packet_id] = packet["cipher"]
            hidden[packet_id] = {"group": group, "kind": kind, "row": row, "packet": packet}
    return {"packets": cases, "answer_sha256": digest(dumps(hidden))}, hidden


def trigram_decoy(row, rng):
    text, cipher, attempts = [], [], []
    for body, original_cipher in zip(row["text"], row["cipher"]):
        sampler = EulerSampler(list(zip(body, body[1:])))
        for attempt in range(1, BODY_CAP + 1):
            path = sampler.draw(rng)
            trial = [path[0][0], *(pair[1] for pair in path)]
            y = encrypt(trial, row["key"])
            if trial != body and no_doubles(y):
                break
        else:
            trial, y = body, original_cipher
        text.append(trial)
        cipher.append(list(y))
        attempts.append(attempt)
    return text, cipher, attempts
