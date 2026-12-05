"""Reconstruct the physical carriers and audit W416 using equality partitions."""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W416"
GENERATED = ROOT / "generated/work_W416"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
BASE = 83


def verse_text():
    source = (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt").read_text(encoding="utf-8")
    lines = source.splitlines()
    markers = (
        ("Kuudeskolmatta runo", "Seitsemäskolmatta runo", "Sata silmeä maolla,"),
        ("Kahdeksasviidettä runo", "Yhdeksäsviidettä runo", "satasilmä saa'akseni"),
    )
    stripped = [line.strip() for line in lines]
    literals, source_indices, verses = [], [], []
    for lower, upper, first in markers:
        start = stripped.index(lower)
        stop = stripped.index(upper)
        begin = stripped.index(first, start, stop)
        source_indices.append(list(range(begin + 1, begin + 4)))
        printed = stripped[begin:begin + 3]
        literals.append(printed)
        verses.append([])
        for line in printed:
            text = re.sub(r"[^A-ZÅÄÖ]", "", unicodedata.normalize("NFC", line.upper()))
            flags = [int(a == b) for a, b in zip(" " + text, text)]
            verses[-1].append(tuple(zip(text, flags)))
    return literals, source_indices, tuple(tuple(verse) for verse in verses)


def reconstruct():
    path = ROOT / "data/derived/messages.json"
    messages = json.loads(path.read_text(encoding="utf-8"))["messages"]
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        csv_rows = list(csv.reader(handle))
    assert csv_rows.pop(0) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    rows_by_message = {}
    for message, *entry in csv_rows:
        rows_by_message.setdefault(message, []).append(entry)
    raw, physical, seams = {}, {}, {}
    for panel in PANELS:
        name = {"E": "east", "W": "west"}[panel[0]] + panel[1:]
        record = messages[name]
        rows = record["rows"]
        cells = {(r, c): value for r, line in enumerate(rows) for c, value in enumerate(line)}
        assert len(rows) % 2 == 0
        reconstructed = []
        columns = []
        seam_by_index = []
        for upper in range(0, len(rows), 2):
            lower = upper + 1
            if upper:
                seam_by_index.append(len(reconstructed) - 1)
            for column in range(0, max(len(rows[upper]), len(rows[lower])), 3):
                candidates = (
                    ("up", ((upper, column), (upper, column + 1), (lower, column))),
                    ("down", ((lower, column + 2), (lower, column + 1), (upper, column + 2))),
                )
                for kind, triangle in candidates:
                    present = [address in cells for address in triangle]
                    if not any(present):
                        continue
                    assert all(present)
                    digits = "".join(str(cells.pop(address)) for address in triangle)
                    index = len(reconstructed)
                    value = int(digits, 5)
                    check = [str(index), str(upper // 2), kind, digits, str(value)]
                    assert check == rows_by_message[name][index]
                    stored = record["trigrams"][index]
                    assert stored["coordinates"] == [list(address) for address in triangle]
                    assert stored["type"] == kind and stored["row_pair"] == upper // 2
                    assert stored["value"] == value and stored["digits"] == list(map(int, digits))
                    reconstructed.append(value)
                    columns.append(triangle)
        assert not cells
        assert reconstructed == record["values"]
        assert len(reconstructed) == len(rows_by_message[name])
        assert reconstructed[1] == 66
        raw[panel] = reconstructed[1:]
        physical[panel] = columns[1:]
        seams[panel] = seam_by_index
    assert sum(map(len, raw.values())) == 1027
    return raw, physical, seams


def atlas_rows(raw):
    atlas_file = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
    atlas = json.loads(atlas_file.read_text(encoding="utf-8"))["rows"]
    assert [row["id"] for row in atlas] == ["P%02d" % i for i in range(1, 19)]
    for row in atlas:
        legs = []
        for name, (start, stop) in zip(row["bodies"], row["coordinates"]):
            sub = raw[name][start:stop]
            assert len(sub) == row["length"]
            signature = [sub.index(value) for value in sub]
            expected = row["core_signature"]
            assert signature == [expected.index(value) for value in expected]
            legs.append((name, start, stop))
        yield row["id"], legs


def rebuild(verses, atlas, raw, seams):
    for identifier, original in atlas:
        for index, direction in enumerate((original, original[::-1])):
            for mask in range(4):
                locations, reasons, modes = [], [], []
                for i, ((panel, anchor, _), source) in enumerate(zip(direction, verses)):
                    counts = [len(line) for line in source]
                    if mask & (2 >> i):
                        modes.append("native")
                        rail = seams[panel]
                        after = sum(position <= anchor for position in rail)
                        if after + 1 >= len(rail):
                            locations.append(())
                            reasons.append("missing_boundaries")
                            continue
                        starts = [anchor, rail[after], rail[after + 1]]
                    else:
                        modes.append("contiguous")
                        starts = [anchor + sum(counts[:j]) for j in range(3)]
                    ends = [begin + count for begin, count in zip(starts, counts)]
                    locations.append(tuple((panel, a, b) for a, b in zip(starts, ends)))
                    if max(ends) > len(raw[panel]) or min(starts) < 0:
                        reasons.append("out_of_bounds")
                    elif ends[0] > starts[1] or ends[1] > starts[2]:
                        reasons.append("line_overlap")
                    else:
                        reasons.append("")
                yield (identifier, index, *modes), tuple(locations), tuple(reasons)


def partition_conflict(tokens, ranks, skip=0):
    """Return the first later position violating equality in either direction."""
    for position in range(skip, len(tokens)):
        letter, rank = tokens[position], ranks[position]
        letters, labels = tokens[:position], ranks[:position]
        if any((letter == a) != (rank == b) for a, b in zip(letters, labels)):
            old_rank = labels[letters.index(letter)] if letter in letters else None
            old_letter = letters[labels.index(rank)] if rank in labels else None
            return position - skip, letter, rank, old_rank, old_letter
    return None


def audit_row(entry, verses, raw):
    key, spans, reasons = entry
    record = {"key": key, "spans": spans, "geometry_error": reasons}
    if any(reasons):
        return dict(record, stage="geometry")
    left = [raw[p][a:b] for p, a, b in spans[0]]
    right = [raw[p][a:b] for p, a, b in spans[1]]
    delta, = [shift for shift in range(BASE) if left[0][0] == (right[0][0] - shift) % BASE]
    record["delta"] = delta
    physical = (left, [[(value + BASE - delta) % BASE for value in line] for line in right])
    teacher_tokens = sum((verse[0] + verse[1] for verse in verses), ())
    teacher_ranks = sum((tape[0] + tape[1] for tape in physical), [])
    conflict = partition_conflict(teacher_tokens, teacher_ranks)
    if conflict:
        return dict(record, stage="teacher", conflict=conflict)
    bounds = [[(teacher_ranks[teacher_tokens.index(token)], rank) for token, rank in zip(verse[2], ranks[2])
               if token in teacher_tokens] for verse, ranks in zip(verses, physical)]
    record["opportunities"] = [len(leg) for leg in bounds]
    record["correct"] = [sum(a == b for a, b in leg) for leg in bounds]
    all_tokens = teacher_tokens + verses[0][2] + verses[1][2]
    all_ranks = teacher_ranks + physical[0][2] + physical[1][2]
    conflict = partition_conflict(all_tokens, all_ranks, skip=len(teacher_tokens))
    if conflict:
        return dict(record, stage="continuation", conflict=conflict)
    usable = [(token, all_ranks[all_tokens.index(token)]) for token in sorted(set(all_tokens))]
    lookup = dict(usable)
    for i, (verse, ranks) in enumerate(zip(verses, (left, right))):
        assert [[(lookup[token] + i * delta) % BASE for token in line] for line in verse] == ranks
    stage = "hit" if all(n >= 4 for n in record["correct"]) else "fit_below_threshold"
    return dict(record, stage=stage, chart=usable)


def occupied(spans, physical):
    return {(panel, *eye) for leg in spans for panel, start, stop in leg
            for triangle in physical[panel][start:stop] for eye in triangle}


def census(rows, physical):
    hits = [row for row in rows if row["stage"] == "hit"]
    pointsets = [occupied(row["spans"], physical) for row in hits]
    pair = next(([hits[i]["key"], hits[j]["key"]] for i, j in combinations(range(len(hits)), 2)
                 if pointsets[i].isdisjoint(pointsets[j])), None)
    return {"stages": dict(Counter(row["stage"] for row in rows)), "hits": [row["key"] for row in hits],
            "disjoint_pair": pair, "score": len(hits[:1]) + int(pair is not None)}


def canonical(value):
    return json.loads(json.dumps(value))


def thaw(verses):
    return tuple(tuple(tuple(tuple(token) for token in line) for line in verse) for verse in verses)


def check_decoy(source, decoy, keep_teachers=False):
    for i in range(2):
        for j in range(3):
            old, new = source[i][j], decoy[i][j]
            assert set(old) == set(new) and len(old) == len(new)
            old_chars, new_chars = [t[0] for t in old], [t[0] for t in new]
            assert [old_chars.index(c) for c in old_chars] == [new_chars.index(c) for c in new_chars]
            old_tags = [t[1] for t in old]
            assert old_tags == [t[1] for t in new]
            assert old_tags == [0] + [int(a == b) for a, b in zip(new_chars, new_chars[1:])]
            if j == 0:
                assert old[0] == new[0] == ("S", 0)
            if j < 2 and keep_teachers:
                assert old == new
            if j == 2:
                for teacher in source:
                    known = set(teacher[0] + teacher[1])
                    assert [t in known for t in old] == [t in known for t in new]
                if keep_teachers:
                    lit = set(source[0][0] + source[0][1] + source[1][0] + source[1][1])
                    assert any(a != b and a in lit for a, b in zip(old, new))


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def audit_training(packet, menu, source, physical, raw_lengths):
    bodies = packet["bodies"]
    assert {panel: len(body) for panel, body in bodies.items()} == raw_lengths
    assert all(body[0] == 66 for body in bodies.values())
    positive_rows = [audit_row(geometry, source, bodies) for geometry in menu]
    assert canonical(positive_rows) == packet["positive"]
    positive = census(positive_rows, physical)
    assert canonical(positive) == packet["positive_summary"]
    wrong = thaw(packet["wrong_source"])
    check_decoy(source, wrong, keep_teachers=True)
    negative_rows = [audit_row(geometry, wrong, bodies) for geometry in menu]
    assert canonical(negative_rows) == packet["negative"]
    negative = census(negative_rows, physical)
    assert canonical(negative) == packet["negative_summary"]
    locations = {entry[0]: entry[1] for entry in menu}
    union = set()
    forced_repeats = set()
    plant_keys = set()
    for truth in packet["truth"]:
        key, delta = tuple(truth["key"]), truth["delta"]
        plant_keys.add(key)
        spans = locations[key]
        area = occupied(spans, physical)
        assert union.isdisjoint(area)
        union |= area
        forward = {tuple(token): rank for token, rank in truth["chart"]}
        inverse = {rank: token for token, rank in forward.items()}
        assert len(forward) == len(inverse)
        for leg, (verse, placement) in enumerate(zip(source, spans)):
            for line, (panel, start, stop) in zip(verse, placement):
                for i, rank in enumerate(bodies[panel][start:stop]):
                    assert inverse[(rank - delta * leg) % BASE] == line[i]
                forced_repeats.update((panel, start + i) for i in range(len(line) - 1) if line[i] == line[i + 1])
    repeats = {(panel, i) for panel, tape in bodies.items()
               for i, (a, b) in enumerate(zip(tape, tape[1:])) if a == b}
    assert forced_repeats == repeats
    passed = plant_keys <= set(positive["hits"]) and positive["score"] >= len(plant_keys)
    assert passed == packet["passed"]
    return int(passed), int(bool(negative["hits"])), len(plant_keys), len(repeats)


def main():
    start = perf_counter()
    saved = load_json(RESULTS / "PRIMARY.json")
    literals, indices, source = verse_text()
    assert literals == saved["literals"] and canonical(source) == saved["tokens"]
    raw, physical, seams = reconstruct()
    assert seams == saved["seams"]
    menu = list(rebuild(source, list(atlas_rows(raw)), raw, seams))
    observed = [audit_row(entry, source, raw) for entry in menu]
    assert canonical(observed) == saved["rows"]
    observed_summary = census(observed, physical)
    assert canonical(observed_summary) == saved["observed"]
    exposed = [sum(token in source[0][0] + source[0][1] + source[1][0] + source[1][1] for token in verse[2])
               for verse in source]
    assert exposed == saved["opportunities"]
    repeats = [(leg, line, i) for leg, verse in enumerate(source) for line, tokens in enumerate(verse)
               for i in range(len(tokens) - 1) if tokens[i] == tokens[i + 1]]
    eye_repeats = sum(a == b for tape in raw.values() for a, b in zip(tape, tape[1:]))
    assert bool(repeats) != saved["strict_no_double_controls_feasible"]
    lengths = {panel: len(body) for panel, body in raw.items()}
    audits = [audit_training(packet, menu, source, physical, lengths) for packet in load_json(GENERATED / "controls.json")]
    pos, neg, plant_total, required_repeats = map(sum, zip(*audits))
    assert (pos, neg) == (saved["positive_hits"], saved["negative_hits"])
    nulls = load_json(GENERATED / "nulls.json")
    null_scores = Counter()
    unique_sources = set()
    for packet in nulls:
        decoy = thaw(packet["source"])
        unique_sources.add(decoy)
        check_decoy(source, decoy)
        actual = census([audit_row(entry, decoy, raw) for entry in menu], physical)
        assert canonical(actual) == packet["summary"]
        null_scores[actual["score"]] += 1
    assert canonical(null_scores) == saved["null_scores"]
    assert (1 + sum(n for score, n in null_scores.items() if score >= observed_summary["score"])) / 400 == saved["p_inclusive"]
    report = {
        "source_indices": indices, "physical_triangles_with_frame": 1036, "physical_triangles_without_frame": 1027,
        "eye_repeats": eye_repeats, "source_adjacent_tag_equality_zero_based": repeats,
        "eyes": observed_summary, "disjoint_plant_witnesses": plant_total, "forced_plant_repeats": required_repeats,
        "controls_pass": [pos, neg], "null_scores": null_scores, "distinct_null_sources": len(unique_sources),
        "replayed_rows": len(menu) * (1 + 2 * len(audits) + len(nulls)),
        "runtime_seconds": perf_counter() - start,
    }
    (RESULTS / "REPLAY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
