"""Verify the frozen W372 gate and run its selector once on the Eye packet."""

import argparse
from collections import Counter
import csv
import io
from itertools import permutations, product
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W372 = ROOT / "scripts/work/W372"
SOURCE_RECEIPTS = ROOT / "results/work/W372"
NOTE = ROOT / "notes/work/WORK_W391.md"
OUT = ROOT / "results/work/W391"
SCRATCH = ROOT / "generated/work_W391/scratch"
CONTROL = OUT / "controls.json"
ATTEMPT = OUT / "attempt.json"
OUTPUT = OUT / "output.json"
SEAL = OUT / "seal.json"
AUDIT = OUT / "audit.json"
INPUT = SCRATCH / "sealed_input.json"
EYE_CSV = ROOT / "data/derived/trigrams.csv"
EYE_JSON = ROOT / "data/derived/messages.json"

sys.path.insert(0, str(W372))
import replay
import model
import samples
import selector

from corpus import triangles
from work.W292 import framing
from work.W311.physical_audit import reconstruct

import prefix_certificate as audit


def local_pins():
    paths = [
        HERE / "one_shot.py", HERE / "prefix_certificate.py", ROOT / "scripts/corpus.py",
        ROOT / "scripts/work/W292/framing.py", ROOT / "scripts/work/W311/physical_audit.py",
    ]
    fixed_text = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    return {
        "files": {str(path.relative_to(ROOT)): model.pin(path) for path in paths},
        "fixed_test_sha256": model.digest(fixed_text.split(b"\n## What was run\n", 1)[0]),
    }


def verified_gate():
    freeze_path = SOURCE_RECEIPTS / "freeze.json"
    seal_path = SOURCE_RECEIPTS / "seal.json"
    evaluation_path = SOURCE_RECEIPTS / "evaluation.json"
    replay_path = SOURCE_RECEIPTS / "replay.json"
    freeze = model.read(freeze_path)
    seal = model.read(seal_path)
    evaluation = model.read(evaluation_path)
    independent = model.read(replay_path)

    assert model.pin(freeze_path) == seal["freeze"]
    assert model.pin(seal_path) == independent["seal"]
    assert seal["challenge"] == independent["challenge"]
    assert seal["answer_sha256"] == independent["answer"]["sha256"]
    assert freeze["utc"] < seal["utc"] < evaluation["utc"] < independent["utc"]
    assert len(freeze["pins"]) == 17
    for path, expected in freeze["pins"].items():
        assert model.pin(ROOT / path) == expected, path
    prior_note = ROOT / "notes/work/WORK_W372.md"
    fixed = prior_note.read_text().split("## Test as fixed before running\n\n", 1)[1]
    fixed = fixed.split("\n## What was run\n", 1)[0].strip() + "\n"
    assert fixed == (SOURCE_RECEIPTS / "protocol.md").read_text()

    assert evaluation["status"] == "passed" and evaluation["complete"]
    assert evaluation["exact_plants"] == evaluation["successful_plants"] == 4
    assert evaluation["readable_nulls"] == 0
    assert independent["tickets"] == len(evaluation["trials"]) == 12
    coverage = Counter()
    for case in evaluation["trials"].values():
        assert case["searched"] == freeze["menu"]
        assert case["cpu_seconds"] < freeze["cpu_seconds_per_ticket"]
        coverage[case["family"], case["kind"]] += 1
        if case["kind"] == "plant":
            assert case["success"] and case["readable"] and case["exact"]
            assert case["correct"] == 1027 and not case["residual_differences"]
            assert case["decision"] == "selected"
        else:
            assert not case["readable"] and case["legal_keys"] == case["distinct_texts"] == 0
            assert case["decision"] == "empty"
    assert coverage == Counter(product(("EN-1", "EN-2", "FI-1", "FI-2"),
                                       ("plant", "Euler-1", "Euler-2")))
    return freeze, {
        "receipts": {
            path.name: model.pin(path) for path in
            (freeze_path, seal_path, evaluation_path, replay_path, SOURCE_RECEIPTS / "protocol.md")
        },
        "verified_frozen_pins": len(freeze["pins"]),
        "synthetic_gate": {"exact": 4, "plants": 4, "readable_nulls": 0, "nulls": 8},
        "python": sys.version.split()[0],
    }


