"""Verify the W273 freeze and run its unchanged selector once on the canonical Eyes."""

import argparse
import hashlib
import json
import platform
import secrets
import subprocess
import sys
import time
from pathlib import Path

from controls import verify_controls
from framing import NAMES, compare_wires, frame_packet, opening_veto, read_csv, read_physical, replay


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W292.md"
OUT = ROOT / "results/work/W292"
BULK = ROOT / "generated/work_W292/scratch"
INPUT = BULK / "selector_input.json"
OUTPUT = BULK / "selector_output.json"
ATTEMPT = OUT / "attempt.json"
RECEIPT = OUT / "receipt.json"
FROZEN = ROOT / "results/work/W273/freeze.json"
FROZEN_SHA256 = "e5451010a9a3ba9587b76b6f9c8acf3cc7c388bdc90aee79da3f0217fc7d9719"
CSV = ROOT / "data/derived/trigrams.csv"
PHYSICAL = ROOT / "data/derived/messages.json"
PINNED = {
    *(f"data/reference_texts/kalevala_{edition}.txt" for edition in ("english_pg5186", "finnish_pg7000")),
    *(f"results/work/W273/{name}" for name in (
        "calibration.json", "healing.json", "pressure.json", "protocol.md", "repeat_domain.json",
        "source_stress_1_41.json", "source_stress_42_82.json", "verify_dev.json", "window_capacity.json",
    )),
    "scripts/class_xgak.py", "scripts/lag4_isomorph_precision.py",
    "scripts/work/W214/core.py", "scripts/work/W214/source.py",
    *(f"scripts/work/W273/{name}.py" for name in (
        "audit", "gate", "healing", "pressure", "repeat_domain", "samples", "selector",
        "source_stress", "spec", "verify_dev", "window_capacity",
    )),
}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(raw):
    return {"size": len(raw), "sha256": sha256(raw)}


def protocol_hash():
    raw = NOTE.read_bytes()
    protocol = raw.split(b"## Test as fixed before running\n", 1)[1]
    return sha256(protocol.split(b"\n## What was run\n", 1)[0])


def verify_freeze():
    raw = FROZEN.read_bytes()
    assert sha256(raw) == FROZEN_SHA256, "The W273 freeze differs from the committed one"
    frozen = json.loads(raw)
    declared = frozen["code_and_inputs"]
    assert set(declared) == PINNED, "The frozen path list differs from W273's exact allowlist"
    for path, expected in declared.items():
        assert fingerprint((ROOT / path).read_bytes()) == expected, path
    return frozen


def model_preflight(frozen):
    from spec import BODIES, CALIBRATION, CPU_SECONDS, FRESH, KEYS, LENGTHS, MOD, PALETTES, TERMS, TRAIN, dumps
    from verify_dev import verify_normalization
    import samples

    assert frozen["python"] == platform.python_version()
    assert (MOD, TERMS) == (83, 1009)
    assert (list(BODIES), list(LENGTHS)) == (frozen["bodies"], frozen["lengths"])
    assert len(KEYS) == frozen["key_menu"] == 6724
    assert KEYS == tuple((a, b) for a in range(1, MOD) for b in range(1, MOD))
    assert CPU_SECONDS == frozen["cpu_seconds_per_packet"] == 120
    assert {name: sorted(palette) for name, palette in PALETTES.items()} == frozen["rank_palettes"]
    assert list(TRAIN) == frozen["train_runes"] == list(range(1, 17))
    assert list(CALIBRATION) == frozen["calibration_runes"]
    assert [list(partition) for partition in FRESH] == frozen["fresh_runes"]
    assert Path(samples.train.__code__.co_filename) == ROOT / "scripts/work/W214/source.py"

    counts = samples.train(samples.load_books(), TRAIN)
    _, independent = verify_normalization()
    digest = sha256(dumps(counts))
    assert digest == frozen["trained_model_sha256"]
    assert counts == independent

    calibration = json.loads((ROOT / "results/work/W273/calibration.json").read_bytes())
    assert frozen["cutoffs"] == calibration["cutoffs"] == {"EN": None, "FI": None}
    nulls = [row for row in calibration["tickets"].values() if row["kind"] in {"histogram", "euler"}]
    assert len(nulls) == 24 and all(row["status"] == "complete" and not row["scores"] for row in nulls)
    return counts, {
        "sha256": digest, "train_runes": list(TRAIN), "independent_count_agreement": True,
        "unique_trigrams": {lang: len(rows) for lang, rows in counts.items()},
        "trigram_observations": {lang: sum(row[3] for row in rows) for lang, rows in counts.items()},
        "complete_empty_calibration_nulls": len(nulls), "python": platform.python_version(),
    }


