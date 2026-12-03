"""Finite source tests for equality and raw adjacency at fixed physical cuts."""

import hashlib
import json
import os
import random
import re
import signal
import subprocess
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from time import perf_counter

import copies
import trial

RECEIPT = trial.ROOT / "results/work/W198/source_checks.json"
SOURCE_DIR = trial.ROOT / "data/reference_texts"
EDITION = {"FI": "kalevala_finnish_pg7000.txt", "EN": "kalevala_english_pg5186.txt"}
SEED = 2026120319803
SOURCE_ALPHABET = {char: i for i, char in enumerate(trial.ALPHABET)}
DISK = {keyword: bytes(trial.keyed_chart(keyword).index(char) for char in trial.ALPHABET)
        for keyword in trial.KEYWORDS}
QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})
BINARY = trial.ROOT / "generated/work_W198/verify_source"
NATIVE_SOURCE = trial.ROOT / "scripts/work/W198/verify_source.cpp"


@dataclass(frozen=True)
class Wire:
    index: int
    glyph: int
    shift: int
    site: int


def get_source(language, raw):
    lines = raw.decode("utf-8-sig").splitlines()
    marker = r" +[A-ZÅÄÖ][a-zåäö]+ runo" if language == "FI" else r"RUNE [IVXLCDM]+\."
    headings = [i for i, line in enumerate(lines) if re.fullmatch(marker, line)]
    assert len(headings) == 50
    last = next(i for i in range(headings[-1], len(lines))
                if lines[i].startswith("*** END OF THE PROJECT GUTENBERG EBOOK") or lines[i] == "THE END")
    chapters = []
    for start, stop in zip(headings, headings[1:] + [last]):
        body = [line.strip() for line in lines[start + 1:stop] if line.strip()]
        if language == "EN":
            assert body[0].isupper()
            body = body[1:]
        chapters.append(" ".join(body))
    return chapters, [i + 1 for i in headings], last + 1


def normalize(text, spaced):
    text = unicodedata.normalize("NFC", text).upper().translate(QUOTES)
    alphabet = trial.ALLOWED if spaced else frozenset(trial.ALPHABET_HEAD.strip())
    kept = "".join(char for char in text if char in alphabet)
    return re.sub(r" +", " ", kept).strip() if spaced else kept


def integers(text):
    return bytes(SOURCE_ALPHABET[char] for char in text)


def bits(flags):
    packed = bytearray()
    block, shift = 0, 0
    for flag in flags:
        block |= flag << shift
        shift += 1
        if shift == 8:
            packed.append(block)
            block, shift = 0, 0
    if shift:
        packed.append(block)
    return int.from_bytes(packed, "little")


def popcount(value):
    return bin(value).count("1")


