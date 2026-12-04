"""Verify W214, invoke its worker once, then audit the saved result."""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from checks import autokey_controls, framing_control, support_certificates, verify_support


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
W214 = ROOT / "scripts/work/W214"
W091 = ROOT / "scripts/work/W091"
OLD_OUT = ROOT / "results/work/W214"
OUT = ROOT / "results/work/W231"
BULK = ROOT / "generated/work_W231/scratch"
FREEZE = OLD_OUT / "freeze.json"
ORIGINAL_MODEL = ROOT / "generated/work_W214/scratch/model.json"
REBUILT_MODEL = BULK / "model.json"
PACKET = BULK / "packet.json"
RESULT = BULK / "worker_result.json"
INVOCATION = OUT / "invocation.json"
COMPLETION = OUT / "completion.json"
PREFLIGHT = OUT / "preflight.json"
EYE_CSV = ROOT / "data/derived/trigrams.csv"
EYE_JSON = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W231.md"
ORIGINAL_NOTE = ROOT / "notes/work/WORK_W214.md"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def read(path):
    return json.loads(path.read_bytes())


def relative(path):
    return str(path.relative_to(ROOT))


def describe(data):
    return {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def pin(path):
    return describe(path.read_bytes())


def write(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        handle.write("\n")


def protocol_hash(note):
    text = note.read_text(encoding="utf-8")
    body = text.split("## Test as fixed before running\n", 1)[1]
    return describe(body.split("\n## What was run\n", 1)[0].encode())["sha256"]


def verify_freeze():
    assert sys.flags.optimize == 0 and sys.flags.dont_write_bytecode
    freeze = read(FREEZE)
    assert sys.version == freeze["python_version"]
    assert protocol_hash(ORIGINAL_NOTE) == freeze["protocol_sha256"]

    seal_path = OLD_OUT / "seal.json"
    seal = read(seal_path)
    assert pin(FREEZE) == seal["freeze"]
    assert pin(OLD_OUT / "readability.json") == seal["readability"]
    gate = read(OLD_OUT / "gate.json")
    assert gate["seal_sha256"] == pin(seal_path)["sha256"]
    assert gate["gate"] == "passed" and not gate["eye_data"]
    assert (gate["passed_plants"], gate["complete_nulls"], gate["readable_nulls"]) == (4, 8, 0)
    plants = [row for row in gate["cases"].values() if row["kind"] == "plant"]
    nulls = [row for row in gate["cases"].values() if row["kind"] != "plant"]
    assert len(plants) == 4 and len(nulls) == 8
    assert all(row["status"] == "complete" and row["correct_cells"] == 1027
               and row["exact_replay"] and row["passes_recovery"] for row in plants)
    assert all(row["status"] == "complete" and row["candidates"] == 0
               and not row["readable"] for row in nulls)

    source_files = [ROOT / f"data/reference_texts/kalevala_{name}.txt"
                    for name in ("english_pg5186", "finnish_pg7000")]
    code = [W214 / f"{stem}.py" for stem in (
        "audit", "core", "develop", "euler_dose", "gate", "pressure",
        "shared_head", "solve", "source", "worker",
    )]
    dependencies = [ROOT / "scripts" / path
                    for path in ("class_xgak.py", "lag4_isomorph_precision.py")]
    receipts = [OLD_OUT / f"{name}.json" for name in (
        "development", "euler_dose", "shared_head", "source_pressure", "stress",
    )]
    paths = source_files + code + dependencies + receipts
    assert set(freeze["pins"]) == {relative(path) for path in [*paths, ORIGINAL_MODEL]}
    for path in paths:
        assert pin(path) == freeze["pins"][relative(path)], f"Pin mismatch for {relative(path)}"
    development = read(OLD_OUT / "development.json")
    scores = [row["true_score"] for row in development["cases"].values()]
    assert len(scores) == 12
    assert round(min(scores) - 0.20, 12) == development["cutoff"] == freeze["cutoff"]
    return freeze


def verify_worker_settings(freeze, core):
    assert freeze["cpu_seconds_per_packet"] == core.BUDGET == 180
    assert freeze["body_lengths"] == list(core.LENGTHS)
    assert freeze["alphabet_prefix"] == core.ALPHABET
    assert freeze["palettes"] == {language: sorted(palette)
                                  for language, palette in core.PALETTES.items()}
    assert freeze["training_runes"] == list(core.TRAIN) == list(range(1, 26))
    assert freeze["holdout_runes"] == [list(numbers) for numbers in core.HOLDOUT]
    assert freeze["taps"] == len(core.TAPS) == 448
    assert freeze["keys"] == core.KEY_COUNT == 3_049_088
    assert freeze["key_language_cells"] == core.KEY_COUNT * len(core.PALETTES) == 6_098_176
    assert freeze["cutoff"] == -2.269564446503


def prepare_model(freeze, core, source):
    if ORIGINAL_MODEL.exists():
        path = ORIGINAL_MODEL
    else:
        path = REBUILT_MODEL
        if not path.exists():
            books = source.load_books()
            raw = core.dumps(source.train(books, freeze["training_runes"]))
            assert describe(raw) == freeze["pins"][relative(ORIGINAL_MODEL)]
            with path.open("xb") as handle:
                handle.write(raw)
    assert pin(path) == freeze["pins"][relative(ORIGINAL_MODEL)]
    return path


def auxiliary_pins():
    paths = (W091 / "framing.py", W091 / "controls.py", HERE / "run.py", HERE / "checks.py")
    return {relative(path): pin(path) for path in paths}


def preflight(freeze, model, core, audit, source, framing, fixtures):
    started_utc = utc()
    start = time.monotonic()
    assert not PREFLIGHT.exists() and not INVOCATION.exists()
    books = source.load_books()
    independent_books = audit.audit_books()
    assert books == independent_books
    counts = read(model)
    models = audit.audit_models(independent_books, freeze["training_runes"], counts)
    physical_control = framing_control(framing, fixtures, core)
    controls = autokey_controls(core, audit, source, books, models, freeze)
    write(PREFLIGHT, {
        "start_utc": started_utc,
        "end_utc": utc(),
        "wall_seconds": round(time.monotonic() - start, 6),
        "freeze": pin(FREEZE),
        "original_protocol_sha256": freeze["protocol_sha256"],
        "w231_protocol_sha256": protocol_hash(NOTE),
        "sealed_gate": {"passes": 4, "matched_nulls": 8, "readable_nulls": 0},
        "pinned_paths": freeze["pins"],
        "auxiliary_code_pins": auxiliary_pins(),
        "runtime": sys.version,
        "runtime_path": sys.executable,
        "model": {"path": relative(model), **pin(model)},
        "independent_model_counts": {language: len(rows) for language, rows in counts.items()},
        "physical_control": physical_control,
        "autokey_controls": controls,
    })
    print(f"Preflight passed, including {len(controls)} synthetic packets.")


def load_eye(core, framing):
    csv_bytes = EYE_CSV.read_bytes()
    json_bytes = EYE_JSON.read_bytes()
    data_pins = {relative(EYE_CSV): describe(csv_bytes), relative(EYE_JSON): describe(json_bytes)}
    packet, chart, raw, panels = framing.packet_from_inputs(csv_bytes, json_bytes)
    ranks = packet["ciphertext"]
    core.validate_packet(ranks)
    assert set(rank for body in ranks for rank in body) == set(range(core.MOD))
    return ranks, chart, raw, panels, data_pins


def run_worker(freeze, model, core, framing):
    assert not any(path.exists() for path in (INVOCATION, COMPLETION, PACKET, RESULT))
    checked = read(PREFLIGHT)
    assert checked["freeze"] == pin(FREEZE)
    assert checked["w231_protocol_sha256"] == protocol_hash(NOTE)
    assert checked["auxiliary_code_pins"] == auxiliary_pins()
    assert checked["model"] == {"path": relative(model), **pin(model)}
    ranks, chart, raw, panels, data_pins = load_eye(core, framing)
    framing_checks = framing.verify_replay(ranks, chart, raw, panels)
    core.write(PACKET, {"packets": {"eye": ranks}})

    command = [sys.executable, "-B", relative(W214 / "worker.py"), relative(model),
               relative(PACKET), "eye", str(freeze["cutoff"]), relative(RESULT)]
    write(INVOCATION, {
        "started_utc": utc(),
        "argv": command,
        "freeze": pin(FREEZE),
        "preflight": pin(PREFLIGHT),
        "model": pin(model),
        "data": data_pins,
        "packet": pin(PACKET),
        "chart": chart,
        "framing_checks": framing_checks,
        "solver_cpu_cap": freeze["cpu_seconds_per_packet"],
    })

    start = time.monotonic()
    execution = subprocess.run(command, cwd=ROOT, check=False)
    write(COMPLETION, {
        "finished_utc": utc(),
        "worker_wall_seconds": round(time.monotonic() - start, 6),
        "returncode": execution.returncode,
        "invocation": pin(INVOCATION),
        "worker_result": pin(RESULT) if RESULT.is_file() else None,
    })
    execution.check_returncode()
    print(f"Frozen worker completed. Saved output at {relative(RESULT)}.")


def verified_result():
    invocation, completion = read(INVOCATION), read(COMPLETION)
    assert completion["invocation"] == pin(INVOCATION) and completion["returncode"] == 0
    assert completion["worker_result"] == pin(RESULT)
    assert invocation["packet"] == pin(PACKET)
    return read(RESULT)


def review(core):
    result = verified_result()
    print(f'{result["status"]}, {len(result["candidates"])} legal key/language cells, '
          f'offered={result["offered"]}, solver_cpu={result["cpu_seconds"]}')
    if result["candidates"]:
        top = result["candidates"][0]
        print(f'{top["language"]}, key={top["key"]}, score={top["score"]}')
        for name, body in zip(core.BODY_NAMES, top["text"]):
            print(f"{name} {core.glyph_text(body)}")


def audit_saved(freeze, model, core, audit, framing):
    started_utc = utc()
    start = time.process_time()
    result = verified_result()
    invocation = read(INVOCATION)
    checked = read(PREFLIGHT)
    assert invocation["freeze"] == pin(FREEZE)
    assert invocation["preflight"] == pin(PREFLIGHT)
    assert invocation["model"] == pin(model)
    assert checked["auxiliary_code_pins"] == auxiliary_pins()
    ranks, chart, raw, panels, data_pins = load_eye(core, framing)
    assert invocation["data"] == data_pins and invocation["chart"] == chart
    assert read(PACKET) == {"packets": {"eye": ranks}}
    framing_checks = framing.verify_replay(ranks, chart, raw, panels)
    assert framing_checks == invocation["framing_checks"]
    report = {
        "start_utc": started_utc,
        "worker_status": result["status"],
        "worker_cpu_seconds": result["cpu_seconds"],
        "worker_result": pin(RESULT),
        "body_cells": sum(map(len, ranks)),
        "raw_trigrams": sum(row["raw_trigrams"] for row in framing_checks),
        "physical_rows": sum(row["physical_rows"] for row in framing_checks),
        "physical_glyphs": sum(row["physical_glyphs"] for row in framing_checks),
        "row_delimiters": sum(row["row_delimiters"] for row in framing_checks),
    }

    if result["status"] == "complete":
        books = audit.audit_books()
        models = audit.audit_models(books, freeze["training_runes"], read(model))
        physical = [framing.extract_geometry(framing.rendered_rows(panel))[1:] for panel in panels]
        inventory = {value for body in physical for value in body}
        rank_by_value = {value: sum(smaller < value for smaller in inventory) for value in inventory}
        physical_ranks = [[rank_by_value[value] for value in body] for body in physical]
        assert physical_ranks == ranks
        legal_cells = audit.audit_result(physical_ranks, models, result, freeze["cutoff"])
        for candidate in result["candidates"]:
            replay = [audit.forward_y(text, candidate["key"]) for text in candidate["text"]]
            assert replay == physical_ranks
            framing.verify_replay(replay, chart, raw, panels)

        certificates = support_certificates(ranks, core.TAPS, core.MOD)
        support = verify_support(certificates, physical_ranks, core, audit)
        assert support["tail_survivors"] == result["tail_survivors"]
        report.update({
            "legal_key_language_cells": legal_cells,
            "distinct_keys": len({tuple(row["key"]) for row in result["candidates"]}),
            "offered": result["offered"],
            "forward_replayed_key_language_cells": legal_cells,
            "residual_witnesses": sum(len(row["witnesses"]) for row in certificates),
            "min_support_taps": [row["taps"] for row in certificates
                                 if row["size"] == support["min_support"]],
            **support,
        })
        write(OUT / "residual_certificates.json", {
            "packet": pin(PACKET), "panel_order": core.BODY_NAMES,
            "witness_columns": ["zero-based panel", "zero-based body offset", "residual rank"],
            "taps": certificates,
        })
    else:
        assert result["status"] == "cap" and not result["offered"]
    raw_result = RESULT.read_bytes()
    if len(raw_result) < 1024 ** 2:
        with (OUT / "worker_result.json").open("xb") as handle:
            handle.write(raw_result)
    report["end_utc"] = utc()
    report["audit_cpu_seconds"] = round(time.process_time() - start, 6)
    write(OUT / "audit.json", report)
    print(json.dumps(report, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "run", "review", "audit"))
    args = parser.parse_args()
    freeze = verify_freeze()
    sys.path[:0] = [str(W214), str(W091)]
    import audit
    import controls as fixtures
    import core
    import framing
    import source

    verify_worker_settings(freeze, core)
    OUT.mkdir(parents=True, exist_ok=True)
    BULK.mkdir(parents=True, exist_ok=True)
    model = prepare_model(freeze, core, source)
    if args.stage == "preflight":
        preflight(freeze, model, core, audit, source, framing, fixtures)
    elif args.stage == "run":
        run_worker(freeze, model, core, framing)
    elif args.stage == "review":
        review(core)
    else:
        audit_saved(freeze, model, core, audit, framing)


if __name__ == "__main__":
    main()
