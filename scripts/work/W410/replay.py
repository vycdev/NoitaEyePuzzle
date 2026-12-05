"""Independent geometry, forecast, gap-equality and matching replay for W410."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
from time import perf_counter

from screen import PHYSICAL
from scripts.corpus import triangles


def raw_records(rows):
    """Build raw records from pupil coordinates and account for every pupil."""
    records, covered = [], set()
    for pair, row in enumerate(range(0, len(rows), 2)):
        upper, lower = rows[row : row + 2]
        cells, remainder = divmod(len(upper) + len(lower), 3)
        assert not remainder
        for offset in range(cells):
            base = (offset // 2) * 3
            if offset % 2:
                coords = ((row + 1, base + 2), (row + 1, base + 1), (row, base + 2))
                direction = "down"
            else:
                coords = ((row, base), (row, base + 1), (row + 1, base))
                direction = "up"
            assert covered.isdisjoint(coords)
            covered.update(coords)
            digits = "".join(str(rows[y][x]) for y, x in coords)
            records.append((len(records), pair, direction, digits, int(digits, 5), coords))
    assert covered == {(i, j) for i in range(len(rows)) for j in range(len(rows[i]))}
    return records


def audit_carriers(packet, csv_rows):
    physical = json.loads(PHYSICAL.read_text(encoding="utf-8"))["messages"]
    assert tuple(physical) == tuple(csv_rows)
    row_lengths = []
    for (name, wire), panel in zip(csv_rows.items(), packet):
        message = physical[name]
        rows = [list(map(int, row)) for row in message["rendered_stream"].split("5")[:-1]]
        assert rows == message["rows"] and message["rendered_stream"].endswith("5")
        widths = tuple(map(len, rows))
        row_lengths.append(widths)
        rebuilt = raw_records(rows)
        assert [row[:-1] for row in rebuilt] == wire
        assert rebuilt == [(item["index"], item["row_pair"], item["type"],
                            "".join(map(str, item["digits"])), item["value"],
                            tuple(map(tuple, item["coordinates"]))) for item in message["trigrams"]]
        values = tuple(record[4] for record in rebuilt)
        assert values == tuple(message["values"])
        assert panel.body == values[1:]
        assert panel.starts == anchors(widths)
        assert tuple((glyph["row"], glyph["col"], glyph["x2"], glyph["orientation"])
                     for glyph in message["glyphs"]) == tuple(
                         (y, x, 2 * x + y % 2, orientation)
                         for y, row in enumerate(rows) for x, orientation in enumerate(row))
    return tuple(row_lengths)


def anchors(widths):
    return tuple(sorted({1, *(sum(widths[:row]) // 3 - 1 for row in range(2, len(widths), 2))}))


def rebuild_physical(body, widths):
    """Render a plant to pupils and re-extract it with the repository's corpus route."""
    stream = iter((0, *body))  # Synthetic raw index 0 is an external marker.
    rows = [[-1] * width for width in widths]
    for i in range(0, len(widths), 2):
        upper, lower = rows[i : i + 2]
        slab_size = (len(upper) + len(lower)) // 3
        for offset in range(slab_size):
            high, rest = divmod(next(stream), 25)
            middle, low = divmod(rest, 5)
            j = offset // 2 * 3
            if offset % 2:
                upper[j + 2], lower[j + 1], lower[j + 2] = low, middle, high
            else:
                upper[j], upper[j + 1], lower[j] = high, middle, low
    assert next(stream, None) is None and all(-1 not in row for row in rows)
    assert tuple(t["value"] for t in triangles(rows)) == (0, *body)