def reconstruct(read_triangles, lengths):
    # Read each transcription once and fingerprint the same bytes used for reconstruction.
    csv_bytes, physical_bytes = CSV.read_bytes(), PHYSICAL.read_bytes()
    raw_sources = {str(path.relative_to(ROOT)): fingerprint(raw)
                   for path, raw in ((CSV, csv_bytes), (PHYSICAL, physical_bytes))}
    csv_wire = read_csv(csv_bytes.decode("utf-8").splitlines())
    messages = json.loads(physical_bytes)["messages"]
    physical_wire = read_physical(messages, read_triangles)
    rows = {name: messages[name]["rows"] for name in NAMES}
    compare_wires(csv_wire, physical_wire, rows)

    chart, frames, ciphers = frame_packet(csv_wire)
    assert (chart, frames, ciphers) == frame_packet(physical_wire)
    assert chart == tuple(range(83))
    assert tuple(map(len, ciphers)) == tuple(lengths)
    return raw_sources, csv_wire, rows, chart, frames, ciphers


def certificate(wire, rows, chart, frames, ciphers, frozen):
    heads = [cipher[0] for cipher in ciphers]
    vetoes = opening_veto(heads, frozen["rank_palettes"])
    body_rows = [
        {"body": frozen["bodies"][index], "length": len(ciphers[index]),
         "raw_index_0_frame": frames[index], "raw_index_1_glyph": wire[name][1].glyph,
         "forced_plaintext_rank": heads[index],
         "veto": {language: veto[index] for language, veto in vetoes.items()}}
        for index, name in enumerate(NAMES)
    ]
    assert all(chart[body["forced_plaintext_rank"]] == body["raw_index_1_glyph"] for body in body_rows)
    return {
        "raw_triangles_compared": sum(map(len, wire.values())),
        "physical_orientations_compared": sum(len(row) for body in rows.values() for row in body),
        "rank_chart": list(chart), "dropped_raw_index": 0, "arithmetic_head_raw_index": 1,
        "bodies": body_rows,
        "keys_vetoed_by_any_body": {language: frozen["key_menu"] if any(veto) else 0
                                    for language, veto in vetoes.items()},
        "keys_vetoed_by_each_body_individually": {language: frozen["key_menu"] if all(veto) else 0
                                                  for language, veto in vetoes.items()},
    }


