"""Run the frozen W102 menu, then independently verify the reset obstruction."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

import controls
import dial
import mechanical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.extend(str(ROOT / f"scripts/work/{item}") for item in ("W060", "W091"))
import framing  # noqa: E402
import gate as w060  # noqa: E402
from solver import ALPHABET, LENGTHS  # noqa: E402


FRAMED = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
HEADS = {"FRANCE": "FBKSYRDLTZAGMUNHOVCIPWEJQX", "KIRJOKANSI": "KIRJOKANSI",
         "KOLMISILMÄ": "KOLMISILMÄ"}
DIRECTIONS = {"cw": 1, "ccw": -1}
BULK = ROOT / "generated/work_W102"
RESULTS = ROOT / "results/work/W102"
NOTE = ROOT / "notes/work/WORK_W102.md"
EYE_PATHS = (ROOT / "data/derived/trigrams.csv", ROOT / "data/derived/messages.json")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def as_json(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def pin(content):
    return {"bytes": len(content), "sha256": sha256(content).hexdigest()}


def publish(name, result, bulk=None):
    if bulk is not None:
        bulk_name = BULK / f"{name}_outputs.json"
        bulk_bytes = as_json(bulk)
        bulk_name.parent.mkdir(parents=True, exist_ok=True)
        bulk_name.write_bytes(bulk_bytes)
        result["outputs"] = {**pin(bulk_bytes), "path": str(bulk_name.relative_to(ROOT)),
                             "regenerate": f"python3 -B scripts/work/W102/run.py {name}"}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{name}.json").write_bytes(as_json(result))


def menu():
    for key, head in HEADS.items():
        first = list(dict.fromkeys(head))
        order = first + [letter for letter in ALPHABET if letter not in first]
        ring = [ALPHABET.index(letter) for letter in order]
        assert len(ring) == len(set(ring)) == 83
        for label, direction in DIRECTIONS.items():
            yield f"{key}/{label}", ring, direction


def prose(stops):
    return "".join(ALPHABET[stop] for stop in stops)


def preflight():
    start, begun = perf_counter(), utc()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].encode("utf-8")
    source_pins = {str(path.relative_to(ROOT)): pin(path.read_bytes()) for path in (
        HERE / "dial.py", HERE / "mechanical.py", HERE / "controls.py", HERE / "run.py",
        ROOT / "scripts/work/W060/solver.py", ROOT / "scripts/work/W060/gate.py",
        ROOT / "scripts/work/W091/framing.py", *w060.EDITIONS.values(),
    )}
    plants, provenance = {}, {}
    for language, seed in (("EN", 102060), ("FI", 102061)):
        _, heldout = w060.halves(language)
        bodies, intervals, proposals = controls.draw_text(heldout, LENGTHS, seed)
        plants[language] = bodies
        provenance[language] = {"seed": seed, "intervals": intervals, "proposals": proposals}
    known, metrics, reset_controls = {}, {}, {}
    for name, ring, direction in menu():
        controls.edge_controls(ring, direction)
        metrics[name] = {}
        known[name] = {}
        for language, bodies in plants.items():
            rotations = []
            known[name][language] = []
            for body in bodies:
                cipher, steps = dial.encode(body, ring, direction)
                assert steps // 84 >= 3
                assert mechanical.encode(body, ring, direction) == cipher
                recovered = dial.decode(cipher, ring, direction)
                assert recovered == body == mechanical.decode(cipher, ring, direction)
                rotations.append(steps // 84)
                known[name][language].append(prose(recovered))
            metrics[name][language] = {"exact_bodies": len(bodies), "outer_full_turns": rotations}
        reset_controls[name] = controls.supplied_reset_controls(ring, direction, LENGTHS)
    result = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
              "primary_protocol": pin(protocol), "source_pins": source_pins,
              "alphabet": ALPHABET, "inner_orders": {name: prose(ring) for name, ring, _ in menu()},
              "known_text": metrics, "plants": provenance, "edge_control_settings_passed": 6,
              "reset_plants": reset_controls, "tiny_reset_controls": controls.exhaustive_tiny()}
    result.update(finished_utc=utc(), elapsed_seconds=perf_counter() - start)
    publish("preflight", result, known)


def load_eye():
    inputs = [p.read_bytes() for p in EYE_PATHS]
    packet, chart, raw, panels = framing.packet_from_inputs(*inputs)
    return packet["ciphertext"], chart, raw, panels, {
        str(path.relative_to(ROOT)): pin(content) for path, content in zip(EYE_PATHS, inputs)
    }


def bigrams(body):
    return Counter(zip(body, body[1:]))


def null_packets(bodies):
    packets = {}
    seen = {tuple(tuple(body) for body in bodies)}
    for i in range(8):
        rng = random.Random(102083 + i)
        shuffled = [w060.euler_draw(body, rng) for body in bodies]
        for before, after in zip(bodies, shuffled):
            assert len(before) == len(after)
            assert before[0] == after[0] and before[-1] == after[-1]
            assert bigrams(before) == bigrams(after)
        trail = tuple(tuple(body) for body in shuffled)
        assert trail not in seen
        seen.add(trail)
        packets[f"null_{i + 1}"] = shuffled
    return packets


def replay_panel(encoded, raw, panel):
    assert encoded == raw[1:]
    rows = framing.rebuild_rows([raw[0], *encoded], list(map(len, panel["rows"])))
    assert rows == panel["rows"]
    assert "".join("".join(map(str, row)) + "5" for row in rows) == panel["rendered_stream"]
    return sum(map(len, rows))


def evaluate(bodies, chart, raw=None, panels=None):
    settings, output = {}, {}
    for name, ring, direction in menu():
        settings[name], output[name] = {}, {}
        glyph_ring = [chart[rank] for rank in ring]
        for i, (panel_name, body) in enumerate(zip(FRAMED, bodies)):
            if panels is None:
                glyphs = [chart[rank] for rank in body]
            else:
                glyphs = framing.extract_geometry(framing.rendered_rows(panels[i]))[1:]
            path = dial.decode(body, ring, direction)
            assert path == mechanical.decode(glyphs, glyph_ring, direction)
            sentinel_cells = [cell + 1 for cell, stop in enumerate(path) if stop == 83]
            status = {"sentinel_count": len(sentinel_cells), "sentinel_raw_indices": sentinel_cells,
                      "legal_prefix_cells": sentinel_cells[0] - 1 if sentinel_cells else len(body)}
            if not sentinel_cells:
                encoded = mechanical.encode(path, glyph_ring, direction)
                assert encoded == glyphs
                assert dial.encode(path, ring, direction)[0] == body
                if raw is not None:
                    status["physical_glyphs_replayed"] = replay_panel(encoded, raw[i], panels[i])
                output[name][panel_name] = prose(path)
            settings[name][panel_name] = status
    return settings, output


def literal():
    start, begun = perf_counter(), utc()
    if not (RESULTS / "preflight.json").is_file():
        raise ValueError("Run the supplied-key controls before opening the Eye packet")
    bodies, chart, raw, panels, pins = load_eye()
    nulls = null_packets(bodies)
    eye_result, eye_output = evaluate(bodies, chart, raw, panels)
    outputs = {"eye": eye_output}
    null_results = {}
    for name, packet in nulls.items():
        null_results[name], outputs[name] = evaluate(packet, chart)
    report = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
              "eyes": pins, "body_chart": chart, "raw_frame_values": [row[0] for row in raw],
              "known_body_lengths": list(LENGTHS), "eye": eye_result, "nulls": null_results,
              "null_bodies_changed": {name: sum(a != b for a, b in zip(packet, bodies))
                                      for name, packet in nulls.items()},
              "numeric_triangles_compared": sum(map(len, raw)),
              "physical_cells_compared": sum(sum(map(len, panel["rows"])) for panel in panels)}
    publish("literal", report, outputs)


def verify_coordinate(panels, body, raw_index, value):
    """Check the saved raw location against the physical row bits."""
    triangle = panels[body]["trigrams"][raw_index]
    assert triangle["index"] == raw_index
    digits = [panels[body]["rows"][r][c] for r, c in triangle["coordinates"]]
    assert digits == triangle["digits"]
    assert value == triangle["value"] == 25 * digits[0] + 5 * digits[1] + digits[2]
    return triangle["coordinates"]


def cover(packet, chart, raw=None, panels=None):
    assert len({body[0] for body in packet}) == 1
    result = {}
    for name, ring, direction in menu():
        arcs = [dial.cumulative_steps(body, ring, direction) for body in packet]
        glyph_ring = [chart[rank] for rank in ring]
        for i, body in enumerate(packet):
            observed = ([chart[rank] for rank in body] if panels is None else
                        framing.extract_geometry(framing.rendered_rows(panels[i]))[1:])
            assert arcs[i] == mechanical.cumulative_steps(observed, glyph_ring, direction)
        counts = dial.summarize_cover(arcs, len(ring) + 1)
        witnesses = counts.pop("residue_witnesses")
        if panels is not None:
            counts["residue_witnesses"] = {}
            for residue, (body, cell, steps) in witnesses.items():
                raw_index = cell + 1
                value = raw[body][raw_index]
                assert value == chart[packet[body][cell]]
                coords = verify_coordinate(panels, body, raw_index, value)
                counts["residue_witnesses"][residue] = {
                    "panel": FRAMED[body], "raw_index": raw_index, "glyph": value,
                    "coordinates": coords, "steps": steps,
                }
        result[name] = counts
    return result


def reset_audit():
    start, begun = perf_counter(), utc()
    if not (RESULTS / "literal.json").is_file():
        raise ValueError("The literal trial precedes the reset proof")
    bodies, chart, raw, panels, pins = load_eye()
    eye = cover(bodies, chart, raw, panels)
    nulls = {name: cover(packet, chart) for name, packet in null_packets(bodies).items()}
    publish("reset-audit", {"begun_utc": begun, "finished_utc": utc(),
                            "elapsed_seconds": perf_counter() - start,
                            "eyes": pins, "eye": eye, "nulls": nulls})


if __name__ == "__main__":
    {"preflight": preflight, "literal": literal, "reset-audit": reset_audit}[sys.argv[1]]()