def verify_runtime(freeze):
    imports = {
        **{module.__name__: W372 / (module.__name__ + ".py")
           for module in (model, replay, samples, selector)},
        "solver": ROOT / "scripts/work/W060/solver.py",
        "work.W214.source": ROOT / "scripts/work/W214/source.py",
        "core": ROOT / "scripts/work/W214/core.py",
        "lag4_isomorph_precision": ROOT / "scripts/lag4_isomorph_precision.py",
        "class_xgak": ROOT / "scripts/class_xgak.py",
        "corpus": ROOT / "scripts/corpus.py",
        "work.W292.framing": ROOT / "scripts/work/W292/framing.py",
        "work.W311.physical_audit": ROOT / "scripts/work/W311/physical_audit.py",
        "prefix_certificate": HERE / "prefix_certificate.py",
    }
    for module, path in imports.items():
        assert Path(sys.modules[module].__file__).resolve() == path, module
    assert sys.version.split()[0] == freeze["python"]
    assert (model.RADIX, model.HEAD, model.CELLS, model.TERMS) == (82, 66, 1027, 1000)
    assert model.BODY_NAMES == ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
    assert framing.NAMES == tuple(
        ("east" if name[0] == "E" else "west") + name[1:] for name in model.BODY_NAMES
    )
    assert model.ALPHABET == "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    assert list(model.PALETTES.items()) == [("EN", 26), ("FI", 29)]
    assert model.KEYS == tuple(product(range(82), (1, -1, 3), (1, -1, 2), range(29)))
    assert selector.solve.__defaults__ == (120,)
    assert len(model.KEYS) == freeze["menu"] == 21402
    assert model.CPU_LIMIT == freeze["cpu_seconds_per_ticket"] == 120
    assert list(model.LENGTHS) == freeze["lengths"]
    assert model.ROOT_SEED == freeze["root_seed"]
    assert model.PREFIX == freeze["prefix"] == 24
    assert model.MUTABLE == freeze["mutable_cells"] == 793
    assert list(model.TRAIN) == list(range(1, 17))
    assert [list(band) for band in model.FRESH] == freeze["fresh_runo_bands"]
    assert model.MIN_CORRECT == freeze["cell_threshold"] == 1007


def context():
    freeze, provenance = verified_gate()
    verify_runtime(freeze)
    books = samples.load_books()
    counts = samples.counts_for(books)
    independent_books = samples.audit_books()
    assert books == independent_books and counts == replay.recount(independent_books)
    digest = model.digest(model.dumps(counts))
    assert digest == freeze["training_counts_sha256"]
    training = {
        language: {"types": len(rows), "tokens": sum(row[-1] for row in rows)}
        for language, rows in counts.items()
    }
    settings = {
        "gate_provenance": provenance, "local_pins": local_pins(),
        "training_counts_sha256": digest, "training_counts": training,
    }
    return books, counts, settings


def physical_packet(csv_bytes, json_bytes):
    physical = reconstruct(csv_bytes, json_bytes, model.RADIX + 1)
    for name, message in json.loads(json_bytes)["messages"].items():
        glyphs = [
            {"row": row, "col": col, "x2": 2 * col + row % 2, "orientation": value}
            for row, line in enumerate(physical.rows[name]) for col, value in enumerate(line)
        ]
        assert message["glyphs"] == glyphs, name
    model.packet_shape(physical.bodies)
    return physical


def frame_summary(packet):
    bodies = {}
    for name, frame, body in zip(model.BODY_NAMES, packet.raw_frames, packet.bodies):
        bodies[name] = {
            "raw_index_0": frame, "body_length": len(body), "leading_66": body[0] == 66,
            "later_66_raw_indices": [i for i, label in enumerate(body[1:], 2) if label == 66],
        }
    return {
        "order": model.BODY_NAMES,
        "compared_triangles": sum(map(len, packet.wire.values())),
        "compared_orientations": sum(len(row) for panel in packet.rows.values() for row in panel),
        "retained": sum(map(len, packet.bodies)),
        "palette_size": len(packet.chart),
        "bodies": bodies,
    }


def physical_replay(packet, text, key):
    assert tuple(key) in model.KEY_SET and len(text) == len(model.BODY_NAMES)
    charts = replay.charts_for(model.RADIX)
    for name, frame, source, body in zip(framing.NAMES, packet.raw_frames, text, packet.bodies):
        encoded = replay.emit(source, key, charts=charts)
        assert encoded == body, name
        expected = packet.wire[name]
        glyphs = [frame, *encoded]
        assert len(glyphs) == len(expected), name
        rebuilt = [framing.glyph_cell(cell, glyph) for cell, glyph in zip(expected, glyphs)]
        assert rebuilt == expected, name
        rows = framing.restore_rows(rebuilt)
        assert rows == packet.rows[name], name
        assert [cell["value"] for cell in triangles(rows)] == glyphs, name
    return {"bodies": len(text), "cipher_cells": model.CELLS, "restored_frames": len(text),
            "physical_orientations": 3 * (model.CELLS + len(text))}


