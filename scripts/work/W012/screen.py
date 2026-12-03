"""Count exact boundary-to-boundary corpus patterns for four fixed Eye windows."""

import csv
import hashlib
import io
import json
import platform
import random
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from tier1_numeric_isomorphs import pattern_and_order

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
WORDS = re.compile(f"[{ALPHABET}]+")
CORPORA = {
    "EN": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
PASSAGES = {
    8: (("east4", 71, 97), ("west4", 74, 100)),
    10: (("east4", 60, 85), ("east5", 61, 86)),
    14: (("west4", 71, 96), ("east5", 69, 94)),
    17: (("west4", 37, 62), ("east5", 36, 61)),
}
WIDTHS = (25, 26)
SEED = 12012
NULL_DRAWS = 399
PLANTED = "MASTEREDBYDESIREIMPULSIVE"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def read_input(path, receipts):
    data = (ROOT / path).read_bytes()
    receipts[path] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    return data.decode("utf-8-sig")


def upper_nfc(text):
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())


def book_body(text):
    lines = text.splitlines(keepends=True)
    start = [i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK ")]
    end = [i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK ")]
    assert len(start) == len(end) == 1 and start[0] < end[0]
    return upper_nfc("".join(lines[start[0] + 1:end[0]])), (start[0] + 1, end[0] + 1)


def signature(sequence):
    return bytes(pattern_and_order(sequence)[0])


def index_book(body, widths):
    words = WORDS.findall(body)
    ends = set()
    starts = []
    offset = 0
    for word in words:
        starts.append(offset)
        offset += len(word)
        ends.add(offset)
    letters = "".join(words)
    index = {width: defaultdict(Counter) for width in widths}
    for start in starts:
        for width, at_width in index.items():
            end = start + width
            if end in ends:
                candidate = letters[start:end]
                at_width[signature(candidate)][candidate] += 1
    stats = {
        "words": len(words),
        "letters": len(letters),
        "widths": {
            width: {
                "placements": sum(sum(matches.values()) for matches in at_width.values()),
                "distinct_strings": sum(map(len, at_width.values())),
                "distinct_signatures": len(at_width),
                "max_distinct_letters_in_a_slice": max(map(max, at_width), default=-1) + 1,
            }
            for width, at_width in index.items()
        },
    }
    return index, stats


def lookup(index, sequence):
    return index[len(sequence)].get(signature(sequence), Counter())


def first_positions(sequence):
    return tuple(sequence.index(symbol) for symbol in sequence)


def audit_index(body, widths, queries):
    words = ["".join(run) for is_letter, run in groupby(body, key=ALPHABET.__contains__) if is_letter]
    wanted = {first_positions(seq) for seq in queries}
    matches = {pattern: Counter() for pattern in wanted}
    examples = {}
    placements = Counter()
    for start in range(len(words)):
        candidate = ""
        for end in range(start, len(words)):
            candidate += words[end]
            width = len(candidate)
            if width > max(widths):
                break
            if width in widths:
                placements[width] += 1
                pattern = first_positions(candidate)
                if pattern in wanted:
                    matches[pattern][candidate] += 1
                    if candidate not in examples:
                        examples[candidate] = " ".join(words[start:end + 1])
    return matches, placements, examples


def small_controls():
    body = upper_nfc("a\u0308b—Öc's 3D\nÅ")
    index, stats = index_book(body, (3,))
    assert lookup(index, "ÖCS") == Counter({"ÖCS": 1, "SDÅ": 1})
    assert stats["widths"][3]["placements"] == 2
    audited, placements, _ = audit_index(body, (3,), ["ÖCS"])
    assert placements[3] == 2 and audited[first_positions("ÖCS")] == lookup(index, "ÖCS")

    index, _ = index_book("AB AB AB CD", (4,))
    assert lookup(index, "ABAB") == Counter({"ABAB": 2})
    assert lookup(index, "ABCD") == Counter({"ABCD": 1})
    assert not lookup(index, "AABC")


def read_windows(receipts):
    packet = json.loads(read_input("data/derived/messages.json", receipts))["messages"]
    csv_rows = io.StringIO(read_input("data/derived/trigrams.csv", receipts))
    csv_values = {name: [] for name in NAMES}
    for row in csv.DictReader(csv_rows):
        values = csv_values[row["message"]]
        assert int(row["index"]) == len(values)
        values.append(int(row["value"]))

    framed = {}
    for name in NAMES:
        values = packet[name]["values"]
        assert values == csv_values[name] and values[1] == 66
        framed[name] = values[1:]
    assert [len(framed[name]) for name in NAMES] == [98, 102, 117, 101, 136, 123, 118, 119, 113]

    windows = {}
    for passage, ((left, i, j), (right, m, n)) in PASSAGES.items():
        representative = framed[left][i:j]
        partner = framed[right][m:n]
        assert len(representative) == len(partner) == j - i
        assert first_positions(representative) == first_positions(partner)
        windows[passage] = representative
    return windows


def histogram(values):
    return dict(sorted(Counter(values).items()))


def main():
    started = utc()
    start_time = time.monotonic()
    protocol = (ROOT / "notes/work/WORK_W012.md").read_text(encoding="utf-8")
    protocol = protocol.split("## Test as fixed before running\n", 1)[1].split("\n## What was run", 1)[0].strip()
    receipts = {}
    read_input("notes/COPY_CORES_20261105.md", receipts)
    small_controls()
    books = {}
    for language, path in CORPORA.items():
        body, marker_lines = book_body(read_input(path, receipts))
        index, stats = index_book(body, WIDTHS)
        stats.update(path=path, marker_lines_one_based=marker_lines)
        books[language] = body, index, stats

    plant = [(17 + 7 * ALPHABET.index(letter)) % 83 for letter in PLANTED]
    assert len(plant) == 25
    assert "".join(ALPHABET[(label - 17) * pow(7, -1, 83) % 83] for label in plant) == PLANTED
    assert PLANTED in lookup(books["EN"][1], plant)
    windows = read_windows(receipts)
    rng = random.Random(SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        draw = {}
        for passage, window in windows.items():
            shuffled = window.copy()
            rng.shuffle(shuffled)
            assert Counter(shuffled) == Counter(window)
            draw[passage] = shuffled
        nulls.append(draw)

    queries = [plant, *windows.values(), *(seq for draw in nulls for seq in draw.values())]
    null_joint_counts = [0] * NULL_DRAWS
    eye_cells = []
    plant_cells = {}
    for language, (body, index, stats) in books.items():
        audited, placements, examples = audit_index(body, WIDTHS, queries)
        assert dict(placements) == {width: stats["widths"][width]["placements"] for width in WIDTHS}
        for sequence in queries:
            assert audited[first_positions(sequence)] == lookup(index, sequence)
        plant_matches = lookup(index, plant)
        plant_cells[language] = {
            "match_placements": sum(plant_matches.values()),
            "distinct_matches": len(plant_matches),
            "known_passage_placements": plant_matches[PLANTED],
            "known_passage_words": examples.get(PLANTED),
        }
        for passage, window in windows.items():
            matches = lookup(index, window)
            counts = [len(lookup(index, draw[passage])) for draw in nulls]
            for draw_index, count in enumerate(counts):
                null_joint_counts[draw_index] += count == 1
            # Verify each candidate's local bijection and exact window replay.
            for text in matches:
                to_eye = dict(zip(text, window))
                assert len(set(to_eye.values())) == len(to_eye)
                assert [to_eye[letter] for letter in text] == window
            eye_cells.append({
                "passage": passage,
                "language": language,
                "width": len(window),
                "distinct_glyphs": len(set(window)),
                "signature": list(signature(window)),
                "match_placements": sum(matches.values()),
                "distinct_matches": len(matches),
                "first_three_matches": [examples[text] for text in sorted(matches)[:3]],
                "null_distinct_match_histogram": histogram(counts),
            })

    observed = sum(row["distinct_matches"] == 1 for row in eye_cells)
    percentile = sorted(null_joint_counts)[379]
    at_or_above = sum(count >= observed for count in null_joint_counts)
    if observed == 0 or observed <= percentile:
        verdict = "NOTHING"
    elif 1 <= observed <= 3:
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"

    labelled_nulls = [seq for draw in nulls for seq in draw.values()]
    receipt = {
        "work_item": "W012",
        "verdict": verdict,
        "started_utc": started,
        "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - start_time, 6),
        "python": platform.python_version(),
        "commands": ["python3 -B scripts/work/W012/screen.py"],
        "inputs": receipts,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "corpora": {language: stats for language, (_, _, stats) in books.items()},
        "plant": {"normalized_text": PLANTED, "known_map_exact_replay": True, "cells": plant_cells},
        "read_only_csv_values_checked": 1036,
        "paired_window_patterns_checked": len(windows),
        "independent_cell_lookups_checked": len(queries) * len(books),
        "null_seed": SEED,
        "null_draws": NULL_DRAWS,
        "null_windows_with_adjacent_repeat": sum(any(a == b for a, b in zip(s, s[1:])) for s in labelled_nulls),
        "null_distinct_signatures_by_passage": {
            passage: len({signature(draw[passage]) for draw in nulls}) for passage in PASSAGES
        },
        "eye_cells": sorted(eye_cells, key=lambda row: (row["passage"], row["language"])),
        "observed_unique_cells": observed,
        "null_unique_cells_histogram": histogram(null_joint_counts),
        "null_unique_cells_by_draw": null_joint_counts,
        "null_95th_percentile": percentile,
        "null_at_or_above_observed": at_or_above,
        "one_sided_add_one_p": (1 + at_or_above) / (NULL_DRAWS + 1),
    }
    output = ROOT / "results/work/W012/screen.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{verdict}: T={observed}, null 95th percentile={percentile}, "
          f"p={receipt['one_sided_add_one_p']}, {receipt['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
