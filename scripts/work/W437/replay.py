"""Independent W437 parser and ordered equality/inverse-chart replay."""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W437"
SOURCE_FILE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS_FILE = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
MESSAGES_FILE = ROOT / "data/derived/messages.json"
CSV_FILE = ROOT / "data/derived/trigrams.csv"
PACKET_FILE = ROOT / "generated/work_W437/PRIMARY_PACKETS.json"
PANEL_NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def independent_verse():
    printed = SOURCE_FILE.read_text(encoding="utf-8").splitlines()
    (start,) = (i for i, line in enumerate(printed) if line.strip() == "Kuudeskolmatta runo")
    (stop,) = (i for i, line in enumerate(printed) if line.strip() == "Seitsemäskolmatta runo")
    patterns = (r'\s*"Mist\x27 on siihen silmät luotu\?\s*',
                r'\s*Lemmon liinan siemenistä\.\s*',
                r"\s*tuolle silmät siunoaisi\?\x27\s*")
    numbers = []
    words = []
    for pattern in patterns:
        (i,) = (i for i in range(start, stop) if re.fullmatch(pattern, printed[i]))
        numbers.append(i + 1)
        words.append(re.findall(r"[A-ZÅÄÖ]+", unicodedata.normalize("NFC", printed[i]).upper()))
    if numbers[1] != numbers[0] + 1 or numbers[2] >= numbers[0]:
        raise ValueError("Wrong printed question/answer/Creator order")
    return numbers, words