class SourceRun:
    def __init__(self, text):
        self.text = text
        self.raw = integers(text)
        self.same = {}
        self.symbols, self.deltas = {}, {}
        for word, chart in DISK.items():
            keyed = [chart[cell] for cell in self.raw]
            self.symbols[word] = self.masks_by_value(keyed)
            self.deltas[word] = self.masks_by_value([(right - left) % 83 for left, right in zip(keyed, keyed[1:])])

    @staticmethod
    def masks_by_value(values):
        masks = [bytearray((len(values) + 7) // 8) for _ in range(83)]
        for index, value in enumerate(values):
            masks[value][index // 8] |= 1 << (index % 8)
        return [int.from_bytes(mask, "little") for mask in masks]

    def equality(self, gap):
        if gap not in self.same:
            self.same[gap] = bits(u == v for u, v in zip(self.raw, self.raw[gap:]))
        return self.same[gap]

    def delta(self, keyword, difference):
        return self.deltas[keyword][difference]

    def symbol(self, keyword, slot):
        return self.symbols[keyword][slot]


def wire_panel(panel, raw, mode, sign):
    cells = copies.cells_by_body({panel: raw}, mode)[panel]
    wires = [Wire(-1, raw[0][0], 0, -1)]  # Raw frame, before the body.
    for glyph, cell in zip(trial.flatten(trial.body_rows(raw)), cells):
        if cell is None:
            wires.append(Wire(-1, glyph, 0, -1))
        else:
            wires.append(Wire(cell.payload_index, cell.glyph, sign * cell.indicator, cell.site[1]))
    assert len(wires) == sum(map(len, raw))
    return wires


def shape_events(wires):
    spans = defaultdict(list)
    for wire in wires:
        if wire.index >= 0:
            spans[wire.site].append(wire)
    return [(u.index, v.index, u.glyph == v.glyph) for sites in spans.values() for u, v in combinations(sites, 2)]


def geometry_events(wires):
    return [(u.index, v.index) for u, v in zip(wires, wires[1:]) if u.index >= 0 and u.site == v.site]


def bit_minimum(events, valid):
    # Sum Boolean masks into binary digit planes at every candidate offset.
    planes, prohibited = [], 0
    for occurrence in events:
        carry = occurrence & valid
        prohibited |= carry
        for i, digit in enumerate(planes):
            if not carry:
                break
            planes[i] = digit ^ carry
            carry &= digit
        if carry:
            planes.append(carry)
    legal = valid & ~prohibited
    minimum = 0
    for i, digit in reversed(list(enumerate(planes))):
        subset = valid & ~digit
        if subset:
            valid = subset
        else:
            minimum |= 1 << i
    return legal, minimum


def literal_masks(run, wires, keyword, full):
    for u, v in zip(wires, wires[1:]):
        if u.index < 0 and v.index < 0:
            yield full if u.glyph == v.glyph else 0
        elif u.index < 0:
            yield run.symbol(keyword, (u.glyph - v.shift) % 83) >> v.index
        elif v.index < 0:
            yield run.symbol(keyword, (v.glyph - u.shift) % 83) >> u.index
        else:
            assert v.index == u.index + 1
            yield run.delta(keyword, (u.shift - v.shift) % 83) >> u.index


def shape_masks(run, by_position, windows):
    eligible = (1 << windows) - 1
    first_zero = None
    for i, relations in enumerate(by_position):
        for u, v, equal in relations:
            match = run.equality(v - u) >> u
            eligible &= match if equal else ~match
            if not eligible:
                break
        if not eligible:
            first_zero = i + 1
            break
    return eligible, first_zero


def count_and_first(mask, runo):
    return popcount(mask), [runo, (mask & -mask).bit_length() - 1] if mask else None


def direct_doubles(text, raw, keyword, sign, mode):
    projected = trial.decode(raw, keyword, sign, mode)
    chunks = []
    offset = 0
    for row in projected:
        chunks.append(text[offset:offset + len(row)])
        offset += len(row)
    assert offset == len(text)
    ciphertext = trial.flatten(trial.replay.reencrypt(raw, chunks, keyword, sign, mode))
    return sum(a == b for a, b in zip(ciphertext, ciphertext[1:]))


def native_audit(runs, length, variants):
    # Give the independent vector implementation the raw wires and chapter ranks.
    # It builds the pair tests and reports all per-chapter numbers itself.
    body = [f"{length} {len(variants)} {len(runs)}\n".encode("ascii")]
    for (keyword, _), wires in variants.items():
        body.append((" ".join(str(rank) for rank in DISK[keyword]) + "\n").encode("ascii"))
        body.append((f"{len(wires)}\n" + "".join(f"{w.index} {w.glyph} {w.shift} {w.site}\n" for w in wires)).encode("ascii"))
    ascii_ranks = bytes(i + 33 if i < 83 else 0 for i in range(256))
    body.extend(run.raw.translate(ascii_ranks) + b"\n" for run in runs)
    result = subprocess.run([str(BINARY)], input=b"".join(body), stdout=subprocess.PIPE, check=True, timeout=120)
    rows = [list(map(int, row.split())) for row in result.stdout.splitlines()]
    assert len(rows) == len(runs)
    return iter(rows)


def study_panel(runs, mode, panel, raw, rng):
    variants = {(keyword, sign): wire_panel(panel, raw, mode, sign) for keyword in trial.KEYWORDS for sign in trial.SIGNS}
    wire = variants[trial.KEYWORDS[0], 1]
    length = max(entry.index for entry in wire) + 1
    geo = geometry_events(wire)
    shapes = shape_events(wire)
    endpoints = [[] for _ in range(length)]
    for u, v, equal in shapes:
        endpoints[v].append((u, v, equal))

    result = {"payload_length": length, "geometry_edges": len(geo), "shape_comparisons": len(shapes),
              "windows": 0, "geometry_legal": 0, "geometry_minimum": length, "shape_legal": 0,
              "first_shape_survivor": None, "impossible_prefix": 0, "literal": {}}
    for word, sign in variants:
        result["literal"][f"{word}/{sign:+d}"] = {"legal": 0, "minimum": len(wire), "first": None}
    eligible = [(i, run) for i, run in enumerate(runs, 1) if len(run.raw) >= length]
    intervals = [(i, len(run.raw) - length + 1) for i, run in eligible]
    assert intervals
    audit = native_audit([run for _, run in eligible], length, variants)
    boundaries = [(intervals[0][0], 0), (intervals[-1][0], intervals[-1][1] - 1)]
    for _ in range(22):
        r, count = rng.choice(intervals)
        boundaries.append((r, rng.randrange(count)))
    for runo, windows in intervals:
        run = runs[runo - 1]
        result["windows"] += windows
        mask = (1 << windows) - 1
        geo_mask, minimum = bit_minimum((run.equality(v - u) >> u for u, v in geo), mask)
        geometry_legal = popcount(geo_mask)
        result["geometry_legal"] += geometry_legal
        result["geometry_minimum"] = min(result["geometry_minimum"], minimum)

        survivor_mask, impossible_prefix = shape_masks(run, endpoints, windows)
        count, first = count_and_first(survivor_mask, runo)
        native_values = [geometry_legal, minimum, count, impossible_prefix or 0, first[1] if first else -1]
        result["shape_legal"] += count
        if first and result["first_shape_survivor"] is None:
            result["first_shape_survivor"] = first
        if impossible_prefix is not None:
            result["impossible_prefix"] = max(result["impossible_prefix"], impossible_prefix)

        for (word, sign), case_wires in variants.items():
            literal_mask, minimum = bit_minimum(literal_masks(run, case_wires, word, mask), mask)
            count, first = count_and_first(literal_mask, runo)
            native_values.extend((count, minimum, first[1] if first else -1))
            out = result["literal"][f"{word}/{sign:+d}"]
            out["legal"] += count
            out["minimum"] = min(out["minimum"], minimum)
            if first and out["first"] is None:
                out["first"] = first
                assert direct_doubles(run.text[first[1]:first[1] + length], raw, word, sign, mode) == 0
            for _, start in (case for case in boundaries if case[0] == runo):
                window = run.text[start:start + length]
                doubles = direct_doubles(window, raw, word, sign, mode)
                assert (doubles == 0) == bool(literal_mask & (1 << start))
                assert doubles >= minimum
        assert native_values == next(audit)

    if result["shape_legal"]:
        result["impossible_prefix"] = None
    return result


def qualification(rng):
    checks = Counter()
    for case in range(48):
        word, sign, mode = trial.MENU[case % len(trial.MENU)]
        chart = trial.replay.disk(word)
        for fault in (False, True):
            # Use a fixed raw layout and construct both legal and illegal text paths.
            raw = ((63, 23, 36, 1, 13, 28), (54, 42, 2, 34, 26, 1, 28), (11, 6, 8, 63), (4, 17, 26, 15, 70))
            wires = wire_panel("synthetic", raw, mode, sign)
            payload = [entry for entry in wires if entry.index >= 0]
            previous = None
            encoded = []
            for j, entry in enumerate(wires):
                following_fixed = wires[j + 1].glyph if j + 1 < len(wires) and wires[j + 1].index < 0 else None
                if entry.index < 0:
                    glyph = entry.glyph
                else:
                    glyph = rng.choice([rank for rank in range(83) if rank not in (previous, following_fixed)])
                    encoded.append(glyph)
                previous = glyph
            if fault:
                u, v = geometry_events(wires)[0]
                assert payload[u].shift == payload[v].shift
                encoded[v] = encoded[u]
            source = "".join(chart[(glyph - wire.shift) % 83] for glyph, wire in zip(encoded, payload))
            run = SourceRun(source)
            mask, minimum = bit_minimum(literal_masks(run, wires, word, 1), 1)
            direct = direct_doubles(source, raw, word, sign, mode)
            assert bool(mask) == (not fault) and direct == minimum
            native = next(native_audit([run], len(source), {(word, sign): wires}))
            assert native[5:] == [int(not fault), minimum, -1 if fault else 0]
            checks["literal"] += 1

        source = "".join(rng.choices(trial.ALPHABET[:16], k=len(payload)))
        source = source[0] * 2 + source[2:]
        chunks = []
        cursor = 0
        for fragment in trial.decode(raw, word, sign, mode):
            chunks.append(source[cursor:cursor + len(fragment)])
            cursor += len(fragment)
        planted = trial.replay.reencrypt(raw, chunks, word, sign, mode)
        shape = shape_events(wire_panel("synthetic", planted, mode, sign))
        endpoints = [[] for _ in source]
        for u, v, equal in shape:
            endpoints[v].append((u, v, equal))
        for fault in (False, True):
            variant = source if not fault else source[0] + chart[(chart.index(source[1]) + 1) % 83] + source[2:]
            carrier = SourceRun(variant)
            shape_mask, _ = shape_masks(carrier, endpoints, 1)
            native = next(native_audit([carrier], len(variant), {(word, sign): wire_panel("synthetic", planted, mode, sign)}))
            assert native[2] == int(not fault)
            assert bool(shape_mask) == (not fault)
            checks["shape"] += 1
    return dict(checks)


def main():
    signal.alarm(600)
    start = perf_counter()
    environment = dict(os.environ, TMPDIR=str(BINARY.parent) + "/")
    subprocess.run(["clang++", "-std=c++17", "-O3", str(NATIVE_SOURCE), "-o", str(BINARY)],
                   check=True, env=environment, timeout=60)
    rng = random.Random(SEED)
    controls = qualification(rng)
    panels = trial.load_csv(trial.CSV.read_bytes())
    inputs, results = {}, {}
    for language, file in EDITION.items():
        data = (SOURCE_DIR / file).read_bytes()
        chapters, headings, end = get_source(language, data)
        inputs[language] = {"file": file, "sha256": hashlib.sha256(data).hexdigest(), "headings": headings, "end_line": end}
        for spaced in (False, True):
            name = f"{language}/{'spaced' if spaced else 'letters'}"
            runs = [SourceRun(normalize(chapter, spaced)) for chapter in chapters]
            results[name] = {"characters": sum(len(run.raw) for run in runs), "modes": {}}
            for mode in trial.MODES:
                results[name]["modes"][mode] = {panel: study_panel(runs, mode, panel, raw, rng) for panel, raw in panels.items()}
    receipt = {"seed": SEED, "controls": controls, "inputs": inputs, "results": results, "seconds": perf_counter() - start}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": controls, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
