"""Generate W150 glyph packets and retain their new synthetic answers separately."""

import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GENERATED = ROOT / "generated/work_W150"
RESULTS = ROOT / "results/work/W150"
CORPUS = {
    "EN": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
ALPHABET = {"EN": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "FI": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"}
HEADINGS = {"EN": r"RUNE [IVXL]+\.", "FI": r"(?:  |    )[A-ZÅÄÖ]+ RUNO"}
ARMS = ("units", "omissions", "renamed", "wrong")
CASES = 16
WIDTH = 20
TRAINING = 6


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        file.write("\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rng(edition, case, role, cohort="primary"):
    seed = sha(f"W150|{cohort}|{edition}|{case}|{role}".encode())
    return random.Random(int(seed, 16))


def capacity(edition):
    return [3] * 26 if edition == "EN" else [3] * 25 + [2] * 4


def verse(edition, text):
    spec = importlib.util.spec_from_file_location("w012", HERE.parent / "W012/screen.py")
    w012 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w012)
    body, markers = w012.book_body(text)
    word = re.compile(f"[{ALPHABET[edition]}]+")
    lines = body.splitlines()
    headings = [i for i, line in enumerate(lines) if re.fullmatch(HEADINGS[edition], line.rstrip())]
    end = lines.index("EPILOGUE") if edition == "EN" else len(lines)
    assert len(headings) == 50 and end > headings[-1]
    result = {}
    for number, (first, last) in enumerate(zip(headings, headings[1:] + [end]), 1):
        first += 1
        if edition == "EN":
            first = next(i for i in range(first, last) if word.search(lines[i])) + 1
        result[number] = [(markers[0] + i + 1, tuple(word.findall(lines[i])))
                          for i in range(first, last)]
    return result


def independent_verse(edition, text):
    """Check physical line attribution with a streaming parser and character tokenizer."""
    expected = frozenset(ALPHABET[edition])
    active = False
    rune = 0
    before_title = False
    result = {}
    for number, raw in enumerate(text.splitlines(), 1):
        if raw.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "):
            active = True
            continue
        if raw.startswith("*** END OF THE PROJECT GUTENBERG EBOOK "):
            break
        if not active:
            continue
        line = unicodedata.normalize("NFC", unicodedata.normalize("NFC", raw).upper())
        trimmed = line.rstrip()
        if edition == "EN":
            tail = trimmed.removeprefix("RUNE ").removesuffix(".")
            heading = (trimmed == f"RUNE {tail}." and bool(tail)
                       and set(tail) <= set("IVXL"))
            if trimmed == "EPILOGUE":
                break
        else:
            fields = trimmed.split()
            heading = (len(fields) == 2 and fields[-1] == "RUNO"
                       and len(trimmed) - len(trimmed.lstrip()) in (2, 4)
                       and set(fields[0]) <= expected)
        if heading:
            rune += 1
            result[rune] = []
            before_title = edition == "EN"
            continue
        if not rune:
            continue
        words = []
        start = None
        for i, letter in enumerate(line + " "):
            if letter in expected and start is None:
                start = i
            elif letter not in expected and start is not None:
                words.append(line[start:i])
                start = None
        if before_title:
            before_title = not words
            continue
        result[rune].append((number, tuple(words)))
    assert rune == 50
    return result


def inventory(edition, runes):
    counts = {2: Counter(), 3: Counter()}
    for rune in range(1, 26):
        for _, words in runes[rune]:
            for word in words:
                for size, by_unit in counts.items():
                    by_unit.update(word[i:i + size] for i in range(len(word) - size + 1))
    ranked = {size: iter(sorted(by_unit, key=lambda unit: (-by_unit[unit], unit)))
              for size, by_unit in counts.items()}
    result = list(ALPHABET[edition])
    while len(result) < 83:
        size = 2 + (len(result) - len(ALPHABET[edition])) % 2
        result.append(next(ranked[size]))
    return result


def segment(word, units):
    pieces = []
    position = 0
    while position < len(word):
        for size in (3, 2, 1):
            piece = word[position:position + size]
            if len(piece) == size and piece in units:
                pieces.append(piece)
                position += size
                break
        else:
            raise ValueError(f"No unit at {position} in {word}")
    return pieces


@dataclass(frozen=True)
class Crib:
    rune: int
    start: int
    stop: int
    first_line: int
    last_line: int
    units: tuple

    @property
    def location(self):
        return [self.rune, self.start, self.stop, self.first_line, self.last_line]


def late_book(runes, ordered_units):
    source = {}
    candidates = []
    units = frozenset(ordered_units)
    for rune in range(26, 51):
        lines = runes[rune]
        by_line = [tuple(piece for word in words for piece in segment(word, units))
                   for _, words in lines]
        flat = tuple(piece for line_units in by_line for piece in line_units)
        unit_offsets = list(accumulate((len(pieces) for pieces in by_line), initial=0))
        char_offsets = list(accumulate((len(piece) for piece in flat), initial=0))
        text = "".join(flat)
        assert text == "".join(word for _, words in lines for word in words)
        starts = [(i, char_offsets[unit_offsets[i]]) for i, parts in enumerate(by_line) if parts]
        source[rune] = (text, starts, lines)
        last_line = 0
        for i, start in starts:
            end_unit = unit_offsets[i] + WIDTH
            pieces = flat[unit_offsets[i]:end_unit]
            if len(pieces) != WIDTH or any(a == b for a, b in zip(pieces, pieces[1:])):
                continue
            while unit_offsets[last_line + 1] < end_unit:
                last_line += 1
            candidates.append(Crib(rune, start, char_offsets[end_unit],
                                   lines[i][0], lines[last_line][0], pieces))
    return source, candidates


def overlapping(start, stop, intervals):
    return any(start < high and low < stop for low, high in intervals)


def choose_cribs(candidates, taken, generator):
    selected = []
    for _ in range(8):
        choices = [candidate for candidate in candidates
                   if not overlapping(candidate.start, candidate.stop, taken[candidate.rune])]
        crib = generator.choice(choices)
        selected.append(crib)
        taken[crib.rune].append((crib.start, crib.stop))
    return selected


def chart(generator):
    labels = list(range(83))
    generator.shuffle(labels)
    return labels


def wrong_crib(crib, lengths, source, taken, generator):
    text, starts, lines = source[crib.rune]
    plain = "".join(crib.units)
    offsets = list(accumulate(lengths, initial=0))
    width = offsets[-1]
    choices = []
    for line, start in starts:
        stop = start + width
        if stop > len(text) or overlapping(start, stop, taken[crib.rune]):
            continue
        if text[start:stop] != plain:
            choices.append((line, start))
    line, start = generator.choice(choices)
    stop = start + width
    last = max(i for i, offset in starts if offset < stop)
    taken[crib.rune].append((start, stop))
    blocks = [text[start + a:start + b] for a, b in zip(offsets, offsets[1:])]
    return blocks, [crib.rune, start, stop, lines[line][0], lines[last][0]]


def generate_case(edition, index, units, cribs, source):
    unit_chart = chart(rng(edition, index, "unit-chart"))
    unit_key = dict(zip(units, unit_chart))
    hom_chart = chart(rng(edition, index, "omission-chart"))
    alias_cap = capacity(edition)
    offsets = list(accumulate(alias_cap, initial=0))
    aliases = {letter: hom_chart[a:b] for letter, a, b in zip(ALPHABET[edition], offsets, offsets[1:])}
    arms = {arm: [] for arm in ARMS}
    wrong_taken = {rune: [] for rune in source}
    for crib in cribs:
        wrong_taken[crib.rune].append((crib.start, crib.stop))
    for i, crib in enumerate(cribs):
        base = list(crib.units)
        plain = "".join(base)
        glyphs = [unit_key[unit] for unit in base]
        arms["units"].append(dict(glyphs=glyphs, blocks=base, location=crib.location))

        omitted = rng(edition, index, f"omission-window-{i}")
        cuts = list(map(len, base))
        omitted.shuffle(cuts)
        offsets = list(accumulate(cuts, initial=0))
        blocks = [plain[a:b] for a, b in zip(offsets, offsets[1:])]
        emitted = []
        omission_glyphs = []
        previous = -1
        for block in blocks:
            offset = omitted.randrange(len(block))
            options = [glyph for glyph in aliases[block[offset]] if glyph != previous]
            previous = omitted.choice(options)
            emitted.append(offset)
            omission_glyphs.append(previous)
        arms["omissions"].append(dict(glyphs=omission_glyphs, blocks=blocks,
                                      emission=emitted, location=crib.location))

        rename = chart(rng(edition, index, f"rename-window-{i}"))
        arms["renamed"].append(dict(glyphs=[rename[glyph] for glyph in glyphs],
                                    blocks=base, rename=rename, location=crib.location))
        wrong, location = wrong_crib(crib, list(map(len, base)), source, wrong_taken,
                                     rng(edition, index, f"wrong-window-{i}"))
        arms["wrong"].append(dict(glyphs=glyphs, blocks=wrong, location=location))

    return arms, {"units": unit_key, "omissions": aliases}


def prepare():
    corpus_receipts = {}
    for edition, path in CORPUS.items():
        data = (ROOT / path).read_bytes()
        text = data.decode("utf-8-sig")
        runes = verse(edition, text)
        assert runes == independent_verse(edition, text), edition
        units = inventory(edition, runes)
        source, candidates = late_book(runes, units)
        corpus_receipts[edition] = dict(path=path, sha256=sha(data), bytes=len(data),
                                        candidates=len(candidates), inventory=units)
        public = []
        private = []
        taken = {rune: [] for rune in source}
        for index in range(CASES):
            cribs = choose_cribs(candidates, taken, rng(edition, index, "source"))
            arms, keys = generate_case(edition, index, units, cribs, source)
            for arm, windows in arms.items():
                public_windows = [
                    dict(glyphs=window["glyphs"], length=sum(map(len, window["blocks"])),
                         source="".join(window["blocks"]) if i < TRAINING else None)
                    for i, window in enumerate(windows)
                ]
                public.append(dict(case=index, arm=arm, windows=public_windows))
                private.append(dict(case=index, arm=arm, windows=windows,
                                    key=keys.get(arm)))
        shared = dict(edition=edition, units=units, capacity=capacity(edition))
        write(GENERATED / f"primary_{edition}_input.json", dict(shared, packets=public))
        write(GENERATED / f"primary_{edition}_answer.json", dict(shared, packets=private))
    write(GENERATED / "primary_inputs.json", dict(time=utc(), corpora=corpus_receipts))


if __name__ == "__main__":
    prepare()
