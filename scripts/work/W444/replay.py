"""Independent W444 audit from the physical JSON rows and positional equalities."""

from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W444"
BULK = ROOT / "generated/work_W444/scratch"


def physical():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    tapes, starts, raw_values = {}, {}, {}
    cursor = 0
    for name in sorted(messages, key=lambda message: messages[message]["engine_id"]):
        message = messages[name]
        cells, row_heads, used = [], [], set()
        rows = message["rows"]
        assert len(rows) % 2 == 0
        for y in range(0, len(rows), 2):
            row_heads.append(len(cells) - 1)
            for k, members in groupby(sorted((x, row) for row in (0, 1) for x in range(len(rows[y + row]))),
                                      key=lambda point: point[0] // 3):
                chunk = set(members)
                base = 3 * k
                ordered_triangles = (((base, 0), (base + 1, 0), (base, 1)),
                                     ((base + 2, 1), (base + 1, 1), (base + 2, 0)))
                for name_in_pair, template in zip(("up", "down"), ordered_triangles):
                    intersections = chunk.intersection(template)
                    if not intersections:
                        continue
                    assert len(intersections) == 3
                    locations = [(y + row, x) for x, row in template]
                    assert not used.intersection(locations)
                    used.update(locations)
                    digits = "".join(str(rows[row][x]) for row, x in locations)
                    value = int(digits, 5)
                    record = csv_rows[cursor]
                    assert record == {"message": name, "index": str(len(cells)), "row_pair": str(y // 2),
                                      "type": name_in_pair, "digits_base5": digits, "value": str(value)}
                    item = message["trigrams"][len(cells)]
                    assert item["coordinates"] == [list(point) for point in locations]
                    assert item["type"] == name_in_pair and item["value"] == value
                    assert item["index"] == len(cells) and item["row_pair"] == y // 2
                    assert item["digits"] == [int(digit) for digit in digits]
                    cells.append(value)
                    cursor += 1
        assert used == {(y, x) for y, row in enumerate(rows) for x in range(len(row))}
        assert cells == message["values"] and cells[1] == 66
        starts[name] = [1, next(head for head in row_heads if head >= 24)]
        raw_values[name] = cells
        tapes[name] = cells[1:]
    assert cursor == len(csv_rows)
    return tapes, starts, raw_values


def source_terms():
    gather = (ROOT / "notes/gather/GATHER_2204.md").read_text()
    literal, = re.findall(r"^\| F2204-40 \| .*?“([^”]+)”", gather, flags=re.MULTILINE)
    words = literal.split()
    cut = words.index("disjunction")
    return words[:cut], words[cut:]


def source_units(halves, width):
    caps = ["".join(ch.upper() for word in part for ch in word if ch.isascii() and ch.isalpha()) for part in halves]
    by_start = defaultdict(str)
    for i, letter in enumerate("".join(caps)):
        by_start[i // width] += letter
    tokens = []
    for _, run in groupby(by_start.values()):
        for within_run, unit in enumerate(run):
            tokens.append((unit, int(within_run > 0)))
    letters_in_first = len(caps[0])
    cut = sum(len("".join(list(by_start.values())[:i + 1])) <= letters_in_first for i in by_start)
    forecasts = tuple(i for i, type_id in enumerate(tokens) if i >= cut and type_id in tokens[:cut])
    return tuple(tokens), cut, forecasts


def conflict_at(tokens, wire):
    for i in range(len(tokens)):
        for j in range(i):
            if tokens[i] == tokens[j] and wire[i] != wire[j]:
                return "split", i, j
        for j in range(i):
            if tokens[i] != tokens[j] and wire[i] == wire[j]:
                return "merge", i, j
    return None


def check_packet(tokens, cut, forecasts, tapes, starts, expected=None, check_rows=False):
    windows = {(panel, mode, start): tapes[panel][start:start + len(tokens)]
               for panel, start_choices in starts.items() for mode, start in enumerate(start_choices)
               if start + len(tokens) <= len(tapes[panel])}
    training_fits, first_fits, max_matches, layout_count = 0, 0, 0, 0
    exact = []
    first_rows = {}
    second_rows = {}
    for site, a in windows.items():
        problem = conflict_at(tokens[:cut], a[:cut])
        first_rows[site] = problem
        layout_count += sum(site[0] != other[0] for other in windows)
        if problem:
            continue
        training_fits += 1
        problem = conflict_at(tokens, a)
        first_rows[site] = problem
        if problem:
            continue
        first_fits += 1
        for other, b in windows.items():
            if other[0] == site[0]:
                continue
            # Index the earliest same-token position in the first prefix. No name is fitted here.
            score = sum(a[tokens.index(tokens[i])] == b[i] for i in forecasts)
            max_matches = max(max_matches, score)
            merged_wire = a[:cut] + b[cut:]
            problem = conflict_at(tokens, merged_wire)
            second_rows[(site, other)] = (score, problem)
            if problem is None:
                assert score == len(forecasts)
                whole_problem = conflict_at(tokens + tokens[cut:], a + b[cut:])
                exact.append((list(site[:2] + other[:2]), score, whole_problem is None))
    counts = {"placements": len(windows), "layouts": layout_count, "training_fits": training_fits,
              "first_fits": first_fits, "max_score": max_matches}
    if expected is not None:
        assert all(expected[key] == value for key, value in counts.items())
        assert exact == [(hit["roles"], hit["score"], hit["common_completion"]) for hit in expected["transfers"]]
    if check_rows:
        for row in expected["rows"]:
            if "site" in row:
                conflict = first_rows[tuple(row["site"])]
                reported = row["conflict"]
                assert row["first_fit"] == (conflict is None)
                assert conflict is None and reported is None or list(conflict[:2]) == reported[:2]
            else:
                left, right = tuple(row["site_a"]), tuple(row["site_b"])
                score, conflict = second_rows[(left, right)]
                assert score == row["score"]
                reported = row["second_conflict"]
                assert conflict is None and reported is None or [conflict[0], conflict[1] - cut] == reported[:2]
    return counts, exact


def audit():
    begun = perf_counter()
    halves = source_terms()
    source = json.loads((RESULTS / "source.json").read_text())
    arms = {}
    for width in (1, 2):
        observed = source_units(halves, width)
        tokens, cut, indices = observed
        record = source["arms"][str(width)]
        assert record["tokens"] == [list(token) for token in tokens]
        assert record["cut"] == cut and record["forecasts"] == list(indices)
        opportunity = [len(tokens), cut, len(indices), len({tokens[i] for i in indices})]
        assert record["opportunities"] == opportunity
        assert record["eligible"] == (opportunity[2] >= 6 and opportunity[3] >= 3)
        if record["eligible"]:
            arms[width] = observed
    tape, starts, raw = physical()
    eye = json.loads((RESULTS / "eye.json").read_text())
    assert starts == eye["starts"] and {name: len(row) for name, row in tape.items()} == eye["lengths"]
    path = BULK / "eye_forecasts.json"
    assert sha256(path.read_bytes()).hexdigest() == eye["forecast_sha256"]
    sealed = json.loads(path.read_text())
    primary = []
    for width, observed in arms.items():
        tokens, cut, indices = observed
        assert len(sealed[str(width)]) == eye["arms"][str(width)]["placements"]
        for row in sealed[str(width)]:
            name, _, start = row["site"]
            first = tape[name][start:start + cut]
            problem = conflict_at(tokens[:cut], first)
            if problem is not None:
                assert row["chart"] is None and row["forecasts"] == []
                assert row["conflict"][:2] == list(problem[:2])
            else:
                assert row["conflict"] is None
                for unit, tag, glyph in row["chart"]:
                    assert {first[j] for j in range(cut) if tokens[j] == (unit, tag)} == {glyph}
                predicted = [[i, *tokens[i], first[tokens.index(tokens[i])]] for i in indices]
                assert predicted == row["forecasts"]
        counts, _ = check_packet(*observed, tape, starts, eye["arms"][str(width)], check_rows=True)
        primary.append(counts["max_score"])
    assert max(primary, default=0) == eye["max_score"]
    placebo_layouts = 0
    for row in eye["placebos"]:
        assert list(map(Counter, row["terms"])) == list(map(Counter, halves))
        recalculated = []
        for width, observed in arms.items():
            units = source_units(row["terms"], width)
            tokens, cut, indices = units
            orig_tokens, orig_cut, orig_indices = observed
            assert (len(tokens), cut, len(indices), len({tokens[i] for i in indices})) == (
                len(orig_tokens), orig_cut, len(orig_indices), len({orig_tokens[i] for i in orig_indices}))
            recalculated.append(check_packet(*units, tape, starts))
        assert max((counts["max_score"] for counts, _ in recalculated), default=0) == row["max_score"]
        assert sum(counts["first_fits"] for counts, _ in recalculated) == row["first_fits"]
        assert sum(len(hits) for _, hits in recalculated) == row["transfers"]
        placebo_layouts += sum(counts["layouts"] for counts, _ in recalculated)
    assert len(eye["placebos"]) == 399
    assert (1 + sum(row["max_score"] >= eye["max_score"] for row in eye["placebos"])) / 400 == eye["max_tail"]
    controls = json.loads((BULK / "controls.json").read_text())
    control_layouts = 0
    for row in controls:
        true, wrong = row["tapes"], row["wrong_tapes"]
        for tapes, result in ((true, "positive"), (wrong, "wrong")):
            assert all(len(body) == 112 and body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
                       for body in tapes.values())
            counts, _ = check_packet(*arms[row["arm"]], tapes, {n: [1, 24] for n in tapes}, row[result])
            control_layouts += counts["layouts"]
        a, mode_a, b, mode_b = row["role"]
        assert {panel for panel in true if true[panel] != wrong[panel]} == {b}
        start_a, start_b = [1, 24][mode_a], [1, 24][mode_b]
        tokens, _, indices = arms[row["arm"]]
        assert true[a][start_a:start_a + len(tokens)] == true[b][start_b:start_b + len(tokens)]
        disagreements = [i for i in range(len(tokens)) if true[b][start_b + i] != wrong[b][start_b + i]]
        assert set(indices).intersection(disagreements)
        if row["wrong_kind"] == "changed_forecast":
            assert len(disagreements) == 1
        else:
            assert conflict_at(tokens, wrong[b][start_b:start_b + len(tokens)]) is None
    summary = {"physical_raw_cells": sum(map(len, raw.values())), "body_cells": sum(map(len, tape.values())),
               "placebo_layouts": placebo_layouts, "control_layouts": control_layouts,
               "seconds": perf_counter() - begun}
    (RESULTS / "replay.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)


if __name__ == "__main__":
    audit()
