"""Finite W264 traversal/slot/room menu and whole-glyph conditional null."""

import csv
import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from time import perf_counter

from replay import load_literal
from screen import CSV_INPUT, RESULT, SPLIT, inputs, visit_checks

TRAVERSALS = ("canonical", "row_local", "panel_joined")
PROJECTIONS = tuple(product(range(len(TRAVERSALS)), range(3)))
PARTITIONS = tuple(labels for labels in product(range(5), repeat=5)
                   if labels[0] == 0 and max(labels) > 0
                   and all(labels[i] <= 1 + max(labels[:i]) for i in range(1, 5)))
CHARTS = tuple(bytes(labels) + bytes(range(5, 256)) for labels in PARTITIONS)
NNULL = 199
SEED = 2641902
MAX_ATTEMPTS = 512
FIRST_MUTABLE_INDEX = 25


def path_family(count, bands):
    local = [index for up, down in bands for index in up + down[::-1]]
    joined = [index for up, _ in bands for index in up]
    joined += [index for _, down in bands for index in down[::-1]]
    framed = range(count)
    assert sorted(local) == sorted(joined) == list(framed)
    return tuple(tuple(index for index in path if index != 0) for path in (framed, local, joined))


def physical_layout(panels):
    paths = []
    fixed_strata = []
    glyphs = []
    for panel in panels:
        strata = defaultdict(list)
        for index, coords in enumerate(panel.trigrams):
            pair = coords[0][0] // 2
            which = coords[0][0] % 2
            strata[pair, which].append(index)
        bands = [(strata[pair, 0], strata[pair, 1]) for pair in sorted({p for p, _ in strata})]
        paths.append(path_family(len(panel.trigrams), bands))
        fixed_strata.append(tuple(tuple(i for i in row if i >= FIRST_MUTABLE_INDEX)
                                  for _, row in sorted(strata.items())))
        glyphs.append(tuple(tuple(panel.cells[site] for site in coords) for coords in panel.trigrams))
    return paths, fixed_strata, glyphs


def projected(glyphs, paths, traversal, slot):
    return [bytes(panel_glyphs[i][slot] for i in panel_paths[traversal])
            for panel_glyphs, panel_paths in zip(glyphs, paths)]


def measure(tapes):
    _, checked = visit_checks(tapes, SPLIT)
    counts = []
    for phase in (checked[:SPLIT], checked[SPLIT:]):
        counts.extend((sum(len(panel["matches"]) for panel in phase),
                       sum(panel["matches"].count(False) for panel in phase),
                       sum(len(panel["adjacency"]) for panel in phase),
                       sum(panel["adjacency"].count(False) for panel in phase)))
    exposed = counts[4] >= 10 and all(panel["runs"] for panel in checked[SPLIT:])
    return tuple(counts), exposed


def menu(glyphs, paths, store=False):
    best = Fraction(0)
    results = []
    signatures = set()
    for route, slot in PROJECTIONS:
        streams = projected(glyphs, paths, route, slot)
        for index, chart in enumerate(CHARTS):
            tapes = tuple(stream.translate(chart) for stream in streams)
            counts, exposed = measure(tapes)
            _, train_bad, _, train_equal, held, held_bad, pairs, held_equal = counts
            exact = exposed and not any((train_bad, train_equal, held_bad, held_equal))
            if exposed:
                # Compare exact fractions, constructing a Fraction only when the maximum changes.
                checks, correct = held + pairs, held + pairs - held_bad - held_equal
                if correct * best.denominator > best.numerator * checks:
                    best = Fraction(correct, checks)
            if store:
                rename = dict.fromkeys(b"".join(tapes))
                permutation = bytes({room: anchor for anchor, room in enumerate(rename)}.get(d, d)
                                    for d in range(5)) + bytes(range(5, 256))
                signatures.add(tuple(tape.translate(permutation) for tape in tapes))
                results.append({"route": TRAVERSALS[route], "slot": slot, "partition": index,
                                "counts": counts, "exposed": exposed, "exact": exact})
    return best, results, len(signatures)


def controls(paths):
    records = []
    for case, (route, slot) in enumerate(PROJECTIONS):
        key_index = (0, 5, 11, 17, 22, 29, 34, 41, 50)[case]
        labels = PARTITIONS[key_index]
        digits = [[d for d, group in enumerate(labels) if group == room] for room in range(1 + max(labels))]
        standard = [room for room in range(len(digits)) for _ in range(room + 1)]
        positives = []
        negatives = []
        for panel_idx, paths_for_panel in enumerate(paths):
            path = paths_for_panel[route]
            glyphs = [(0, 2, 1)] * (1 + len(path))
            for clock, index in enumerate(path):
                options = digits[standard[clock % len(standard)]]
                directions = [(clock + j + panel_idx) % 5 for j in range(3)]
                directions[slot] = options[clock % len(options)]
                glyphs[index] = tuple(directions)
            positives.append(tuple(glyphs))
            if panel_idx == SPLIT:
                # Shorten the first fully bounded visit of room 1 by one cell.
                tri = list(glyphs[path[2]])
                tri[slot] = digits[standard[3 % len(standard)]][0]
                glyphs[path[2]] = tuple(tri)
            negatives.append(tuple(glyphs))
        observed = []
        for sent in (positives, negatives):
            codes = projected(sent, paths, route, slot)
            tapes = tuple(row.translate(CHARTS[key_index]) for row in codes)
            observed.append(measure(tapes))
        assert observed[0][1] and not any(observed[0][0][i] for i in (1, 3, 5, 7))
        assert observed[1][1] and observed[1][0][5] > 0
        records.append({"route": TRAVERSALS[route], "slot": slot, "chart": labels, "outcomes": observed})
    return records