def inspect_output(output, ticket, wire, rows, chart, frames, ciphers, frozen):
    from spec import text

    assert set(output["rows"]) == {ticket}
    result = output["rows"][ticket]
    offer = result["offer"]
    counts = dict.fromkeys(frozen["rank_palettes"], 0)
    keys = set()
    for row in result["census"]:
        language = row["language"]
        cell = (language, *row["key"])
        assert cell not in keys
        keys.add(cell)
        counts[language] += 1

    proof = certificate(wire, rows, chart, frames, ciphers, frozen)
    agrees_with_veto = all(counts[lang] == 0 for lang, veto in proof["keys_vetoed_by_any_body"].items() if veto)
    all_keys_vetoed = all(n == frozen["key_menu"] for n in proof["keys_vetoed_by_any_body"].values())
    re_emission = None
    if offer is not None:
        assert offer in result["census"]
        palette = set(frozen["rank_palettes"][offer["language"]])
        assert all(set(body) <= palette for body in offer["text"])
        re_emission = replay(wire, rows, chart, frames, offer["text"], offer["key"])
        for name, body in zip(frozen["bodies"], offer["text"]):
            print(f"{name}  {text(body)}")
    return {
        "started_utc": output["started"], "finished_utc": output["finished"],
        "status": result["status"], "cpu_seconds": result["cpu_seconds"],
        "legal_candidate_counts": counts, "offer": offer is not None,
        "offer_forward_replay": re_emission,
        "agrees_with_opening_veto": agrees_with_veto,
        "certified_empty": result["status"] == "complete" and agrees_with_veto and all_keys_vetoed
        and not keys and offer is None,
        "certificate": proof,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "verify"))
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    if args.command == "run" and any(path.exists() for path in (ATTEMPT, INPUT, OUTPUT, RECEIPT)):
        parser.error("A one-shot artifact already exists. Use verify to inspect the sealed run.")

    started = utc()
    begin = time.monotonic()
    frozen = verify_freeze()
    sys.path[:0] = [str(ROOT / "scripts/work/W273"), str(ROOT / "scripts")]
    from corpus import triangles
    import selector
    from spec import dumps, read, write

    assert Path(selector.__file__) == ROOT / "scripts/work/W273/selector.py"
    counts, trained = model_preflight(frozen)
    controls = verify_controls(frozen["lengths"], frozen["rank_palettes"], triangles)
    controls_finished = utc()
    sources, wire, rows, chart, frames, ciphers = reconstruct(triangles, frozen["lengths"])
    code = [HERE / name for name in ("one_shot.py", "controls.py", "framing.py")]
    code.append(ROOT / "scripts/corpus.py")
    audit = {
        "freeze_sha256": FROZEN_SHA256, "verified_pins": len(PINNED), "trained_model": trained,
        "controls": controls, "protocol_sha256": protocol_hash(), "sources": sources,
        "framing_and_runner_code": {str(path.relative_to(ROOT)): fingerprint(path.read_bytes()) for path in code},
    }

    if args.command == "run":
        ticket = secrets.token_hex(16)
        input_value = {"packets": {ticket: ciphers}, "counts": counts, "cutoffs": frozen["cutoffs"]}
        BULK.mkdir(parents=True, exist_ok=True)
        input_hash = write(INPUT, input_value)
        write(ATTEMPT, {
            **audit, "started_utc": started, "controls_finished_utc": controls_finished,
            "sealed_utc": utc(), "opaque_ticket": ticket, "input_sha256": input_hash,
            "cutoffs": frozen["cutoffs"], "body_order": frozen["bodies"], "lengths": frozen["lengths"],
            "keys_per_language": frozen["key_menu"],
            "selector_menu_cells": len(frozen["rank_palettes"]) * frozen["key_menu"],
            "selector_cpu_cap_seconds": frozen["cpu_seconds_per_packet"],
        })
        launch = time.monotonic()
        output = selector.run(INPUT, OUTPUT)
        wall = time.monotonic() - launch
        assert output == read(OUTPUT)
        run = inspect_output(output, ticket, wire, rows, chart, frames, ciphers, frozen)
        write(RECEIPT, {
            "attempt_sha256": sha256(ATTEMPT.read_bytes()), "output_sha256": sha256(OUTPUT.read_bytes()),
            "completed_utc": utc(), "selector_wall_seconds": wall,
            "runner_wall_seconds": time.monotonic() - begin, **run,
        })
    else:
        attempt = read(ATTEMPT)
        receipt = read(RECEIPT)
        assert all(attempt[field] == value for field, value in audit.items())
        assert sha256(ATTEMPT.read_bytes()) == receipt["attempt_sha256"]
        ticket = attempt["opaque_ticket"]
        packed = dumps({"packets": {ticket: ciphers}, "counts": counts, "cutoffs": frozen["cutoffs"]})
        assert packed == INPUT.read_bytes() and sha256(packed) == attempt["input_sha256"]
        raw_output = OUTPUT.read_bytes()
        assert sha256(raw_output) == receipt["output_sha256"]
        run = inspect_output(json.loads(raw_output), ticket, wire, rows, chart, frames, ciphers, frozen)
        assert all(receipt[field] == value for field, value in run.items())
    print(json.dumps({key: value for key, value in run.items() if key != "certificate"}, sort_keys=True))


if __name__ == "__main__":
    main()
