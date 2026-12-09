"""Independent W441 selection by equality bitsets and physical trigram replay."""

import csv
import re
from collections import Counter, defaultdict
from itertools import permutations

from screen import DEVELOPMENT, FIRST, LAST, MIN_FORECASTS, PANELS, RADIUS, TRAIN, WIDTH


def bits_by_label(window):
    masks = defaultdict(int)
    for column, glyph in enumerate(window):
        masks[glyph] |= 1 << column
    return frozenset(masks.values())


def audit_menu(body, mask, radius=RADIUS, minimum=MIN_FORECASTS, first=FIRST, last=LAST):
    """Scan the full coordinate product using unordered equality classes."""
    early = (1 << TRAIN) - 1
    partitions, holdout_cells = [], []
    for row, blocked in zip(body, mask):
        partitions.append({})
        holdout_cells.append({})
        for start in range(max(0, first - radius), min(last + radius, len(row) - WIDTH) + 1):
            full = bits_by_label(row[start:start + WIDTH])
            groups = {part & early: part for part in full if part & early}
            forecasts = sum(bin(part >> TRAIN).count("1") for part in groups.values())
            partitions[-1][start] = full, groups, frozenset(groups), forecasts
            holdout_cells[-1][start] = not blocked.isdisjoint(range(start + TRAIN, start + WIDTH))

    anchors = {(row, start) for row in range(DEVELOPMENT) for start in partitions[row] if first <= start <= last}
    stages = [Counter(), Counter()]
    exact = [set(), set()]
    trained = set()
    menu = permitted = 0
    for reference, panel in permutations(range(len(body)), 2):
        if reference >= DEVELOPMENT:
            continue
        for start, (left_full, left_groups, left_train, forecasts) in partitions[reference].items():
            if (reference, start) not in anchors:
                continue
            for displacement in range(-radius, radius + 1):
                target = start + displacement
                if target not in partitions[panel]:
                    continue
                menu += 1
                clear = not (holdout_cells[reference][start] or holdout_cells[panel][target])
                permitted += clear
                right_full, right_groups, right_train, _ = partitions[panel][target]
                if left_train != right_train:
                    continue
                leg = (reference, start, panel, target)
                trained.add(leg)
                successes = ["trained"]
                if forecasts >= minimum:
                    successes.append("forecast_eligible")
                    if all((part & right_groups[cut]) == part for cut, part in left_groups.items()):
                        successes.append("forecasts_pass")
                        if left_full == right_full:
                            successes.append("exact")
                            exact[0].add(leg)
                            if clear:
                                exact[1].add(leg)
                elif left_full == right_full:
                    successes.append("exact_below_forecast_minimum")
                stages[0].update(successes)
                if clear:
                    stages[1].update(successes)

    summaries, selections = [], []
    for stat, legs in zip(stages, exact):
        by_anchor = {anchor: defaultdict(list) for anchor in anchors}
        for reference, start, panel, target in sorted(legs):
            by_anchor[reference, start][panel].append(target)
        histogram, selected = Counter(), {}
        for anchor, neighbours in by_anchor.items():
            counts = (1 + len(set(neighbours).intersection(range(6))),
                      len(set(neighbours).intersection(range(6, 9))))
            histogram[counts] += 1
            if counts[0] >= 4 and counts[1] >= 2:
                selected[anchor] = neighbours
        summaries.append({"menu_legs": menu, "score": len(selected), "stages": dict(stat),
                          "coverage": [[*k, n] for k, n in sorted(histogram.items())]})
        selections.append(selected)
    return summaries, selections, exact, trained, permitted


def chart_witness(body, leg, minimum=MIN_FORECASTS):
    reference, start, panel, target = leg
    a = body[reference][start:start + WIDTH]
    b = body[panel][target:target + WIDTH]
    assert len(a) == len(b) == WIDTH
    observed = set(zip(a[:TRAIN], b[:TRAIN]))
    assert len(observed) == len(set(a[:TRAIN])) == len(set(b[:TRAIN]))
    forecasts = [(i, a[i], b[i]) for i in range(TRAIN, WIDTH) if a[i] in a[:TRAIN]]
    assert len(forecasts) >= minimum and all((x, y) in observed for _, x, y in forecasts)
    complete = set(zip(a, b))
    assert len(complete) == len(set(a)) == len(set(b))
    assert observed <= complete
    return {"training_chart": sorted(observed), "forecasts": forecasts,
            "new_bindings": sorted(complete - observed)}


def physical_row(row, upper, lower):
    """Derive cells by walking pupil columns, without corpus.triangles."""
    if len(upper) != len(lower):
        assert len(upper) == len(lower) + 1 and len(upper) % 3 == 2
    else:
        assert len(upper) % 3 == 0
    for column in range(0, len(upper), 3):
        yield "up", ((row, column), (row, column + 1), (row + 1, column)), (
            upper[column], upper[column + 1], lower[column])
        if column + 2 < len(upper):
            yield "down", ((row + 1, column + 2), (row + 1, column + 1), (row, column + 2)), (
                lower[column + 2], lower[column + 1], upper[column + 2])


def physical_triangles(rows):
    assert len(rows) % 2 == 0
    out = []
    used = set()
    for upper_index in range(0, len(rows), 2):
        for direction, coords, digits in physical_row(upper_index, *rows[upper_index:upper_index + 2]):
            assert used.isdisjoint(coords) and all(0 <= d <= 4 for d in digits)
            used.update(coords)
            rank = int("".join(map(str, digits)), 5)
            out.append((upper_index // 2, direction, coords, digits, rank))
    assert len(used) == sum(map(len, rows))
    return out


def verify_inputs(payload, csv_path):
    by_name = defaultdict(list)
    with csv_path.open(newline="", encoding="utf-8") as source:
        for rec in csv.DictReader(source):
            rows = by_name[rec["message"]]
            assert int(rec["index"]) == len(rows)
            digits = tuple(map(int, rec["digits_base5"]))
            rows.append((int(rec["row_pair"]), rec["type"], digits, int(rec["value"])))
    ranks, physical = [], []
    for short in PANELS:
        name = {"E": "east", "W": "west"}[short[0]] + short[1:]
        row = payload[name]
        recon = physical_triangles(row["rows"])
        assert len(recon) == len(row["trigrams"]) == len(by_name[name])
        assert "5".join("".join(map(str, pupils)) for pupils in row["rows"]) + "5" == row["rendered_stream"]
        for i, (entry, tri, saved) in enumerate(zip(recon, row["trigrams"], by_name[name])):
            pair, direction, coords, digits, value = entry
            assert (tri["index"], tri["row_pair"], tri["type"], tri["coordinates"], tri["digits"], tri["value"]) == (
                i, pair, direction, list(map(list, coords)), list(digits), value)
            assert saved == (pair, direction, digits, value)
        raw = bytes(entry[-1] for entry in recon)
        assert list(raw) == row["values"]
        assert raw[0] != 66 and raw[1] == 66
        physical.append(recon[1:])
        ranks.append(raw[1:])
    return tuple(ranks), physical


def atlas_markdown(path):
    section = path.read_text(encoding="utf-8").split("## Passage table", 1)[1].split("## Context termination", 1)[0]
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|"
    records = []
    for name, left, a, b, right, c, d, offset, width in re.findall(pattern, section, re.MULTILINE):
        lo, hi, start, stop = map(int, (a, b, c, d))
        assert hi - lo == stop - start == int(width) and start - lo == int(offset)
        records.append((name, (left, right), ((lo, hi), (start, stop))))
    return records