def make_carriers(wire):
    csv_file = io.StringIO()
    writer = csv.writer(csv_file, lineterminator="\n")
    writer.writerow(framing.CSV_FIELDS)
    messages = {}
    for i, (name, body) in enumerate(zip(framing.NAMES, wire)):
        values = [82 - i, *body]
        cells = []
        for index, value in enumerate(values):
            pair = index // 8
            direction = "down" if index % 2 else "up"
            cell = framing.glyph_cell(framing.Triangle(pair, direction, (), value), value)
            cells.append(cell)
            writer.writerow([name, index, pair, direction, "".join(map(str, cell.digits)), value])
        rows = framing.restore_rows(cells)
        messages[name] = {
            "engine_id": i, "rows": rows, "values": values, "trigrams": triangles(rows),
            "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows),
            "glyphs": [
                {"row": row, "col": col, "x2": 2 * col + row % 2, "orientation": orientation}
                for row, line in enumerate(rows) for col, orientation in enumerate(line)
            ],
        }
    return csv_file.getvalue().encode(), model.dumps({"messages": messages})


def require_rejection(check, *args):
    try:
        check(*args)
    except (ValueError, AssertionError):
        return
    raise AssertionError(f"{check.__name__} accepted an invalid control")


def half_turn(wire):
    charts = replay.charts_for(model.RADIX)
    first_chart = charts[model.HEAD]
    for left, right in permutations(range(len(wire)), 2):
        other = first_chart.index(wire[right][1])
        target = (other + model.RADIX // 2) % model.RADIX
        glyph = first_chart[target]
        if glyph in wire[left][1:3]:
            continue
        changed = [body.copy() for body in wire]
        changed[left][1] = glyph
        if not samples.full(changed):
            continue
        packet = physical_packet(*make_carriers(changed))
        assert not audit.allowed_biases([other, target], model.RADIX, 29)
        assert not replay.independent_census(packet.bodies)
        certificate = audit.prefix_audit(packet.bodies, {})
        assert all(row["joint_first_empty"] == 2 for row in certificate.values())
        return {
            "bodies": [model.BODY_NAMES[i] for i in (left, right)],
            "deletion_ranks": [target, other],
            "changed_body_index": 1,
            "matching_physical_carriers": True,
            "legal_keys": 0,
        }
    raise AssertionError("No half-turn mutation preserved the framing")


def exercise(books, counts):
    report = {}
    later_66 = 0
    first_plant = None
    tables = selector.tables_for(counts)
    models = replay.model_for(counts)
    for language in model.PALETTES:
        seed = ("W391-controls", language)
        starts = samples.Starts(books[language], model.DEVELOPMENT[0])
        plant = samples.plant(starts, (*seed, "plant"))
        samples.check_source(plant, books[language], language)
        wire = plant["wire"]
        csv_bytes, json_bytes = make_carriers(wire)
        packet = physical_packet(csv_bytes, json_bytes)
        assert packet.bodies == wire and packet.raw_frames == list(range(82, 73, -1))
        key, plain = tuple(plant["key"]), plant["plain"]
        census = replay.independent_census(packet.bodies)
        audit.prefix_audit(packet.bodies, census)
        assert census[key] == plain
        score = replay.replay_score(plain, models, language)
        assert score == selector.mean_score(plain, tables[language])
        replay_receipt = physical_replay(packet, plain, key)
        for fork in audit.fork_audit(wire):
            assert fork["palettes"][language]["allowed_biases"]

        used = [wire]
        controls = []
        for arm in (1, 2):
            null = samples.null_wire(wire, used, (*seed, "Euler", arm))
            matching_wire = null["wire"]
            assert matching_wire not in used
            used.append(matching_wire)
            changes = samples.check_null(wire, matching_wire)
            control_packet = physical_packet(*make_carriers(matching_wire))
            assert control_packet.bodies == matching_wire and control_packet.raw_frames == packet.raw_frames
            control_keys = replay.independent_census(control_packet.bodies)
            audit.prefix_audit(control_packet.bodies, control_keys)
            controls.append({"arm": arm, "changes": changes,
                             "proposal": null["proposal"], "legal_keys": len(control_keys)})

        internal = sum(body[1:].count(model.HEAD) for body in wire)
        later_66 += internal
        report[language] = {
            "plant_key": key, "plant_legal_keys": len(census), "plant_proposal": plant["proposal"],
            "plant_score": score, "plant_physical_replay": replay_receipt,
            "later_66": internal, "euler_controls": controls,
        }
        if first_plant is None:
            first_plant = wire, csv_bytes, json_bytes

    assert later_66
    wire, csv_bytes, json_bytes = first_plant
    wrong_rows = json.loads(json_bytes)
    cell = wrong_rows["messages"][framing.NAMES[0]]["rows"][0]
    cell[0] = (cell[0] + 1) % 5
    require_rejection(physical_packet, csv_bytes, model.dumps(wrong_rows))
    wrong_head = [body.copy() for body in wire]
    wrong_head[0][0] = (wrong_head[0][1] + 1) % model.RADIX
    if wrong_head[0][0] == model.HEAD:
        wrong_head[0][0] = (model.HEAD + 1) % model.RADIX
    require_rejection(physical_packet, *make_carriers(wrong_head))
    double = [body.copy() for body in wire]
    double[0][1] = double[0][0]
    require_rejection(physical_packet, *make_carriers(double))
    return {"plants": report, "half_turn": half_turn(wire),
            "rejected": ["mismatched carrier", "wrong common head", "adjacent double"],
            "tiny_forward": audit.tiny_forward_control()}


def load_eye():
    csv_bytes, json_bytes = EYE_CSV.read_bytes(), EYE_JSON.read_bytes()
    packet = physical_packet(csv_bytes, json_bytes)
    inputs = {
        str(path.relative_to(ROOT)): {"size": len(raw), "sha256": model.digest(raw)}
        for path, raw in ((EYE_CSV, csv_bytes), (EYE_JSON, json_bytes))
    }
    return packet, inputs


def run(counts, settings):
    tables = selector.tables_for(counts)
    packet, inputs = load_eye()
    challenge = {"ticket": "W391-01", "counts": counts, "wire": packet.bodies}
    model.write(INPUT, challenge)
    model.write(ATTEMPT, {
        **settings, "ticket": challenge["ticket"], "start_utc": model.utc(),
        "eye_inputs": inputs, "input": model.pin(INPUT), "control": model.pin(CONTROL),
        "menu": len(model.KEYS), "cpu_limit_seconds": model.CPU_LIMIT,
        "framing": frame_summary(packet),
    })
    start = monotonic()
    output = selector.solve(challenge["wire"], tables)
    elapsed = monotonic() - start
    model.write(OUTPUT, output)
    model.write(SEAL, {"utc": model.utc(), "wall_seconds": elapsed,
                       "attempt": model.pin(ATTEMPT), "output": model.pin(OUTPUT)})
    print(output["decision"], output["searched"], output["cpu_seconds"])


def sealed_output():
    seal = model.read(SEAL)
    assert seal["attempt"] == model.pin(ATTEMPT) and seal["output"] == model.pin(OUTPUT)
    return model.read(ATTEMPT), model.read(OUTPUT)


def review():
    _, output = sealed_output()
    print(output["decision"])
    if output["offer"] is not None:
        for name, body in zip(model.BODY_NAMES, output["offer"]["text"]):
            print(name, model.normalized(body))


def verify(counts, settings):
    start = monotonic()
    attempt, output = sealed_output()
    for field, value in settings.items():
        assert attempt[field] == value, field
    assert attempt["control"] == model.pin(CONTROL)
    packet, inputs = load_eye()
    assert attempt["eye_inputs"] == inputs and attempt["input"] == model.pin(INPUT)
    expected_input = {"ticket": attempt["ticket"], "counts": counts, "wire": packet.bodies}
    assert INPUT.read_bytes() == model.dumps(expected_input)
    assert output["decision"] in {"empty", "tie", "selected"}
    assert 0 <= output["cpu_seconds"] < model.CPU_LIMIT
    census = replay.check(packet.bodies, output, replay.model_for(counts))
    prefix = audit.prefix_audit(packet.bodies, census)
    forks = audit.fork_audit(packet.bodies)
    physical = None
    if output["offer"] is not None:
        offer = output["offer"]
        physical = physical_replay(packet, offer["text"], offer["key"])
    model.write(AUDIT, {
        "utc": model.utc(), "wall_seconds": monotonic() - start, "seal": model.pin(SEAL),
        "legal_keys": len(census), "distinct_texts": output["classes"], "decision": output["decision"],
        "independent_census_and_scores_agree": True, "physical_offer_replay": physical,
        "prefix_audit": prefix, "fork_audit": forks,
    })
    print(output["decision"], len(census), output["classes"], "independent audit agrees")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("controls", "run", "review", "audit"))
    command = parser.parse_args().command
    if not __debug__ or not sys.dont_write_bytecode:
        parser.error("Use python3 -B with assertions enabled")
    if command == "run" and any(path.exists() for path in (INPUT, ATTEMPT, OUTPUT, SEAL, AUDIT)):
        parser.error("The one-shot artifact already exists")
    if command == "review":
        review()
        return
    books, counts, settings = context()
    if command == "controls":
        start = monotonic()
        started = model.utc()
        checks = exercise(books, counts)
        model.write(CONTROL, {**settings, "started_utc": started, "finished_utc": model.utc(),
                              "wall_seconds": monotonic() - start, **checks})
        print("controls passed")
        return
    controls = model.read(CONTROL)
    for field, value in settings.items():
        assert controls[field] == value, field
    if command == "run":
        run(counts, settings)
    else:
        verify(counts, settings)


if __name__ == "__main__":
    main()