def sampled_panel(glyphs, strata, rng):
    for attempts in range(1, MAX_ATTEMPTS + 1):
        candidate = list(glyphs)
        for positions in strata:
            shuffled = [glyphs[i] for i in positions]
            rng.shuffle(shuffled)
            for index, value in zip(positions, shuffled):
                candidate[index] = value
        if all(a != b for a, b in zip(candidate, candidate[1:])):
            assert tuple(candidate[:FIRST_MUTABLE_INDEX]) == glyphs[:FIRST_MUTABLE_INDEX]
            assert all(Counter(candidate[i] for i in positions) == Counter(glyphs[i] for i in positions)
                       for positions in strata)
            return candidate, attempts
    raise TimeoutError("conditional panel shuffle exceeded its proposal cap")


def null(glyphs, strata, paths, best):
    assert all(all(a != b for a, b in zip(panel, panel[1:])) for panel in glyphs)
    rng = random.Random(SEED)
    maxima = []
    proposals = []
    for draw in range(NNULL):
        try:
            packets = [sampled_panel(row, bins, rng) for row, bins in zip(glyphs, strata)]
        except TimeoutError:
            return {"status": "UNKNOWN", "completed": draw, "proposals": proposals}
        rows, tries = zip(*packets)
        maxima.append(menu(rows, paths)[0])
        proposals.extend(tries)
    exceed = sum(value >= best for value in maxima)
    return {"status": "complete", "maxima": [str(score) for score in maxima],
            "ge": exceed, "p": (1 + exceed) / (1 + NNULL),
            "accepted": len(proposals), "proposals": sum(proposals), "max_proposals_per_panel": max(proposals)}


def independently_measure(sequence):
    boundaries = [i for i in range(1, len(sequence)) if sequence[i] != sequence[i - 1]]
    return [(sequence[a], b - a) for a, b in zip(boundaries, boundaries[1:])]


def independently_replay(panels, paths, glyphs, results):
    _, literal = load_literal()
    row_types = defaultdict(lambda: defaultdict(list))
    with CSV_INPUT.open(newline="") as handle:
        for row in csv.DictReader(handle):
            row_types[row["message"]][int(row["row_pair"])].append((int(row["index"]), row["type"]))
    raw = []
    for i, panel in enumerate(panels):
        rows = row_types[panel.name]
        ups = [[idx for idx, kind in rows[row] if kind == "up"] for row in sorted(rows)]
        downs = [[idx for idx, kind in reversed(rows[row]) if kind == "down"] for row in sorted(rows)]
        routes = [list(range(1, len(literal[panel.name]))),
                  [i for up, down in zip(ups, downs) for i in up + down if i],
                  [i for arm in (ups, downs) for row in arm for i in row if i]]
        assert tuple(map(tuple, routes)) == paths[i]
        digits = [item[2] for item in literal[panel.name]]
        assert tuple(digits) == glyphs[i]
        raw.append([[digits[j] for j in route] for route in routes])
    for row in results:
        route = TRAVERSALS.index(row["route"])
        classes = PARTITIONS[row["partition"]]
        profiles = [independently_measure([classes[values[row["slot"]]] for values in panel[route]])
                    for panel in raw]
        reference = {}
        for visit in reversed([visit for panel in profiles[:SPLIT] for visit in panel]):
            room, length = visit
            reference[room] = length
        counts = []
        for group in (profiles[:SPLIT], profiles[SPLIT:]):
            exact = [reference.get(room) == length for panel in group for room, length in panel]
            pairs = [left[1] != right[1] for panel in group for left, right in zip(panel, panel[1:])]
            counts.extend((len(exact), exact.count(False), len(pairs), pairs.count(False)))
        assert tuple(counts) == row["counts"]
        assert (counts[4] >= 10 and all(profiles[SPLIT:])) == row["exposed"]


def main():
    started = perf_counter()
    assert len(PARTITIONS) == 51
    panels = inputs()
    paths, strata, glyphs = physical_layout(panels)
    calibration = controls(paths)
    best, rows, distinct = menu(glyphs, paths, store=True)
    independently_replay(panels, paths, glyphs, rows)
    randomization = null(glyphs, strata, paths, best)
    result = {"seconds": perf_counter() - started, "settings": len(rows), "distinct_tapes": distinct,
              "controls": calibration, "partitions": PARTITIONS, "replayed": len(rows),
              "exposed": sum(row["exposed"] for row in rows), "exact": sum(row["exact"] for row in rows),
              "best": str(best), "results": rows, "null": randomization}
    (RESULT / "visit_menu.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in
                      {"results", "controls", "partitions", "null"}}))


if __name__ == "__main__":
    main()
