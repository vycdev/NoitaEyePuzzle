"""Replay the placements from physical eye rows and equality signatures."""

from collections import Counter
import json
from itertools import groupby
import sys

from screen import DATA, ROOT, PANELS, SIZE, TRAIN_COUNT, Evidence, Trigram


sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles  # noqa: E402


def physical_panel(rows):
    items = triangles(rows)
    packet = tuple(
        Trigram(item["row_pair"], item["type"], "".join(map(str, item["digits"])), item["value"])
        for item in items
    )
    coords = tuple(tuple(map(tuple, item["coordinates"])) for item in items)
    return packet, coords


def load_physical():
    raw = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    panels, coordinates, shapes = [], [], []
    for name in PANELS:
        rows = raw[name]["rows"]
        panel, coords = physical_panel(rows)
        assert [x.glyph for x in panel] == raw[name]["values"]
        panels.append(panel)
        coordinates.append(coords)
        shapes.append(tuple(map(len, rows)))
    return tuple(panels), tuple(coordinates), tuple(shapes)


def reconstitute(template, glyphs, coordinates, shape):
    """Write each synthetic glyph back to its three physical eye positions."""
    assert len(template) == len(glyphs) == len(coordinates)
    matrix = [[None] * length for length in shape]
    for glyph, triplet in zip(glyphs, coordinates):
        left, remainder = divmod(glyph, 25)
        middle, right = divmod(remainder, 5)
        for digit, (r, c) in zip((left, middle, right), triplet):
            assert matrix[r][c] is None
            matrix[r][c] = digit
    rebuilt, read_coordinates = physical_panel(matrix)
    assert coordinates == read_coordinates
    assert tuple(x.glyph for x in rebuilt) == tuple(glyphs)
    assert tuple(x.row_pair for x in template) == tuple(x.row_pair for x in rebuilt)
    return rebuilt


def rotation_views(alphabet, max_length, advance=1):
    """Row t names the emitted glyph at each site after t forward advances."""
    shift = advance % len(alphabet)
    row = tuple(alphabet)
    table = []
    for _ in range(max_length):
        table.append(row)
        row = row[shift:] + row[:shift] if shift else row
    return table


def make_rows(panel, index, arm, spelled, rotations):
    # Work in raw coordinates until recording individual evidence.
    title, clause = (s.replace(" ", "") for s in spelled)
    assert title.isalpha() and clause.isalpha() and title.isupper() and clause.isupper()
    if arm.seam:
        running_index = 0
        starts = []
        for _, group in groupby(panel, key=lambda tri: tri.row_pair):
            starts.append(running_index)
            running_index += sum(1 for _ in group)
        allowed = [x for x in starts if 2 + len(title) <= x <= len(panel) - len(clause)]
        if not allowed:
            return None
        clause_start = min(allowed)
    else:
        clause_start = 2 + len(title) * arm.issuer
    if clause_start + len(clause) > len(panel):
        return None
    pieces = ([("issuer", 2, title)] if arm.issuer else []) + [("preamble", clause_start, clause)]
    return tuple(
        Evidence(index, raw - 1, field, letter, panel[raw].glyph,
                 rotations[raw - 1].index(panel[raw].glyph))
        for field, start, word in pieces
        for raw, letter in enumerate(word, start)
    )


def first_difference(rows):
    glyphs = [x.rank for x in rows]
    letters = "".join(x.letter for x in rows)
    # While the prefixes agree, a conflicting cell breaks one or both directions.
    for j, (letter, glyph) in enumerate(zip(letters, glyphs)):
        first_letter = letters.index(letter)
        first_glyph = glyphs.index(glyph)
        if first_letter != first_glyph:
            if first_letter < j:
                return "split", rows[first_letter], rows[j]
            return "merge", rows[first_glyph], rows[j]
    return None


def roundtrip(rows, rotations):
    positions = [x.rank for x in rows]
    letters = "".join(x.letter for x in rows)
    encoded = tuple(rotations[x.cell][positions[letters.index(x.letter)]] for x in rows)
    decoded = "".join(letters[positions.index(x.rank)] for x in rows)
    assert encoded == tuple(x.glyph for x in rows)
    assert decoded == letters


def evaluate(packet, raw_spelling, alphabet, settings):
    assert len(alphabet) == SIZE
    report = {}
    length = max(map(len, packet)) - 1
    tables = {step: rotation_views(alphabet, length, step) for step in {arm.step for arm in settings}}
    for arm in settings:
        rotations = tables[arm.step]
        all_rows = [make_rows(panel, n, arm, raw_spelling, rotations) for n, panel in enumerate(packet)]
        local = []
        for rows in all_rows:
            discrepancy = "geometry" if rows is None else first_difference(rows)
            if discrepancy is None:
                roundtrip(rows, rotations)
            local.append({"fits": discrepancy is None, "conflict": discrepancy})

        cumulative = []
        first_six = all_rows[:TRAIN_COUNT]
        for n in range(1, TRAIN_COUNT + 1):
            if None in first_six[:n]:
                cumulative.append("geometry")
            else:
                cumulative.append(first_difference(sum(first_six[:n], ())))
        chart = None
        held = None
        if cumulative[-1] is None:
            train = sum(first_six, ())
            roundtrip(train, rotations)
            symbols = "".join(x.letter for x in train)
            chart = tuple((c, train[symbols.index(c)].rank) for c in sorted(set(symbols)))
            held = []
            for rows in all_rows[TRAIN_COUNT:]:
                if rows is None:
                    held.append({"predictions": [], "conflict": "geometry", "qualifies": False})
                    continue
                anchors = [train[symbols.index(x.letter)] for x in rows]
                expected = [rotations[x.cell][anchor.rank] for x, anchor in zip(rows, anchors)]
                forecasts = [(x, y) for x, y in zip(rows, expected) if x.field == "preamble"]
                error = next(
                    (("holdout", anchor, row) for row, y, anchor in zip(rows, expected, anchors) if row.glyph != y),
                    None,
                )
                qualifies = error is None and len(forecasts) >= 6
                if qualifies:
                    roundtrip(train + rows, rotations)
                held.append({"predictions": forecasts, "conflict": error, "qualifies": qualifies})
        report[arm.name] = {
            "local": local,
            "cumulative": cumulative,
            "chart": chart,
            "held": held,
            "score": sum(item["qualifies"] for item in held or ()),
        }
    return report


def verify_placements(direct, physical, spelling, alphabet, arm, normalize, placement):
    length = max(map(len, physical)) - 1
    rotations = rotation_views(alphabet, length, arm.step)
    ranks = {glyph: i for i, glyph in enumerate(alphabet)}
    for index, (indexed_panel, physical_panel) in enumerate(zip(direct, physical)):
        observed = placement(indexed_panel, index, arm, normalize(spelling), ranks)
        rebuilt = make_rows(physical_panel, index, arm, spelling, rotations)
        if observed != rebuilt:
            mismatch = next(
                ((left, right) for left, right in zip(observed or (), rebuilt or ()) if left != right),
                None,
            )
            raise AssertionError((index, arm, mismatch, len(observed or ()), len(rebuilt or ())))


def hist(values):
    return dict(sorted(Counter(values).items()))
