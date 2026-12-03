"""Independently recover the column layout and replay split ranks as fractions."""

import csv
import json
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PHYSICAL = (0, 2, 4, 6, 8)


def load_layout(bands):
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    csv_rows = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            csv_rows[row["message"]].append(row)

    layout, values = {}, {}
    ends, triangles_checked, points_checked = [], 0, 0
    for name in NAMES:
        glyphs = {}
        triangles = defaultdict(list)
        for cell in messages[name]["glyphs"]:
            row, xpos, digit = cell["row"], cell["x2"], cell["orientation"]
            col, parity = divmod(xpos, 2)
            assert col == cell["col"] and parity == row % 2
            assert (row, col) not in glyphs
            glyphs[row, col] = digit
            block, offset = divmod(col, 3)
            faces_down = offset > 1 - parity
            triangles[row // 2, block, faces_down].append((row, col, digit))

        rows = csv_rows[name]
        canonical = bytes(int(row["value"]) for row in rows)
        hits = [(canonical.find(bytes(motif)), len(motif)) for motif in ((5, 49, 75, 54), (62, 13))]
        found = [hit for hit in hits if hit[0] >= 0]
        start = sum(min(found, key=lambda hit: hit[0])) if found else None
        ends.append(start)
        retained = defaultdict(set)
        assert len(triangles) == len(rows)
        for index, ((pair, _, faces_down), members) in enumerate(sorted(triangles.items())):
            row = rows[index]
            assert int(row["index"]) == index and int(row["row_pair"]) == pair
            assert row["type"] == ("down" if faces_down else "up")
            assert len(members) == 3
            members.sort(reverse=faces_down)
            digits = "".join(str(spot[2]) for spot in members)
            assert digits == row["digits_base5"] and int(digits, 5) == int(row["value"])
            if start is not None and index >= start:
                for r, col, _ in members:
                    retained[r].add(col)
            triangles_checked += 1
        points_checked += len(glyphs)
        layout[name] = {band: sorted(retained[band] & retained[band + 1]) if band % 2 == 0 else []
                        for band in bands}
        values[name] = {band: [glyphs[band, col] * 5 + glyphs[band + 1, col] for col in layout[name][band]]
                        for band in bands}

    row_lengths = {name: list(map(len, messages[name]["rows"])) for name in NAMES}
    return layout, values, ends, triangles_checked, points_checked, row_lengths


def bins(histogram, width):
    ordered = sorted(((-count, label) for label, count in enumerate(histogram)))
    return [next(2 - min(rank // width, 2) for rank, (_, token) in enumerate(ordered) if token == label)
            for label in range(25)]


def histogram(values, size):
    return [values.count(label) for label in range(size)]


def overlap(east, west):
    emask = sum(1 << value for value in dict.fromkeys(east))
    wmask = sum(1 << value for value in dict.fromkeys(west))
    return Fraction(bin(emask & wmask).count("1"), bin(emask | wmask).count("1"))


def replay_column(east, west, maps, east_map, west_map):
    def charted(echart, wchart):
        return overlap([echart[v] for v in east], [wchart[v] for v in west])

    pooled_column = bins(histogram(east + west, 25), 2)
    local_e = [pooled_column[v] for v in east]
    local_w = [pooled_column[v] for v in west]
    top_e, top_w = [sorted(range(3), key=lambda label: (stream.count(label), label), reverse=True)[:2]
                    for stream in (local_e, local_w)]
    return {"raw": overlap(east, west),
            **{name: charted(chart, chart) for name, chart in maps.items()},
            "pooled_column": overlap(local_e, local_w),
            "side_global": charted(east_map, west_map),
            "side_column": charted(bins(histogram(east, 25), 2), bins(histogram(west, 25), 2)),
            "top_two": overlap(top_e, top_w), "mode_match": int(top_e[0] == top_w[0])}


def replay_splits(data, published):
    all_cells = [v for panel in data for v in panel]
    width = max(map(len, data))
    maps = {f"pooled_{size}": bins(histogram(all_cells, 25), size) for size in (3, 4, 5, 8)}
    assert len(published["splits"]) == 126
    ranks, columns_checked = {}, 0
    for east, observed in zip(combinations(range(9), 5), published["splits"]):
        assert list(east) == observed["east"]
        east_panels = [data[i] for i in east]
        west_panels = [p for i, p in enumerate(data) if i not in east]
        east_map, west_map = [bins(histogram([v for p in panels for v in p], 25), 8)
                              for panels in (east_panels, west_panels)]
        matched, coverage, scores = [], [], []
        for col in range(width):
            e, w = [[panel[col] for panel in panels if len(panel) > col] for panels in (east_panels, west_panels)]
            if len(e) >= 4 and len(w) >= 2:
                matched.append(col)
                coverage.append([len(e), len(w)])
                scores.append(replay_column(e, w, maps, east_map, west_map))
        assert matched == observed["columns"] and coverage == observed["coverage"]
        if not scores:
            assert "maximum_gain" not in observed
            continue
        distinct = scores[0].keys() - {"mode_match"}
        averages = {field: sum(s[field] for s in scores) / len(scores) for field in distinct}
        assert averages == {key: Fraction(x) for key, x in observed["averages"].items()}
        assert sum(s["mode_match"] for s in scores) == observed["mode_matches"]
        side_gain = averages["side_global"] - averages["pooled_8"]
        column_gain = averages["side_column"] - averages["pooled_8"]
        assert side_gain == Fraction(observed["gains"]["side_global"])
        assert column_gain == Fraction(observed["gains"]["side_column"])
        assert observed["winner"] == ("side_global" if side_gain >= column_gain else "side_column")
        ranks[east] = max(side_gain, column_gain)
        assert ranks[east] == Fraction(observed["maximum_gain"])
        columns_checked += len(scores)
        if east == PHYSICAL and "physical_column_scores_2520" in published:
            for score, expected in zip(scores, published["physical_column_scores_2520"]):
                assert score["mode_match"] == expected["mode_match"]
                assert all(score[field] == Fraction(expected[field], 2520) for field in distinct)

    assert len(ranks) == published["support"]
    rank = sum(x >= ranks[PHYSICAL] for x in ranks.values()) if PHYSICAL in ranks else None
    assert rank == published["inclusive_rank"]
    return {"support": len(ranks), "rank": rank, "split_columns_checked": columns_checked}


def main():
    started = perf_counter()
    out = ROOT / "results/work/W187"
    primary = json.loads((out / "primary.json").read_text())
    plants = json.loads((ROOT / "generated/work_W187/plants.json").read_text())
    bands = list(map(int, primary["eye"]))
    layout, glyph_values, ends, triangles, glyphs, row_lengths = load_layout(bands)
    assert ends == primary["header_ends_exclusive"]
    result = {"csv_trigrams_checked": triangles, "physical_points_checked": glyphs, "bands": {}}
    for label, fixture in {"eye": None, **plants}.items():
        arm = {}
        for band in bands:
            key = str(band)
            assert [layout[name][band] for name in NAMES] == primary["columns"][key]
            if fixture is None:
                sequences = [glyph_values[name][band] for name in NAMES]
            else:
                rows = fixture["rows"]
                assert all(list(map(len, rows[name])) == row_lengths[name] for name in NAMES)
                sequences = [[5 * rows[name][band][col] + rows[name][band + 1][col]
                              for col in layout[name][band]] for name in NAMES]
            published = primary[label][key]
            assert list(map(len, sequences)) == published["lengths"]
            arm[key] = replay_splits(sequences, published)
        result["bands"][label] = arm
    result["runtime_seconds"] = perf_counter() - started
    (out / "replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
