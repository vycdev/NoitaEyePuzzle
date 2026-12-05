"""Draw W328 packets, calibrate the two thresholds, and score held-out layouts."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
import hashlib
import importlib.util
from itertools import accumulate
import json
from pathlib import Path
import random
import re
import subprocess
import time
import unicodedata

from metre import ALPHABET, PARSERS, SEPARATORS, scan, syllabify


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W328"
GENERATED = ROOT / "generated/work_W328"
VERSE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
PROSE = ROOT / "data/raw/gutenberg_45046_finnish.txt"
NOTE = ROOT / "notes/work/WORK_W328.md"
WORD = re.compile(r"[a-zåäö]+(?:['-][a-zåäö]+)*")
SIZE = 48
ARMS = ("true", "prose", "shifted", "eight")
FOLDS = {
    "calibration": (range(1, 17), range(1, 26)),
    "holdout": (range(26, 51), range(26, 51)),
}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def fingerprint(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        handle.write("\n")


def rng(role):
    digest = hashlib.sha256(f"W328|{role}".encode("ascii")).digest()
    return random.Random(int.from_bytes(digest, "big"))


def tokenize(raw):
    return tuple(WORD.findall(unicodedata.normalize("NFC", raw.lower()).replace("’", "'")))


def letters(word):
    return "".join(char for char in word if char not in SEPARATORS)


def positions(words):
    return tuple(accumulate((len(letters(word)) for word in words), initial=0))


def verse_runes():
    spec = importlib.util.spec_from_file_location("w150_prepare", HERE.parent / "W150/prepare.py")
    parent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parent)
    raw = VERSE.read_text(encoding="utf-8-sig")
    raw_lines = raw.splitlines()
    runes = parent.verse("FI", raw)
    return {
        num: [(physical, tokenize(raw_lines[physical - 1])) for physical, words in lines if words]
        for num, lines in runes.items()
    }


@dataclass(frozen=True)
class Paragraph:
    story: int
    source_line: int
    words: tuple
    ends: tuple
    index: dict


def prose_paragraphs():
    raw = PROSE.read_text(encoding="utf-8-sig").splitlines()
    headings = [(i, int(line.strip()[:-1])) for i, line in enumerate(raw)
                if re.fullmatch(r"[1-9][0-9]*\.", line.rstrip())]
    assert [num for _, num in headings] == list(range(1, 51))
    footer = next(i for i, line in enumerate(raw) if line.startswith("End of Project Gutenberg"))
    for (start, story), (end, _) in zip(headings, headings[1:] + [(footer, None)]):
        paragraphs = []
        first = None
        for line_num in range(start + 1, end + 1):
            if line_num < end and raw[line_num].strip():
                if first is None:
                    first = line_num
            elif first is not None:
                paragraphs.append((first, raw[first:line_num]))
                first = None
        for first, paragraph in paragraphs[1:]:
            if any(line[0].isspace() for line in paragraph):
                continue
            words = tokenize(" ".join(paragraph))
            ends = positions(words)
            if len(words) >= 4:
                yield Paragraph(story, first + 1, words, ends, {
                    pos: i for i, pos in enumerate(ends)
                })


def sample_verse(runes, numbers, phase):
    starts = [(rune, i) for rune in numbers for i in range(len(runes[rune]) - 3)]
    rng(f"{phase}|verse").shuffle(starts)
    taken = set()
    for rune, i in starts:
        block = runes[rune][i:i + 4]
        physical = {line for line, _ in block}
        if taken.isdisjoint(physical):
            yield rune, block
            taken.update(physical)


def closest_cuts(ends, targets):
    """Minimize the three coordinate deviations for one support."""
    # A state is (cost, cut tuple), so ties preserve lexicographic order.
    previous = [(0, ())] * len(ends)
    for number, target in enumerate(targets, 1):
        layer = [None] * len(ends)
        best = None
        for i in range(number, len(ends) - 1):
            candidate = previous[i - 1]
            if candidate is not None and (best is None or candidate < best):
                best = candidate
            if best is not None:
                layer[i] = (best[0] + abs(ends[i] - target), best[1] + (ends[i],))
        previous = layer
    return min(state for state in previous if state is not None)


def sample_prose(paragraphs, targets, used, randomizer):
    width = targets[-1]
    matches = []
    for paragraph in paragraphs:
        blocked = used.get(paragraph.source_line, ())
        for start, offset in enumerate(paragraph.ends):
            end = paragraph.index.get(offset + width)
            if (end is not None and end - start >= 4
                    and all(end <= lo or start >= hi for lo, hi in blocked)):
                matches.append((paragraph, start, end))
    if not matches:
        raise ValueError(f"No non-overlapping prose support for width {width}")
    paragraph, start, end = randomizer.choice(matches)
    used.setdefault(paragraph.source_line, []).append((start, end))
    words = paragraph.words[start:end]
    error, cuts = closest_cuts(positions(words), targets[1:-1])
    origin = [paragraph.story, paragraph.source_line, start, end]
    return words, (0, *cuts, width), origin, error, len(matches)


def chart():
    labels = list(range(len(ALPHABET)))
    rng("chart").shuffle(labels)
    return dict(zip(ALPHABET, labels))


def encode(words, mapping):
    glyphs = []
    sidecar = []
    for word in words:
        lo = len(glyphs)
        marks = []
        for char in word:
            if char in SEPARATORS:
                marks.append((len(glyphs) - lo, char))
            else:
                glyphs.append(mapping[char])
        sidecar.append((lo, len(glyphs), marks))
    return {"glyphs": glyphs, "sidecar": sidecar}


def recover_word(glyphs, span, inverse):
    lo, hi, marks = span
    result = [inverse[glyph] for glyph in glyphs[lo:hi]]
    for offset, char in reversed(marks):
        result.insert(offset, char)
    return "".join(result)


def restore(encoded, mapping):
    inverse = {label: char for char, label in mapping.items()}
    return [recover_word(encoded["glyphs"], span, inverse) for span in encoded["sidecar"]]


def score_layout(encoded, cuts, mapping):
    """Score the same partition under both rules and retain all changed words."""
    words = restore(encoded, mapping)
    ends = positions(words)
    assert cuts[0] == 0 and cuts[-1] == len(encoded["glyphs"]) == ends[-1]
    rows = []
    for lo, hi in zip(cuts, cuts[1:]):
        left = bisect_left(ends, lo)
        right = bisect_right(ends, hi) - 1
        intact = words[left:right]
        partial = (ends[left] != lo or ends[right] != hi)
        sensitive = []
        for index, word in enumerate(intact, left):
            old = syllabify(word, "older")
            new = syllabify(word, "open")
            if old != new:
                sensitive.append([index, word, [unit.text for unit in old],
                                  [unit.text for unit in new]])
        rows.append({
            "range": [lo, hi], "partial": partial,
            "scores": {parser: scan(intact, parser, partial) for parser in PARSERS},
            "sensitive": sensitive,
        })
    return rows


def layout(verse, prose, phase, mapping):
    rng_prose = rng(f"{phase}|prose")
    used = {}
    for rune, block in verse:
        word_lines = [words for _, words in block]
        verse_words = tuple(word for words in word_lines for word in words)
        word_cuts = tuple(accumulate(map(len, word_lines), initial=0))
        boundaries = positions(verse_words)
        true = tuple(boundaries[cut] for cut in word_cuts)
        width = true[-1]
        assert all(word_lines)
        prose_words, prose_cuts, origin, error, choices = sample_prose(
            prose, true, used, rng_prose
        )
        cuts = {"true": true, "prose": prose_cuts}
        if phase != "calibration":
            cuts.update({
                "shifted": (0, *(boundaries[i + 1] for i in word_cuts[1:-1]), width),
                "eight": (*range(0, width, 8), width),
            })
        yield {
            "verse_origin": [rune, [physical for physical, _ in block]],
            "prose_origin": origin,
            "prose_cut_error": error,
            "eligible_prose_supports": choices,
            "true_cuts": true,
            "cuts": cuts,
            "verse": encode(verse_words, mapping),
            "prose": encode(prose_words, mapping),
        }


def total(rows, parser):
    return sum(len(row["scores"][parser]["failed"]) for row in rows)


def calibration_thresholds(scores):
    return {parser: sorted(row[parser]["prose"] for row in scores)[2] - 1
            for parser in PARSERS}


def evaluate(phase, thresholds):
    clock = time.monotonic()
    runes = verse_runes()
    rune_ids, story_ids = FOLDS[phase]
    chosen = sample_verse(runes, rune_ids, phase)
    paragraphs = [para for para in prose_paragraphs() if para.story in story_ids]
    mapping = chart()
    packets = [packet for _, packet in zip(range(SIZE), layout(chosen, paragraphs, phase, mapping))]
    assert len(packets) == SIZE
    scans = [
        {arm: score_layout(packet["prose" if arm == "prose" else "verse"], cuts, mapping)
         for arm, cuts in packet["cuts"].items()}
        for packet in packets
    ]
    totals = [{parser: {arm: total(rows, parser) for arm, rows in arms.items()}
               for parser in PARSERS} for arms in scans]
    if phase == "calibration":
        thresholds = calibration_thresholds(totals)
    receipt = {"phase": phase, "thresholds": thresholds, "cases": []}
    for packet, arms, scores in zip(packets, scans, totals):
        receipt["cases"].append({
            "verse_origin": packet["verse_origin"], "prose_origin": packet["prose_origin"],
            "prose_cut_error": packet["prose_cut_error"],
            "eligible_prose_supports": packet["eligible_prose_supports"],
            "true_cuts": packet["true_cuts"], "cuts": packet["cuts"],
            "totals": scores, "scans": arms,
        })
    receipt["passes"] = {
        parser: {arm: sum(score[parser][arm] <= thresholds[parser] for score in totals)
                 for arm in scans[0]} for parser in PARSERS
    }
    receipt["histograms"] = {
        parser: {arm: dict(sorted(Counter(score[parser][arm] for score in totals).items()))
                 for arm in scans[0]} for parser in PARSERS
    }
    if phase == "holdout":
        receipt["eight_rate_matched_passes"] = {
            parser: sum(4 * score[parser]["eight"] <= thresholds[parser] * len(arms["eight"])
                        for score, arms in zip(totals, scans))
            for parser in PARSERS
        }
        receipt["qualified"] = all(
            passed["true"] >= 36 and max(passed[arm] for arm in ARMS[1:]) <= 4
            and 10 * (passed["true"] - passed["shifted"]) >= SIZE
            for passed in receipt["passes"].values()
        )
    write_json(GENERATED / f"{phase}_packets.json", {"mapping": mapping, "packets": packets})
    receipt["packet_file"] = fingerprint(GENERATED / f"{phase}_packets.json")
    receipt["complete_utc"] = utc()
    receipt["wall_s"] = round(time.monotonic() - clock, 6)
    write_json(RESULTS / f"{phase}.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "cases"}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "calibration", "holdout"))
    args = parser.parse_args()
    freeze_path = RESULTS / "freeze.json"
    code_files = (HERE / "metre.py", HERE / "screen.py", HERE / "replay.py",
                  HERE.parent / "W150/prepare.py", HERE.parent / "W012/screen.py")
    paths = (VERSE, PROSE, *code_files)
    hashes = {str(path.relative_to(ROOT)): fingerprint(path) for path in paths}
    if args.stage == "freeze":
        write_json(freeze_path, {"utc": utc(), "inputs_and_code": hashes,
                                 "protocol_note_before_results": fingerprint(NOTE)})
    else:
        freeze = read_json(freeze_path)
        assert freeze["inputs_and_code"] == hashes
        thresholds = None
        if args.stage == "holdout":
            thresholds = read_json(RESULTS / "calibration.json")["thresholds"]
        evaluate(args.stage, thresholds)


if __name__ == "__main__":
    main()
