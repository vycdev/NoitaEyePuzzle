"""Synthetic controls for distinguishing the raw frame from arithmetic cell zero."""

import csv
import io
import itertools

from framing import (
    CSV_FIELDS, NAMES, Triangle, compare_wires, forward, frame_packet, glyph_cell,
    opening_veto, read_csv, read_physical, replay, restore_rows,
)


def fixture(lengths, palette, key):
    triples = {}
    for ranks in itertools.product(sorted(palette), repeat=3):
        triples.setdefault(sum(ranks) % 83, ranks)
    if set(triples) != set(range(83)):
        raise ValueError("Synthetic forward blocks do not cover the frozen chart")

    plain, wire = [], {}
    for index, (name, length) in enumerate(zip(NAMES, lengths)):
        motif = [rank for glyph in range(index, 83, len(NAMES)) for rank in triples[glyph]]
        plain.append([29 if index % 2 else 0, *itertools.islice(itertools.cycle(motif), length - 1)])
        glyphs = [82 - index, *forward(plain[-1], key)]
        blocks = [glyphs[t:min(t + 18, len(glyphs) - 1)] for t in range(0, len(glyphs) - 1, 18)]
        blocks.append(glyphs[-1:])
        wire[name] = [
            glyph_cell(Triangle(pair, "up" if t % 2 == 0 else "down", (), glyph), glyph)
            for pair, block in enumerate(blocks) for t, glyph in enumerate(block)
        ]
    return plain, wire


def csv_fixture(wire):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(CSV_FIELDS)
    for name in NAMES:
        for index, cell in enumerate(wire[name]):
            writer.writerow(
                (name, index, cell.pair, cell.direction, "".join(map(str, cell.digits)), cell.glyph)
            )
    return stream.getvalue()


def json_fixture(rows_by_name, read_triangles):
    messages = {}
    for index, (name, rows) in enumerate(rows_by_name.items()):
        cells = read_triangles(rows)
        messages[name] = {
            "engine_id": index, "rows": rows, "trigrams": cells,
            "values": [cell["value"] for cell in cells],
            "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows),
        }
    return messages


def verify_controls(lengths, palettes, read_triangles):
    key = (1, 1)
    plain, wire = fixture(lengths, palettes["EN"], key)
    csv_text = csv_fixture(wire)
    parsed = read_csv(io.StringIO(csv_text))
    rows = {name: restore_rows(wire[name]) for name in NAMES}
    physical = read_physical(json_fixture(rows, read_triangles), read_triangles)
    compare_wires(parsed, physical, rows)

    chart, frames, ciphers = frame_packet(parsed)
    assert chart == tuple(range(83))
    assert tuple(map(len, ciphers)) == tuple(lengths)
    assert all([len(row) for row in body[-2:]] == [2, 1] for body in rows.values())
    positive = replay(parsed, rows, chart, frames, plain, key)
    heads = [cipher[0] for cipher in ciphers]
    assert not any(any(vetoes) for vetoes in opening_veto(heads, palettes).values())

    edge_keys = tuple(itertools.product((1, 82), repeat=2))
    literal_pass = {
        language: [{forward([rank], key)[0] for rank in palette} for key in edge_keys]
        for language, palette in palettes.items()
    }
    frame_cases = head_cases = boundary_comparisons = 0
    pass_counts = dict.fromkeys(palettes, 0)
    for index, name in enumerate(NAMES):
        for glyph in chart:
            changed_frames = frames.copy()
            changed_frames[index] = glyph
            trial = {**parsed, name: [glyph_cell(parsed[name][0], glyph), *parsed[name][1:]]}
            assert frame_packet(trial) == (chart, changed_frames, ciphers)
            frame_cases += 1

            body = parsed[name]
            trial = {**parsed, name: [body[0], glyph_cell(body[1], glyph), *body[2:]]}
            changed_ciphers = ciphers.copy()
            changed_ciphers[index] = [glyph, *ciphers[index][1:]]
            assert frame_packet(trial) == (chart, frames, changed_ciphers)
            veto = opening_veto([cipher[0] for cipher in changed_ciphers], palettes)
            head_cases += 1
            for language, verdict in veto.items():
                for possible in literal_pass[language]:
                    assert verdict == [n == index and glyph not in possible for n in range(len(NAMES))]
                    boundary_comparisons += 1
                pass_counts[language] += not any(verdict)

    bad_rows = {name: [row.copy() for row in body] for name, body in rows.items()}
    bad_rows[NAMES[-1]][-1][0] = (bad_rows[NAMES[-1]][-1][0] + 1) % 5
    bad_physical = read_physical(json_fixture(bad_rows, read_triangles), read_triangles)
    try:
        compare_wires(parsed, bad_physical, bad_rows)
    except ValueError as exc:
        assert str(exc) == f"{NAMES[-1]}: CSV and physical rows disagree"
    else:
        raise AssertionError("Corrupt physical input passed comparison")

    lines = csv_text.splitlines(keepends=True)
    first_cell_fields = lines[1].rstrip("\n").split(",")
    first_cell_fields[-1] = str((int(first_cell_fields[-1]) + 1) % 83)
    lines[1] = ",".join(first_cell_fields) + "\n"
    try:
        read_csv(lines)
    except ValueError as exc:
        assert str(exc) == f"{NAMES[0]}: CSV digits disagree with value at 0"
    else:
        raise AssertionError("Corrupt CSV value passed reconstruction")

    return {
        "positive_forward_replay": positive, "frame_only_cases": frame_cases,
        "head_only_cases": head_cases, "boundary_key_language_checks": boundary_comparisons,
        "necessary_head_pass_counts": pass_counts, "corrupt_inputs_rejected": 2,
    }
