"""The frozen W223 source, copy geometry and shared-reset plant generator."""

import hashlib
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W129"))
from phase import LABELS, LENGTHS, NAMES, non_double

BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
RESULTS = ROOT / "results/work/W223"
GENERATED = ROOT / "generated/work_W223"
WIDTH = 28
COPY_LAG = 34
CLOCKS = (8, 17, 34, 67, 0)
WINDOW_CAP = 4096


def source_runes():
    text = BOOK.read_text(encoding="utf-8").split("\nGLOSSARY\n", 1)[0].lower()
    sections = re.split(r"^rune [ivxl]+\.\n[^\n]*\n", text, flags=re.MULTILINE)[1:]
    runes = []
    for section in sections:
        letters = re.sub("[^a-z]", "", section)
        letters = re.sub(r"(.)\1+", r"\1", letters)
        runes.append(tuple(ord(letter) - ord("a") for letter in letters))
    assert len(runes) == 50 and min(map(len, runes)) >= max(LENGTHS)
    return runes


def seeded(namespace, *parts):
    return random.Random("|".join((namespace, *(str(part) for part in parts))))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def design(index, namespace):
    runes = seeded(namespace, index, "runes").sample(range(50), len(NAMES))
    copy_rng = seeded(namespace, index, "copy")
    bodies = copy_rng.sample(range(len(NAMES)), 2)
    copies = {
        body: copy_rng.randrange(LENGTHS[body] - COPY_LAG - WIDTH + 1)
        for body in bodies
    }
    return runes, copies


def encode(source, charts):
    return tuple(charts[t % len(charts)][symbol] for t, symbol in enumerate(source))


def overwrite(source, start, lag):
    receiver = start + lag
    return source[:receiver] + source[start:start + WIDTH] + source[receiver + WIDTH:]


def draw_pair(runes, index, period, namespace, copy_lag=COPY_LAG):
    rune_ids, copies = design(index, namespace)
    if copy_lag != COPY_LAG:
        copy_rng = seeded(namespace, index, "copy", copy_lag)
        copies = {
            body: copy_rng.randrange(LENGTHS[body] - copy_lag - WIDTH + 1)
            for body in copies
        }
    chart_rng = seeded(namespace, index, "charts", period)
    charts = [chart_rng.sample(range(LABELS), LABELS) for _ in range(period or 1)]
    clean, copied, windows = [], [], []
    for body, (length, rune_id) in enumerate(zip(LENGTHS, rune_ids)):
        rune = runes[rune_id]
        window_rng = seeded(namespace, index, "windows", body)
        for attempt in range(1, WINDOW_CAP + 1):
            start = window_rng.randrange(len(rune) - length + 1)
            source = rune[start:start + length]
            clear = encode(source, charts)
            if not non_double(clear):
                continue
            with_copy = clear
            if body in copies:
                replaced = overwrite(source, copies[body], copy_lag)
                with_copy = encode(replaced, charts)
                if not non_double(with_copy):
                    continue
            clean.append(clear)
            copied.append(with_copy)
            windows.append((rune_id, start, attempt))
            break
        else:
            raise RuntimeError(f"UNKNOWN window cap: {namespace=} {index=} {period=} {body=}")
    return {
        "index": index,
        "period": period,
        "copy_lag": copy_lag,
        "copies": sorted(copies.items()),
        "charts": charts,
        "windows": windows,
        "clean": clean,
        "copy": copied,
    }
