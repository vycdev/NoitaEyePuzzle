"""Calibrate and test W207's fixed spelling-family diagnostic."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W128"))
from screen import ENDINGS, LETTERS, Token, VOWELS, digest, harmony, parse_word, source, utc, write


ENGLISH = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
ENGLISH_SHA = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W207"
RESULTS = ROOT / "results/work/W207"
MENU = (("KK", "K"), ("TT", "T"), ("PP", "P"), ("K", ""), ("T", "D"),
        ("P", "V"), ("NK", "NG"))
LABELS = tuple(f"{s}/{w or '∅'}" for s, w in MENU)
WEAK = (0, 2, 3)
ARMS = ("finnish", "ending", "grade", "english")
LENGTH = 1027
MIN_FAMILIES = 5
CUTS = (None, Fraction(1, 10), Fraction(1, 5), Fraction(1, 3),
        Fraction(1, 2), Fraction(2, 3), Fraction(1, 1))
SPLITS = {
    "calibration": (range(21, 26), 12, 207021, 0),
    "test": (range(26, 50), 32, 207026, 100),
}
TOKEN_RE = re.compile(r"[^\W\d_]+(?:[-'’‐‑][^\W\d_]+)*")


def english_source():
    if digest(ENGLISH) != ENGLISH_SHA:
        raise ValueError("unexpected PG5186 bytes")
    heading = re.compile(r"RUNE ([IVXLC]+)\.")
    lines = unicodedata.normalize("NFC", ENGLISH.read_text(encoding="utf-8-sig")).splitlines()
    rune, title = 0, False
    tokens = []
    for physical, line in enumerate(lines, 1):
        if line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        match = heading.fullmatch(line)
        if match:
            roman = match[1]
            assert (rune == 0) == (roman == "I")
            rune += 1
            title = True
            continue
        if not rune or not line.strip():
            continue
        if title:
            title = False
            continue
        upper = line.upper()
        for item in TOKEN_RE.finditer(upper):
            if all(letter in LETTERS for letter in item.group()):
                tokens.append(Token(rune, physical, item.start(), item.end(), item.group()))
    assert rune == 50
    return tokens


def by_rune(tokens):
    out = defaultdict(list)
    for token in tokens:
        out[token.rune].append(token)
    return out


def windows(tokens, length=LENGTH):
    positions = [0]
    for token in tokens:
        positions.append(positions[-1] + len(token.word))
    stops = {value: index for index, value in enumerate(positions)}
    for start, offset in enumerate(positions[:-1]):
        stop = stops.get(offset + length)
        if stop is not None:
            yield start, stop


def pack(candidates):
    packed = []
    for start, stop in candidates:
        index = bisect_left(packed, (start, stop))
        if index and packed[index - 1][1] > start:
            continue
        if index < len(packed) and packed[index][0] < stop:
            continue
        packed.insert(index, (start, stop))
    return packed


def paired_layout(finnish, english, runes, count, seed, length=LENGTH):
    def layouts(random_order):
        rng = random.Random(seed)
        pairs = []
        for rune in runes:
            arms = [list(windows(book[rune], length)) for book in (finnish, english)]
            for arm in arms:
                if random_order:
                    rng.shuffle(arm)
                else:
                    arm.sort(key=lambda pair: pair[1])
            fi, en = map(pack, arms)
            rng.shuffle(fi)
            rng.shuffle(en)
            pairs.extend((rune, a, b) for a, b in zip(fi, en))
        rng.shuffle(pairs)
        return pairs

    layout = layouts(True)
    fallback = len(layout) < count
    if fallback:
        layout = layouts(False)
    if len(layout) < count:
        raise ValueError(f"{len(layout)}/{count} matched disjoint windows at {length} letters")
    return layout[:count], fallback, len(layout)


@lru_cache(maxsize=None)
def edges_at(stem):
    """Include the virtual opposite, even if it is absent in this packet."""
    out = set()
    for index, (heavy, light) in enumerate(MENU):
        for surface, is_heavy in ((heavy, True), (light, False)):
            for offset in range(2, len(stem) - len(surface) - 1):
                end = offset + len(surface)
                left, right = stem[:offset], stem[end:]
                if stem[offset:end] == surface and left[-1] in VOWELS and right[0] in VOWELS:
                    out.add((left + heavy + right, left + light + right, index, left, right))
    return tuple(sorted(out))


def inventory(words):
    slots = [parse_word(word) for word in words]
    by_stem = defaultdict(dict)
    for position, parsed in enumerate(slots):
        if parsed:
            stem, side, role = parsed
            by_stem[stem].setdefault(role, position)
    return slots, by_stem


def train(tokens):
    _, by_stem = inventory([t.word for t in tokens if t.rune <= 20])
    support = defaultdict(set)
    for strong, roles in by_stem.items():
        if 1 not in roles:
            continue
        side = harmony(strong)
        for a, weak, alt, _, _ in edges_at(strong):
            if a != strong or weak not in by_stem:
                continue
            for role in WEAK:
                if role in by_stem[weak]:
                    support[side, alt, role].add((strong, weak))
    return {key: sorted(pairs) for key, pairs in sorted(support.items())}


def families(by_stem):
    parent = {stem: stem for stem in by_stem}

    def root(stem):
        while parent[stem] != stem:
            stem = parent[stem]
        return stem

    for stem in by_stem:
        for strong, weak, _, _, _ in edges_at(stem):
            if strong in parent and weak in parent:
                left, right = sorted((root(strong), root(weak)))
                parent[right] = left
    return {stem: root(stem) for stem in parent}


def score(words, licenses):
    slots, by_stem = inventory(words)
    roots = families(by_stem)
    per_alt = [set() for _ in MENU]
    witnesses = [dict() for _ in MENU]
    for strong, weak, alt, left, right in sorted({edge for stem in by_stem for edge in edges_at(stem)}):
        a = by_stem.get(strong, {})
        b = by_stem.get(weak, {})
        union = a.keys() | b.keys()
        if 1 not in union:
            continue
        stem = strong if strong in roots else weak
        root = roots[stem]
        _, side, _ = slots[next(iter((a or b).values()))]
        for role in WEAK:
            if role in union and (side, alt, role) in licenses:
                per_alt[alt].add(root)
                if 1 in a and role in b:
                    witness = (a[1], b[role], left, right, role)
                    witnesses[alt][root] = min(witness, witnesses[alt].get(root, witness))
    return {
        "opportunities": len(set().union(*per_alt)),
        "hits": len(set().union(*witnesses)),
        "alternations": [[len(a), len(b)] for a, b in zip(per_alt, witnesses)],
        "witnesses": [[LABELS[alt], root, *item] for alt, entries in enumerate(witnesses)
                      for root, item in sorted(entries.items())],
    }


def shuffle_words(words, mode, seed):
    slots, by_stem = inventory(words)
    roots = families(by_stem)
    groups = defaultdict(list)
    altered = list(words)
    rng = random.Random(seed)
    eligible = 0
    for index, parsed in enumerate(slots):
        if parsed:
            stem, side, role = parsed
            if mode == "ending":
                key = side, len(stem), len(ENDINGS[side][role])
            else:
                key = (roots[stem],)
            groups[key].append(index)
    for indices in groups.values():
        stems, sides, roles = zip(*(slots[index] for index in indices))
        if mode == "ending":
            if len({roots[stem] for stem in stems}) < 2:
                continue
            labels = list(roles)
        else:
            labels = list(stems)
        if len(set(labels)) > 1:
            eligible += len(indices)
        rng.shuffle(labels)
        for index, stem, side, role, label in zip(indices, stems, sides, roles, labels):
            swapped = (stem, label) if mode == "ending" else (label, role)
            altered[index] = swapped[0] + ENDINGS[side][swapped[1]]
            assert parse_word(altered[index]) == (swapped[0], side, swapped[1])
    assert sum(map(len, altered)) == sum(map(len, words))
    return altered, {"eligible": eligible, "changed": sum(a != b for a, b in zip(words, altered))}


def decision(entry, cutoff):
    count, hits = entry["opportunities"], entry["hits"]
    if count < MIN_FAMILIES:
        return "abstain"
    ok = hits > 0 if cutoff is None else Fraction(hits, count) >= cutoff
    return "pass" if ok else "fail"


def cutoff_table(packets):
    return [{arm: sum(decision(packet[arm], cutoff) == "pass" for packet in packets)
             for arm in ARMS} for cutoff in CUTS]


def select_cutoff(table, calibration_size):
    feasible = [i for i, row in enumerate(table) if max(row[a] for a in ARMS[1:])
                <= 2 * calibration_size // 32]
    if not feasible:
        return len(CUTS) - 1, "failed-control"
    if not any(table[i]["finnish"] for i in feasible):
        return feasible[0], "no-finnish-pass"
    return max(feasible, key=lambda i: (table[i]["finnish"], -sum(table[i][a] for a in ARMS[1:]), i)), "fit"


def grade_run(stage):
    started = utc()
    begin = time.monotonic()
    _, finnish_tokens = source()
    en, fi = by_rune(english_source()), by_rune(finnish_tokens)
    training = train(finnish_tokens)
    code = digest(HERE / "gradation.py")
    if stage == "test":
        frozen = json.loads((RESULTS / "calibration.json").read_text(encoding="utf-8"))
        if frozen["code_sha256"] != code:
            raise ValueError("code differs from calibration")
        selected = frozen["cutoff_index"]
    runes, count, seed, shift = SPLITS[stage]
    layout, fallback, available = paired_layout(fi, en, runes, count, seed)
    layouts, packets, bulk = [], [], []
    for index, (rune, fi_bounds, en_bounds) in enumerate(layout, 1):
        word_arrays = {
            "finnish": [t.word for t in fi[rune][slice(*fi_bounds)]],
            "english": [t.word for t in en[rune][slice(*en_bounds)]],
        }
        movement = {}
        for delta, mode in enumerate(("ending", "grade")):
            word_arrays[mode], movement[mode] = shuffle_words(
                word_arrays["finnish"], mode, 2071000 + shift + 2 * index + delta)
        assert all(sum(map(len, words)) == LENGTH for words in word_arrays.values())
        packet = {arm: score(word_arrays[arm], training) for arm in ARMS}
        packet["shuffle_movement"] = movement
        packets.append(packet)
        bulk.append(word_arrays)
        layouts.append([rune, list(fi_bounds), list(en_bounds)])
    output = {"stage": stage, "code_sha256": code, "started_utc": started,
              "layout": layouts, "fallback": fallback, "available_pairs": available,
              "training": [[*key, pairs] for key, pairs in training.items()],
              "cutoffs": [str(cut) if cut is not None else ">0" for cut in CUTS],
              "packets": packets}
    if stage == "calibration":
        table = cutoff_table(packets)
        selected, status = select_cutoff(table, count)
        output.update(calibration_passes=table, calibration_status=status)
    output["cutoff_index"] = selected
    output["decisions"] = {arm: Counter(decision(p[arm], CUTS[selected]) for p in packets)
                           for arm in ARMS}
    output["finished_utc"] = utc()
    output["seconds"] = round(time.monotonic() - begin, 4)
    write(BULK / f"{stage}_words.json", bulk)
    output["bulk_sha256"] = digest(BULK / f"{stage}_words.json")
    write(RESULTS / f"{stage}.json", output)
    print(stage, output["decisions"], "cutoff", output["cutoffs"][selected],
          "licenses", len(training), "seconds", output["seconds"])


if __name__ == "__main__":
    argp = argparse.ArgumentParser(description=__doc__)
    argp.add_argument("stage", choices=SPLITS)
    grade_run(argp.parse_args().stage)