def audit_planted_wires(mates, plants, width, encoder, row_lengths, visible):
    from screen import REALITY, SPLASH

    inverse = {glyph: letter for (letter, _), glyph in encoder.items()}
    for mate_index, packet in enumerate(mates):
        for panel, widths in zip(packet, row_lengths):
            rebuild_physical(panel.body, widths)
        for plant in plants:
            left = packet[plant.left_panel].body
            right = packet[plant.right_panel].body
            a, b = plant.left_start, plant.right_start
            left_text, left_gap = left[a : a + 38], left[a + 38 : a + 38 + width]
            right_gap, right_text = right[b : b + width], right[b + width : b + width + 22]
            assert "".join(inverse[glyph] for glyph in left_text) == SPLASH
            if mate_index != 2:
                assert "".join(inverse[glyph] for glyph in right_text) == REALITY
                assert tuple(i for i, g in enumerate(right_text) if g in left_text) == plant.mask
            else:
                original = mates[0][plant.right_panel].body[b + width : b + width + 22]
                assert Counter(right_text) == Counter(original)
            assert Counter(Counter(left_gap).values()) == Counter(Counter(right_gap).values())
            first_names = tuple(inverse[glyph] for glyph in left_gap)
            second_names = tuple(inverse[glyph] for glyph in right_gap)
            assert (first_names != second_names) == (mate_index == 1)
            assert all((glyph in left_text) == visible for glyph in (*left_gap, *right_gap))


def windows(packet, widths, width, left, nletters, free=False):
    for i, (panel, rows) in enumerate(zip(packet, widths)):
        native = set(anchors(rows))
        for start in range(1, len(panel.body) - width - nletters + 1):
            if not free and start not in native:
                continue
            if left:
                text = panel.body[start : start + nletters]
                gap = panel.body[start + nletters : start + nletters + width]
            else:
                text = panel.body[start + width : start + width + nletters]
                gap = panel.body[start : start + width]
            yield (i, start, text, gap)


def grouped(wire, letters):
    groups = defaultdict(set)
    for glyph, letter in zip(wire, letters):
        groups[glyph].add(letter)
    return groups, any(len(values) > 1 for values in groups.values())


def gap_kinds(left, right):
    left_equal = {(i, j) for i, j in combinations(range(len(left)), 2) if left[i] == left[j]}
    right_equal = {(i, j) for i, j in combinations(range(len(right)), 2) if right[i] == right[j]}
    result = ["literal"] if left == right else []
    if left_equal and left_equal == right_equal:
        result.append("pattern")
    return tuple(result)


def component_names_compatible(head, tail, gap_pairs):
    neighbors = defaultdict(set)
    for lslot, rslot in gap_pairs:
        for x, y in zip(lslot, rslot):
            neighbors[x].add(y)
            neighbors[y].add(x)
    unseen = set(neighbors) | head.keys() | tail.keys()
    while unseen:
        stack, names = [unseen.pop()], set()
        while stack:
            glyph = stack.pop()
            names.update(head.get(glyph, ()))
            names.update(tail.get(glyph, ()))
            fresh = neighbors[glyph] & unseen
            unseen.difference_update(fresh)
            stack.extend(fresh)
        if len(names) > 1:
            return False
    return True


def check_pair(left, right, head, tail, reality):
    hnames, hconflict = head
    tnames, tconflict = tail
    mask = tuple(i for i, glyph in enumerate(right[2]) if glyph in hnames)
    correct = () if hconflict else tuple(i for i in mask if hnames[right[2][i]] == {reality[i]})
    kinds = gap_kinds(left[3], right[3])
    if hconflict:
        verdict = "splash_conflict"
    elif mask != correct:
        verdict = "wrong_forecast"
    elif tconflict:
        verdict = "reality_conflict"
    elif len(mask) < 8:
        verdict = "short_forecast"
    elif not kinds:
        verdict = "gap_shape"
    else:
        verdict = "hit" if component_names_compatible(hnames, tnames, [(left[3], right[3])]) else "gap_name"
    return verdict, mask, correct, kinds


def brute_disjoint(edges):
    panel_sets = {frozenset(edge) for edge in edges}
    for size in range(min(4, len(panel_sets)), 0, -1):
        for selected in combinations(panel_sets, size):
            if len(set.union(set(), *selected)) == size * 2:
                return size
    return 0


