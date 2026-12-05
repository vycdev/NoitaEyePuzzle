"""Assemble the fixed W397 wire from two physical transcriptions."""

import csv
import io
import json

from corpus import triangles
from work.W292 import framing


def coordinates(rows):
    return [
        {"row": r, "col": c, "x2": 2 * c + r % 2, "orientation": value}
        for r, row in enumerate(rows) for c, value in enumerate(row)
    ]


def rebuild(csv_bytes, json_bytes, model):
    csv_wire = framing.read_csv(csv_bytes.decode("utf-8").splitlines())
    messages = json.loads(json_bytes)["messages"]
    pupil_wire = framing.read_physical(messages, triangles)
    rows = {name: messages[name]["rows"] for name in framing.NAMES}
    framing.compare_wires(csv_wire, pupil_wire, rows)
    chart, frames, bodies = framing.frame_packet(csv_wire)
    assert (chart, frames, bodies) == framing.frame_packet(pupil_wire)
    assert chart == tuple(range(model.RADIX + 1))
    for name in framing.NAMES:
        assert messages[name]["glyphs"] == coordinates(rows[name]), name
    model.packet_shape(bodies)
    return csv_wire, rows, chart, frames, bodies


def describe(packet, names):
    wire, rows, chart, frames, bodies = packet
    return {
        "compared_triangles": sum(map(len, wire.values())),
        "compared_orientations": sum(len(row) for panel in rows.values() for row in panel),
        "chart": list(chart),
        "retained": sum(map(len, bodies)),
        "bodies": [
            {"body": name, "raw_frame": frame, "length": len(body), "leading_rank": body[0],
             "later_66_raw_indices": [i for i, label in enumerate(body[1:], 2) if label == 66]}
            for name, frame, body in zip(names, frames, bodies)
        ],
    }


def reemit(packet, offer, model, replay):
    """Run the chart-list encoder and restore every raw physical position."""
    wire, rows, chart, frames, bodies = packet
    text, key = offer["text"], offer["key"]
    assert tuple(key[:3]) in model.BASE_KEYS
    assert len(key[3:]) == len(text) == len(bodies)
    size = model.PALETTES[offer["language"]]
    charts = replay.charts_for(model.RADIX)
    for name, frame, body, plain, head in zip(framing.NAMES, frames, bodies, text, key[3:]):
        assert len(body) == len(plain) and all(0 <= p < size for p in plain)
        emitted = replay.emit(plain, (*key[:3], head), charts=charts)
        assert emitted == body, name
        glyphs = [frame, *(chart[rank] for rank in emitted)]
        expected = wire[name]
        assert len(glyphs) == len(expected), name
        rebuilt = [framing.glyph_cell(cell, glyph) for cell, glyph in zip(expected, glyphs)]
        assert rebuilt == expected, name
        emitted_rows = framing.restore_rows(rebuilt)
        assert emitted_rows == rows[name], name
        assert [cell["value"] for cell in triangles(emitted_rows)] == glyphs, name
    return {"bodies": len(bodies), "retained": sum(map(len, bodies)),
            "restored_raw_frames": len(frames), "orientations": 3 * sum(map(len, wire.values()))}


def make_carriers(bodies):
    """Render a synthetic packet into both carrier formats."""
    csv_file = io.StringIO()
    writer = csv.writer(csv_file, lineterminator="\n")
    writer.writerow(framing.CSV_FIELDS)
    messages = {}
    for i, (name, body) in enumerate(zip(framing.NAMES, bodies)):
        values = [82 - i, *body]
        cells = []
        for index, value in enumerate(values):
            direction = "down" if index % 2 else "up"
            cell = framing.glyph_cell(framing.Triangle(index // 8, direction, (), value), value)
            cells.append(cell)
            writer.writerow([name, index, cell.pair, cell.direction, "".join(map(str, cell.digits)), value])
        rows = framing.restore_rows(cells)
        messages[name] = {
            "engine_id": i, "rows": rows, "values": values, "trigrams": triangles(rows),
            "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows),
            "glyphs": coordinates(rows),
        }
    return csv_file.getvalue().encode(), json.dumps({"messages": messages}).encode()