def independent_carrier():
    messages = load_json(MESSAGES_FILE)["messages"]
    bodies, boundaries, expected_csv = {}, {}, []
    for panel in PANEL_NAMES:
        engine = ("east" if panel[0] == "E" else "west") + panel[1:]
        message = messages[engine]
        raw_rows = message["rendered_stream"].split("5")
        assert raw_rows.pop() == ""
        rows = [list(map(int, row)) for row in raw_rows]
        assert rows == message["rows"] and len(rows) % 2 == 0
        seen_cells = set()
        values, seams = [], []
        for upper in range(0, len(rows), 2):
            if upper:
                seams.append(len(values) - 1)
            lower = upper + 1
            width = max(len(rows[upper]), len(rows[lower]))
            for block in range((width + 2) // 3):
                base = 3 * block
                up = ((upper, base), (upper, base + 1), (lower, base))
                down = ((lower, base + 2), (lower, base + 1), (upper, base + 2))
                for shape, coords in (("up", up), ("down", down)):
                    available = [(r, c) for r, c in coords if c < len(rows[r])]
                    if not available:
                        continue
                    assert len(available) == 3 and seen_cells.isdisjoint(available)
                    seen_cells.update(available)
                    digits = "".join(str(rows[r][c]) for r, c in coords)
                    rank = int(digits, 5)
                    i = len(values)
                    tri = message["trigrams"][i]
                    assert tri == {"index": i, "row_pair": upper // 2, "type": shape,
                                   "coordinates": list(map(list, coords)),
                                   "digits": list(map(int, digits)), "value": rank}
                    values.append(rank)
                    expected_csv.append([engine, str(i), str(upper // 2), shape, digits, str(rank)])
        assert len(seen_cells) == sum(map(len, rows))
        assert values == message["values"] and values[1] == 66
        bodies[panel], boundaries[panel] = values[1:], seams
    with CSV_FILE.open(encoding="utf-8", newline="") as handle:
        header, *actual_csv = csv.reader(handle)
    assert header == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    assert actual_csv == expected_csv and len(actual_csv) == 1036
    assert sum(map(len, bodies.values())) == 1027
    assert {rank for tape in bodies.values() for rank in tape} == set(range(83))
    return bodies, boundaries, len(actual_csv)


def independent_atlas(bodies):
    catalogue = load_json(ATLAS_FILE)["rows"]
    assert [row["id"] for row in catalogue] == [f"P{i:02}" for i in range(1, 19)]
    for row in catalogue:
        left, right = [bodies[panel][begin:end] for panel, (begin, end)
                       in zip(row["bodies"], row["coordinates"])]
        assert len(left) == len(right) == row["length"]
        assert tuple(map(left.index, left)) == tuple(map(right.index, right))
        assert sorted(set(zip(left, right))) == list(map(tuple, row["forward_map"]))
        assert sorted(set(zip(right, left))) == list(map(tuple, row["inverse_map"]))
    return catalogue


def independent_menu(catalogue, words, bodies, seams):
    q, a, h = [sum(map(len, line)) for line in words]
    for row in catalogue:
        for direction in (0, 1):
            panel, other = (row["bodies"][i] for i in (direction, 1 - direction))
            start, second = (row["coordinates"][i][0] for i in (direction, 1 - direction))
            later = [cell for cell in seams[panel] if cell > start]
            for literal in (True, False):
                mode = "literal" if literal else "repeat"
                for use_pair in (False, True):
                    layout = "row_pair" if use_pair else "adjacent"
                    answer = min(later, default=None) if use_pair else start + q
                    spans = ((panel, start, start + q),
                             (panel, answer, None if answer is None else answer + a),
                             (other, second, second + h))
                    error = "no_row_start" if answer is None else ""
                    cells = set()
                    for side, begin, end in spans:
                        if error == "no_row_start":
                            break
                        if begin < 0 or end > len(bodies[side]) or end <= begin:
                            error = "body_limit"
                            break
                        occupied = {(side, i) for i in range(begin, end)}
                        if occupied & cells:
                            error = "span_overlap"
                        cells.update(occupied)
                    yield (row["id"], direction, mode, layout), spans, error


def annotated(line, tagged):
    comparison = " " + line[:-1]
    return tuple((char, int(tagged and char == last)) for last, char in zip(comparison, line))


def first_obstruction(tokens, ranks, offset=0):
    for current in range(offset, len(tokens)):
        token, rank = tokens[current], ranks[current]
        prior_token = token in tokens[:current]
        prior_rank = rank in ranks[:current]
        expected = ranks[tokens.index(token)] if prior_token else None
        owner = tokens[ranks.index(rank)] if prior_rank else None
        if (prior_token and expected != rank) or (prior_rank and owner != token):
            return (current - offset, token, rank, expected, owner)
    return None


def independent_scores(menu, lines, bodies):
    by_mode = {name: tuple(annotated(line, name == "repeat") for line in lines)
               for name in ("literal", "repeat")}
    for key, spans, error in menu:
        row = dict(key=key, spans=spans, error=error)
        if error:
            yield dict(row, stage="geometry")
            continue
        q, a, h = by_mode[key[2]]
        observed = [tuple(bodies[panel][begin:end]) for panel, begin, end in spans]
        teacher, ranks = q + a, observed[0] + observed[1]
        conflict = first_obstruction(teacher, ranks)
        if conflict:
            yield dict(row, stage="teacher_conflict", conflict=conflict)
            continue
        eligible = [i for i, token in enumerate(h) if token in teacher]
        row["predictions"] = [(i, ranks[teacher.index(h[i])], observed[2][i]) for i in eligible]
        row["opportunity_types"] = len({h[i] for i in eligible})
        all_tokens, all_ranks = teacher + h, ranks + observed[2]
        conflict = first_obstruction(all_tokens, all_ranks, len(teacher))
        if conflict:
            yield dict(row, stage="holdout_conflict", conflict=conflict)
            continue
        inverse = {rank: all_tokens[all_ranks.index(rank)] for rank in set(all_ranks)}
        assert len(inverse) == len(set(inverse.values()))
        assert tuple(inverse[rank] for rank in all_ranks) == all_tokens
        chart = tuple(sorted((token, rank) for rank, token in inverse.items()))
        assert tuple(dict(chart)[token] for token in all_tokens) == all_ranks
        passed = len(eligible) >= 5 and row["opportunity_types"] >= 3
        yield dict(row, stage="hit" if passed else "low_exposure", chart=chart)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def compare_scores(rows, reference):
    assert hashlib.sha256(canonical(rows)).hexdigest() == reference["trace_sha256"]
    hits = [row for row in rows if row["stage"] == "hit"]
    assert [list(row["key"]) for row in hits] == reference["hit_keys"]
    assert len({row["spans"] for row in hits}) == reference["unique_hit_spans"]
    assert Counter(row["stage"] for row in rows) == reference["counts"]
    return len(hits)


def audit_packet(packet, by_key, lines, bodies):
    key = tuple(packet["key"])
    spans, error = by_key[key]
    assert not error
    source = [annotated(line, key[2] == "repeat") for line in lines]
    plant_map = {tuple(token): rank for token, rank in packet["chart"]}
    heldout_map = {tuple(token): rank for token, rank in packet["separate_chart"]}
    assert set(plant_map) == set(itertools.chain.from_iterable(source))
    assert set(heldout_map) == set(source[2])
    assert all(heldout_map[token] != plant_map[token] for token in set(source[2]) & set(source[0] + source[1]))
    for chart in (plant_map, heldout_map):
        assert len(chart) == len(set(chart.values()))
    for arm, charts in (("plant", (plant_map, plant_map, plant_map)),
                        ("twin", (plant_map, plant_map, heldout_map))):
        tape = packet[arm]
        assert set(tape) == set(bodies)
        assert all(len(tape[p]) == len(bodies[p]) and tape[p][0] == 66 for p in bodies)
        assert all(0 <= rank < 83 for ranks in tape.values() for rank in ranks)
        repeats = [[panel, i + 1] for panel in PANEL_NAMES for i, (left, right) in
                   enumerate(zip(tape[panel], tape[panel][1:])) if left == right]
        assert repeats == packet["forced_repeats"]
        assert not repeats or key[2] == "literal"
        for chart, line, (panel, begin, end) in zip(charts, source, spans):
            wire = tape[panel][begin:end]
            inverse = {rank: token for token, rank in chart.items()}
            assert [chart[token] for token in line] == wire
            assert tuple(inverse[rank] for rank in wire) == line
    panel, begin, end = spans[2]
    assert all(l == r for p in bodies for i, (l, r) in enumerate(zip(packet["plant"][p], packet["twin"][p]))
               if p != panel or not begin <= i < end)
    return key


def verify_shuffle(original, shuffled, tagged):
    source = [annotated(line, tagged) for line in original]
    draw = [annotated(line, tagged) for line in shuffled]
    for old, new in zip(source, draw):
        assert len(old) == len(new) and old[0] == new[0] and old[-1] == new[-1]
        assert set(old) == set(new)
        assert [tag for _, tag in old] == [tag for _, tag in new]
        assert tuple(map(old.index, old)) == tuple(map(new.index, new))
    old_mask = [token in source[0] + source[1] for token in source[2]]
    new_mask = [token in draw[0] + draw[1] for token in draw[2]]
    assert old_mask == new_mask


def main():
    started = perf_counter()
    expected = load_json(OUT / "PRIMARY.json")
    packets = load_json(PACKET_FILE)
    assert PACKET_FILE.stat().st_size == expected["packet_bytes"]
    assert hashlib.sha256(PACKET_FILE.read_bytes()).hexdigest() == expected["packet_sha256"]
    numbers, words = independent_verse()
    lines = ["".join(line) for line in words]
    assert numbers == expected["print_lines"] and lines == expected["normalized"]
    bodies, seams, count = independent_carrier()
    assert seams == expected["seams"]
    assert {panel: len(ranks) for panel, ranks in bodies.items()} == expected["lengths"]
    atlas = independent_atlas(bodies)
    menu = tuple(independent_menu(atlas, words, bodies, seams))
    assert len(menu) == expected["menu_size"] == 144
    eye = list(independent_scores(menu, lines, bodies))
    assert canonical(eye) == canonical(expected["eye"])
    score = compare_scores(eye, expected["eye_summary"])
    by_key = {key: (spans, error) for key, spans, error in menu}
    assert len(packets["controls"]) == len(expected["positives"]) == len(expected["twins"]) == 24
    plants = twins = 0
    repeated = Counter()
    for packet, positive, negative in zip(packets["controls"], expected["positives"], expected["twins"]):
        key = audit_packet(packet, by_key, lines, bodies)
        for arm, receipt in (("plant", positive), ("twin", negative)):
            rows = list(independent_scores(menu, lines, packet[arm]))
            hits = compare_scores(rows, receipt)
            selected = list(key) in receipt["hit_keys"]
            assert list(key) == receipt["placement"] and selected == receipt["intended_hit"]
            if arm == "plant":
                plants += selected
            else:
                twins += bool(hits)
        repeated[key[2]] += len(packet["forced_repeats"])
    assert len(packets["null_lines"]) == len(expected["null"]) == 399
    exceed = 0
    for lines_draw, receipt in zip(packets["null_lines"], expected["null"]):
        for tagged in (False, True):
            verify_shuffle(lines, lines_draw, tagged)
        rows = list(independent_scores(menu, lines_draw, bodies))
        exceed += compare_scores(rows, receipt) >= score
    tail = [1 + exceed, 400]
    assert tail == expected["inclusive_tail"]
    outcome = {"carrier_triangles": count, "atlas_cores": len(atlas),
               "compared_declarations": len(menu) * (1 + 2 * len(packets["controls"]) + len(expected["null"])),
               "control_triplet_roundtrips": 48, "forced_repeats": repeated,
               "eye_hits": score, "positive_hits": plants, "twin_hits": twins,
               "inclusive_tail": tail, "wall_seconds": perf_counter() - started}
    (OUT / "REPLAY.json").write_bytes(canonical(outcome) + b"\n")
    print(json.dumps(outcome, ensure_ascii=False))


if __name__ == "__main__":
    main()
