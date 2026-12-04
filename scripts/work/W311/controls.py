"""Check the W311 framing and audit on generated, physically serialized controls."""

import csv
import io
import json
import time

from corpus import triangles
from work.W292 import framing

from physical_audit import prefix_certificate, reconstruct, tiny_forward_control


def fixture_inputs(bodies):
    csv_buffer = io.StringIO(newline="")
    writer = csv.writer(csv_buffer, lineterminator="\n")
    writer.writerow(framing.CSV_FIELDS)
    messages = {}
    for engine_id, (name, body) in enumerate(zip(framing.NAMES, bodies)):
        grouped = []
        for index, value in enumerate([82 - engine_id, *body]):
            pair = index // 8
            direction = "down" if index % 2 else "up"
            template = framing.Triangle(pair, direction, (), value)
            cell = framing.glyph_cell(template, value)
            grouped.append(cell)
            writer.writerow([name, index, pair, direction, "".join(map(str, cell.digits)), value])
        rows = framing.restore_rows(grouped)
        messages[name] = {
            "engine_id": engine_id, "rows": rows, "trigrams": triangles(rows),
            "values": [82 - engine_id, *body],
            "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows),
        }
    return csv_buffer.getvalue().encode(), json.dumps({"messages": messages}).encode()


def require_rejection(check, expected_exception, label):
    try:
        check()
    except expected_exception:
        return label
    raise AssertionError(f"Accepted corrupt control: {label}")


def corruptions(bodies, protocol):
    csv_raw, json_raw = fixture_inputs(bodies)
    fields = csv_raw.decode().splitlines()
    parts = fields[1].split(",")
    parts[-1] = str((int(parts[-1]) + 1) % protocol.MOD)
    fields[1] = ",".join(parts)
    bad_csv = "\n".join(fields).encode()
    changed = json.loads(json_raw)
    digit = changed["messages"]["east1"]["rows"][0]
    digit[0] = (digit[0] + 1) % 5
    bad_json = json.dumps(changed).encode()

    def read_fixture(trial):
        return reconstruct(*fixture_inputs(trial), protocol.MOD, require_full_chart=False)

    def bad_boundary(index, rank):
        trial = [row[:] for row in bodies]
        trial[0][index] = rank
        physical = read_fixture(trial)
        protocol.validate(physical.bodies)

    return [
        require_rejection(lambda: reconstruct(bad_csv, json_raw, protocol.MOD), ValueError,
                          "CSV digits disagree with value"),
        require_rejection(lambda: reconstruct(csv_raw, bad_json, protocol.MOD), ValueError,
                          "JSON physical orientation disagrees with stored triangles"),
        require_rejection(lambda: bad_boundary(0, 65), ValueError, "external indicator changed"),
        require_rejection(lambda: bad_boundary(1, protocol.INDICATOR), ValueError,
                          "adjacent double at indicator join"),
    ]


def exercise(books, counts, cutoffs, protocol, cases, selector, verify):
    started = time.process_time()
    tables = selector.models(counts)
    reports = []
    rejected = None
    for language, key in (("EN", (1, 82)), ("FI", (82, 1))):
        rng = protocol.rng_for("W311-wrapper", language, "plant")
        plant = cases.make_plant(books[language], protocol.TRAIN, key, rng, [])
        if rejected is None:
            rejected = corruptions(plant["cipher"], protocol)
        for kind in protocol.KINDS:
            if kind == "plant":
                ticket = plant
                null = None
            else:
                rng = protocol.rng_for("W311-wrapper", language, kind)
                ticket = cases.make_null(plant["cipher"], kind, rng)
                null = verify.check_null(plant["cipher"], ticket["cipher"], kind)
            original = ticket["cipher"]
            physical = reconstruct(*fixture_inputs(original), protocol.MOD, require_full_chart=False)
            assert physical.raw_frames == list(range(82, 73, -1))
            assert physical.bodies == original
            protocol.validate(physical.bodies)
            solved = selector.solve_ticket(physical.bodies, tables, cutoffs)
            independent = verify.check_solution(physical.bodies, solved, counts, cutoffs)
            prefixes = prefix_certificate(physical.bodies, protocol.BODIES, protocol.KEYS,
                                          protocol.PALETTES, protocol.MOD, independent)
            offer = solved["offer"]
            replay = None
            if kind == "plant":
                assert offer is not None and tuple(offer["key"]) == key and offer["text"] == plant["text"]
                replay = physical.replay(offer["text"], key, protocol.INDICATOR)
            else:
                assert offer is None and not solved["census"], (language, kind)
            internal = sum(body[1:].count(protocol.INDICATOR) for body in physical.bodies)
            reports.append({
                "source_language": language, "kind": kind, "status": solved["status"],
                "cpu_seconds": solved["cpu_seconds"], "physical_witness": replay,
                "source_proposals": ticket.get("source_proposals"),
                "internal_indicators_preserved": internal, "matched_null_checks": null,
                "legal_counts": {name: len(rows) for name, rows in independent.items()},
                "joint_first_empty": {name: row["joint_first_empty"]
                                      for name, row in prefixes["languages"].items()},
            })
    assert any(row["internal_indicators_preserved"] for row in reports)
    tiny = tiny_forward_control()
    return {
        "tickets": reports, "rejected_corruptions": rejected, "tiny_forward": tiny,
        "cpu_seconds": time.process_time() - started,
    }