def score(packet, widths, splash, reality, check_all=False, free=False):
    from screen import Block, evaluate, profile

    census = {}
    visited = 0
    for width in (2, 3, 4):
        lefts = [(left, grouped(left[2], splash))
                 for left in windows(packet, widths, width, True, len(splash), free)]
        rights = [(right, grouped(right[2], reality))
                  for right in windows(packet, widths, width, False, len(reality), free)]
        if not check_all:
            lefts = [pair for pair in lefts if not pair[1][1]]
            rights = [pair for pair in rights if not pair[1][1]]
        else:
            assert_windows_match(packet, width, splash, reality, lefts, rights, free)
            main_head = [profile(left[2], splash) for left, _ in lefts]
            main_tail = [profile(right[2], reality) for right, _ in rights]
        hits = {"literal": [], "pattern": []}
        for (i, (left, head)), (j, (right, tail)) in product(enumerate(lefts), enumerate(rights)):
            if left[0] == right[0]:
                continue
            if not check_all and not gap_kinds(left[3], right[3]):
                continue
            verdict, mask, correct, kinds = check_pair(left, right, head, tail, reality)
            if check_all:
                assert (verdict, mask, correct, kinds) == evaluate(
                    Block(*left), Block(*right), main_head[i], main_tail[j], reality)
            visited += 1
            if verdict == "hit":
                for kind in kinds:
                    hits[kind].append((left, right))
        for kind, selected in hits.items():
            disjoint = brute_disjoint((left[0], right[0]) for left, right in selected)
            census[f"{kind}_{width}"] = {"placements": len(selected), "disjoint": disjoint}
    return max(s["disjoint"] for s in census.values()), census, visited


def assert_windows_match(packet, width, splash, reality, left, right, free):
    from screen import Block, blocks

    assert [Block(*row) for row, _ in left] == list(blocks(packet, width, True, len(splash), free))
    assert [Block(*row) for row, _ in right] == list(blocks(packet, width, False, len(reality), free))


def main():
    from controls import controls_iter
    from screen import NULL_SEEDS, OUT, REALITY, SPLASH, load_csv, null_packets, write_json

    start = perf_counter()
    packet, csv_rows = load_csv()
    widths = audit_carriers(packet, csv_rows)
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    eye, settings, visits = score(packet, widths, SPLASH, REALITY, check_all=True)
    assert eye == primary["eye"]["score"]
    for setting, counters in settings.items():
        assert all(primary["eye"]["settings"][setting][key] == val for key, val in counters.items())
    mate_visits = 0
    for case, arm, width, visible, plants, encoder, mates, _ in controls_iter(packet):
        audit_planted_wires(mates, plants, width, encoder, widths, visible)
        for j, mate in enumerate(mates):
            best, census, count = score(mate, widths, SPLASH, REALITY, check_all=True)
            mate_visits += count
            row = primary["controls"][case]["mates"][j]
            assert best == row["menu_score"]
            assert census[f"{arm}_{width}"] == {"disjoint": row["menu_disjoint"],
                                                 "placements": row["menu_hits"]}
    nulls = {}
    for family in NULL_SEEDS:
        scores, count = Counter(), 0
        for _, surrogate, splash, reality, _ in null_packets(packet, family):
            value, _, visits_now = score(surrogate, widths, splash, reality)
            scores[value] += 1
            count += visits_now
        assert {str(k): v for k, v in scores.items()} == primary["nulls"][family]["scores"]
        nulls[family] = {"scores": scores, "post_prefilter_visits": count}
    summary = {"physical_cells": sum(len(panel.body) + 1 for panel in packet),
               "eye_placements": visits, "synthetic_placements": mate_visits,
               "eye_settings": settings, "nulls": nulls, "seconds": perf_counter() - start}
    write_json("replay.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
