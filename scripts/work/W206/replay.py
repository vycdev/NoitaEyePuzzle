"""Independent CSV framing, source, matching and feature audit for W206."""
from __future__ import annotations

from collections import Counter
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from statistics import median
import subprocess
from time import perf_counter
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT / "results/work/W206"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
ALPHABETS = {"EN": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def checksum(raw):
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def load_frame():
    glyphs = dict.fromkeys(PANELS)
    for name in glyphs:
        glyphs[name] = []
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        assert next(reader) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        for name, pos, _, _, digits, value in reader:
            assert int(pos) == len(glyphs[name])
            a, b, c = map(int, digits)
            assert int(value) == 25 * a + 5 * b + c
            glyphs[name].append(int(value))
    frame = [glyphs[name].pop(0) for name in PANELS]
    assert len(set(frame)) == 9
    canonical = [glyphs[name] for name in PANELS]
    assert tuple(map(len, canonical)) == LENGTHS
    assert {row[0] for row in canonical} == {66}
    intervals = {name: [(0, 24)] for name in SHORT}
    atlas = (ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md").read_text(encoding="utf-8")
    passage_table = atlas.split("## Passage table")[1].split("## Context termination table")[0]
    count = 0
    for line in passage_table.splitlines():
        if not line.startswith("| P"):
            continue
        count += 1
        columns = line.split("|")
        assert columns[1].strip() == f"P{count:02d}"
        left, right = columns[2].strip().split(" / ")
        (n1, a1, b1), (n2, a2, b2) = (
            (part.split()[0], *map(int, part.split()[1][1:-1].split(","))) for part in (left, right)
        )
        assert b1 - a1 == b2 - a2 == int(columns[4]) and a2 - a1 == int(columns[3])
        intervals[n1].append((a1, b1))
        intervals[n2].append((a2, b2))
    assert count == 18
    masks = [[any(a <= i < b for a, b in intervals[name]) for i in range(len(row))]
             for name, row in zip(SHORT, canonical)]
    return canonical, masks, frame


def shape(word):
    """Compare equal positions without assigning canonical label numbers."""
    return tuple((i, j) for i in range(len(word)) for j in range(i) if word[i] == word[j])


def direct_features(rows, masks):
    lag, repeat = [0] * 7, [0] * 5
    lag_total, repeat_total = [0] * 7, [0] * 5
    for row, mask in zip(rows, masks):
        free = [i for i in range(len(row)) if not mask[i]]
        for a, b in combinations(free, 2):
            distance = b - a
            if 2 <= distance <= 8:
                lag_total[distance - 2] += 1
                lag[distance - 2] += row[a] == row[b]
        for width in range(6, 11):
            occurrences = [(start, row[start:start + width]) for start in range(len(row) - width + 1)
                           if not any(mask[start:start + width])]
            restricted = [(start, word, shape(word)) for start, word in occurrences]
            for (p, one, one_shape), (q, two, two_shape) in combinations(restricted, 2):
                if q - p < width:
                    continue
                repeat_total[width - 6] += 1
                repeat[width - 6] += bool(one_shape and one_shape == two_shape and one != two)
    return lag + repeat, lag_total + repeat_total


def book_runes(language, meta):
    raw = (ROOT / meta["path"]).read_bytes()
    assert checksum(raw) == {key: meta[key] for key in ("bytes", "sha256")}
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if language == "EN":
        cutoff = re.search(r"(?m)^(?:EPILOGUE|THE END)$", text).start()
        pattern = r"(?m)^RUNE [IVXLCDM]+\.\n[^\n]*\n"
    else:
        cutoff = text.index("*** END OF THE PROJECT GUTENBERG EBOOK")
        pattern = r"(?m)^ +[A-ZÅÄÖ][a-zåäö]+ runo\n"
    pieces = re.split(pattern, text[:cutoff])[1:]
    alphabet = ALPHABETS[language]
    pieces = [" ".join(re.findall(f"[{alphabet.strip()}]+", unicodedata.normalize("NFC", p).upper()))
              for p in pieces]
    assert len(pieces) == 50 and list(map(len, pieces)) == meta["rune_lengths"]
    return pieces


def paired_audit(row, canonical, masks, language, runes, half=24, split_at=25):
    edited, template = row["edited"], row["template"]
    assert tuple(map(len, edited)) == tuple(map(len, template)) == LENGTHS
    for packet in (edited, template):
        assert {glyph for body in packet for glyph in body} == set(range(83))
        assert not any(body[i] == body[i - 1] for body in packet for i in range(1, len(body)))
    equal_histograms = 0
    used = []
    for j, (original, blocked) in enumerate(zip(canonical, masks)):
        assert all(edited[j][i] == template[j][i] == original[i] for i, is_fixed in enumerate(blocked) if is_fixed)
        histogram = Counter(edited[j])
        histogram.subtract(template[j])
        assert all(count == 0 for count in histogram.values())
        equal_histograms += 1
        (rune, start, n), image, locations = row["specs"][j], row["rank_images"][j], row["edits"][j]
        assert n == len(original) and start + n <= len(runes[rune])
        assert start % 136 + n <= 136
        if split_at is not None:
            assert (rune < split_at) == (row["id"] < half)
        assert len(image) == len(set(image)) == len(ALPHABETS[language])
        assert all(0 <= value < 83 for value in image)
        assert len(locations) == len(set(locations)) and all(not blocked[i] for i in locations)
        assert len(locations) == 2 * (blocked.count(False) // 25)
        source = runes[rune][start:start + n]
        origin = dict(zip(locations[::2], locations[1::2]))
        origin.update({b: a for a, b in list(origin.items())})
        for i, fixed in enumerate(blocked):
            if not fixed:
                symbol = source[origin.get(i, i)]
                assert (edited[j][i] - i) % 83 == image[ALPHABETS[language].index(symbol)]
        used.append((rune, start, start + n))
    return equal_histograms, used


def rational_fit(records, expected):
    indexed = [{arm: row["features"][arm] for arm in ("edited", "template")} for row in records]
    train = indexed[:24]
    arms = ("edited", "template")
    columns = list(zip(*(row[arm] for row in train for arm in arms)))
    scale = [max(1, median(abs(x - median(col)) for x in col)) for col in columns]
    centers = {arm: [median(col) for col in zip(*(row[arm] for row in train))] for arm in arms}
    assert expected["fit"] == {"centers": centers, "scale": scale}
    counts = {}
    discrepancies = []
    for split, indices in (("train", range(24)), ("hold", range(24, 48))):
        counts[split] = {}
        for arm, competitor in (arms, arms[::-1]):
            correct, tie = 0, 0
            for index in indices:
                vector = indexed[index][arm]
                d1, d2 = [sum(Fraction(abs(a - b)) / Fraction(s) for a, b, s in zip(vector, centers[model], scale))
                          for model in (arm, competitor)]
                d = expected["distances"][index][arm]
                assert abs(float(d1) - d[arm]) < 1e-10
                assert abs(float(d2) - d[competitor]) < 1e-10
                exact = (d1 < d2, d1 == d2)
                reported = (d[arm] < d[competitor], d[arm] == d[competitor])
                if exact != reported:
                    discrepancies.append([index, arm, str(d1), str(d2), d])
                correct += exact[0]
                tie += exact[1]
            counts[split][arm] = {"correct": correct, "ties": tie, "total": len(indices)}
    return counts, discrepancies


def audit():
    start = utc()
    tick = perf_counter()
    raw = (RESULT / "calibration.json").read_bytes()
    receipt = json.loads(raw)
    spec = receipt["bulk"]
    encoded = (ROOT / spec["path"]).read_bytes()
    assert checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    pairs = json.loads(gzip.decompress(encoded))
    canonical, masks, frame = load_frame()
    assert [row.count(False) for row in masks] == list(receipt["free_cells_by_body"].values())
    summary = {
        "calibration_receipt": checksum(raw), "started_utc": start, "frame": frame,
        "protected": sum(row.count(True) for row in masks), "editions": {},
    }
    mismatches = []
    for language, records in pairs.items():
        meta = receipt["editions"][language]
        runes = book_runes(language, meta["source"])
        counts, intervals = 0, []
        score_count = 0
        for row, reported in zip(records, meta["records"]):
            assert row["id"] == reported["id"]
            if row["status"] != "ok":
                assert row["status"] == reported["status"]
                continue
            checked, windows = paired_audit(row, canonical, masks, language, runes)
            counts += checked
            intervals.extend(windows)
            for arm in ("edited", "template"):
                replayed, opportunities = direct_features(row[arm], masks)
                assert opportunities == list(receipt["exposures"].values())
                assert replayed == row["features"][arm] == reported["features"][arm], (language, row["id"], arm)
                score_count += 1
        windows = sorted(intervals)
        assert all(a != b or stop <= start for (a, _, stop), (b, start, _) in zip(windows, windows[1:]))
        detail = {"replayed_packets": score_count, "equal_body_histograms": counts,
                  "source_intervals": len(windows)}
        if score_count == 96:
            exact_counts, issues = rational_fit(records, meta["scores"])
            assert meta["scores"]["pass"] == all(row["correct"] >= 18 for row in exact_counts["hold"].values())
            if not issues:
                assert meta["scores"]["counts"] == exact_counts
            detail["decision_counts"] = exact_counts
            if issues:
                mismatches.append({"edition": language, "tie_issues": issues})
        summary["editions"][language] = detail
    if (RESULT / "eye.json").exists():
        assert receipt["calibration_pass"]
        observed, _ = direct_features(canonical, masks)
        assert observed == json.loads((RESULT / "eye.json").read_text())["observed"]["features"]
        summary["canonical_csv_score_verified"] = True
    summary["status"] = "pass" if not mismatches else "strict_distance_disagreement"
    summary["issues"] = mismatches
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = utc()
    (RESULT / "replay.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    audit()
