"""Independent physical reader and diagonal enumeration for W245."""

import itertools
import json
from collections import defaultdict

from screen import JSON_PATH, LONG_NAMES, OPENING, WIDTH, coordinates


# For each physical eye, identify its triangle and place in the base-five number.
DIGIT_SLOTS = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))


def physical_triangles(rows):
    groups = defaultdict(dict)
    assert len(rows) % 2 == 0
    for row_index, row in enumerate(rows):
        pair, parity = divmod(row_index, 2)
        for column, glyph in enumerate(row):
            block, position = divmod(column, 3)
            triangle, slot = DIGIT_SLOTS[parity][position]
            assert 0 <= glyph <= 4
            groups[pair, block, triangle][slot] = (glyph, [row_index, column])
    result = []
    for (pair, _, triangle), slots in sorted(groups.items()):
        assert set(slots) == {0, 1, 2}
        digits, locations = map(list, zip(*(slots[slot] for slot in range(3))))
        result.append({
            "index": len(result), "row_pair": pair, "type": ("up", "down")[triangle],
            "coordinates": locations, "digits": digits, "value": int("".join(map(str, digits)), 5),
        })
    assert sum(map(len, rows)) == 3 * len(result)
    return result


def audit_corpus(bodies, metadata):
    document = json.loads(JSON_PATH.read_text())["messages"]
    recovered = []
    count = 0
    for name in LONG_NAMES:
        panel = document[name]
        replayed = physical_triangles(panel["rows"])
        assert replayed == panel["trigrams"]
        values = tuple(triangle["value"] for triangle in replayed)
        assert values == tuple(panel["values"])
        observed = [(t["index"], t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"])
                    for t in replayed]
        assert observed == metadata[name]
        recovered.append(values[1:])
        count += len(replayed)
    assert tuple(recovered) == bodies
    return tuple(recovered), count


def cover_from_diagonals(bodies, selected, mask_cores, width):
    lanes = defaultdict(list)
    for row in selected:
        lanes[row.first, row.second, row.displacement].append(row)
    core_cells = defaultdict(list)
    flank_cells = defaultdict(list)
    counts = {row.id: {"left": [0, 0], "right": [0, 0]} for row in selected}
    intervals = defaultdict(list)
    for row in mask_cores:
        intervals[row.first].append((row.start, row.start + row.length))
        intervals[row.second].append((row.other_start, row.other_start + row.length))

    def blocked(panel, index):
        return index < OPENING or any(start <= index < stop for start, stop in intervals[panel])

    for (a, b, d), rows in sorted(lanes.items()):
        for i in range(max(0, -d), min(len(bodies[a]), len(bodies[b]) - d)):
            j = i + d
            for row in rows:
                before = row.start - i
                after = i - (row.start + row.length - 1)
                if before <= 0 and after <= 0:
                    core_cells[a, i, b, j].append(row.id)
                    continue
                if not (1 <= max(before, after) <= width):
                    continue
                side = "left" if before > 0 else "right"
                counts[row.id][side][0] += 1
                if blocked(a, i) or blocked(b, j):
                    continue
                counts[row.id][side][1] += 1
                flank_cells[a, i, b, j].append(f"{row.id}:{side}")
    return core_cells, flank_cells, counts


def scan_runs(bodies, opportunities):
    lanes = defaultdict(set)
    for a, i, b, j in opportunities:
        lanes[a, b, j - i].add(i)
    hits = set()
    runs = []
    for (a, b, d), positions in lanes.items():
        active = []
        for i in range(min(positions), max(positions) + 2):
            if i in positions and bodies[a][i] == bodies[b][i + d]:
                active.append(i)
                hits.add((a, i, b, i + d))
            elif active:
                j = active[0]
                runs.append((a, j, b, j + d, len(active)))
                active.clear()
    return hits, tuple(sorted(runs))


def exhaustive_matching(pairs, n_panels):
    ordered = sorted(set(pairs))
    for size in range(min(len(ordered), n_panels // 2), -1, -1):
        for edges in itertools.combinations(ordered, size):
            if len(set(itertools.chain.from_iterable(edges))) == 2 * size:
                return edges
    raise AssertionError("the empty matching is always feasible")


def audit_score(bodies, opportunities, hits, score):
    found, spans = scan_runs(bodies, opportunities)
    choice = exhaustive_matching(((a, b) for a, _, b, _, size in spans if size >= 2), len(bodies))
    assert found == hits
    assert (len(choice), len(found)) == score
    return spans, choice


def audit_geometry(bodies, all_cores, selected, geometry, width=WIDTH, mask_cores=None):
    from screen import literal_hits, score

    blocked = all_cores if mask_cores is None else mask_cores
    independent_core, independent_flank, independent_counts = cover_from_diagonals(
        bodies, selected, blocked, width)
    assert independent_counts == geometry.rows
    for expected, reproduced in ((geometry.core_cells, independent_core),
                                  (geometry.flank_cells, independent_flank)):
        assert {k: sorted(v) for k, v in expected.items()} == {k: sorted(v) for k, v in reproduced.items()}

    checks = {}
    for mode, keys in (("core", independent_core), ("flank", independent_flank)):
        hits = literal_hits(keys, bodies)
        grade, expected_spans, expected_choice = score(hits)
        physical_spans, physical_choice = audit_score(bodies, keys, hits, grade)
        assert physical_spans == expected_spans and physical_choice == expected_choice
        hit_extents = []
        for a, i, b, j, size in physical_spans:
            start, stop = 0, size
            while i + start > 0 and j + start > 0 and bodies[a][i + start - 1] == bodies[b][j + start - 1]:
                start -= 1
            while i + stop < len(bodies[a]) and j + stop < len(bodies[b]) and bodies[a][i + stop] == bodies[b][j + stop]:
                stop += 1
            hit_extents.append({"selected_run": coordinates((a, i, b, j, size)),
                                "full_literal_run": coordinates((a, i + start, b, j + start, stop - start))})
        checks[mode] = {"opportunities": len(keys), "hits": len(hits), "hit_extents": hit_extents}

    equality_checks = 0
    for row in all_cores:
        for left, right in itertools.combinations(range(row.length), 2):
            a, i, b, j = row.cell(left)
            _, k, _, m = row.cell(right)
            assert (bodies[a][i] == bodies[a][k]) == (bodies[b][j] == bodies[b][m])
            equality_checks += 1
    checks["core_pattern_pair_checks"] = equality_checks
    return checks
