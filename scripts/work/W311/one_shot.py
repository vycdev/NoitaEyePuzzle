"""Verify W295's freeze and make its single authorized Eye invocation."""

import argparse
import hashlib
import itertools
import json
import platform
import secrets
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W295 = ROOT / "scripts/work/W295"
NOTE = ROOT / "notes/work/WORK_W311.md"
OUT = ROOT / "results/work/W311"
SCRATCH = ROOT / "generated/work_W311/scratch"
FROZEN = ROOT / "results/work/W295/freeze.json"
FROZEN_SHA256 = "e01ccde503ddced85ee93c8ac566f8ad25c2c4691c96457f675db6bbd9575324"
CSV = ROOT / "data/derived/trigrams.csv"
PHYSICAL = ROOT / "data/derived/messages.json"
CONTROL = OUT / "controls.json"
ATTEMPT = OUT / "attempt.json"
RECEIPT = OUT / "receipt.json"
INPUT = SCRATCH / "frozen_input.json"
OUTPUT = SCRATCH / "frozen_output.json"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def stamp(raw):
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def local_pins():
    files = [
        *(HERE / name for name in ("one_shot.py", "physical_audit.py", "controls.py")),
        ROOT / "scripts/work/W292/framing.py", ROOT / "scripts/corpus.py",
    ]
    pins = {str(path.relative_to(ROOT)): stamp(path.read_bytes()) for path in files}
    fixed_text = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    return {
        "code": pins,
        "test_protocol": stamp(fixed_text.split(b"\n## What was run\n", 1)[0]),
    }


def load_freeze():
    raw = FROZEN.read_bytes()
    assert stamp(raw)["sha256"] == FROZEN_SHA256, "The W295 freeze differs from the original commitment"
    frozen = json.loads(raw)
    for path, fingerprint in frozen["input_pins"].items():
        assert stamp((ROOT / path).read_bytes()) == fingerprint, path
    return frozen


def frozen_modules():
    sys.path[:0] = [str(W295), str(ROOT / "scripts")]
    import protocol
    import decode_gate
    import cases
    import verify
    from work.W295 import pressure

    for module in (protocol, decode_gate, cases, verify, pressure):
        assert Path(module.__file__).resolve() == W295 / f"{module.__name__.split('.')[-1]}.py"
    assert Path(cases.train.__code__.co_filename).resolve() == ROOT / "scripts/work/W214/source.py"
    assert Path(cases.load_books.__code__.co_filename).resolve() == ROOT / "scripts/work/W214/source.py"
    assert (Path(decode_gate.legal.__code__.co_filename).resolve()
            == ROOT / "scripts/work/W273/selector.py")
    return protocol, decode_gate, cases, verify, pressure


def build_counts(frozen, protocol, selector, cases, pressure):
    assert frozen["python"] == platform.python_version()
    assert (protocol.MOD, protocol.TERMS) == (83, 1000)
    settings = {
        "bodies": list(protocol.BODIES), "framed_lengths": list(protocol.LENGTHS),
        "payload_lengths": list(protocol.PAYLOAD), "indicator": protocol.INDICATOR,
        "cpu_seconds_per_packet": protocol.CPU_SECONDS, "key_count": len(protocol.KEYS),
        "palettes": {lang: sorted(palette) for lang, palette in protocol.PALETTES.items()},
        "train": list(protocol.TRAIN), "development": list(protocol.CALIBRATION),
        "fresh": [list(runes) for runes in protocol.FRESH], "seed": protocol.SEED,
        "packet_draws": protocol.PACKET_DRAWS, "source_proposals": protocol.SOURCE_DRAWS,
        "histogram_shuffle_proposals": protocol.SHUFFLE_DRAWS, "mutable": protocol.MUTABLE,
    }
    assert all(frozen[field] == actual for field, actual in settings.items())
    assert protocol.KEYS == tuple(itertools.product(range(1, 83), repeat=2))
    assert selector.legal.__defaults__ == (protocol.KEYS, protocol.MOD)
    assert (selector.CPU_SECONDS, selector.TERMS) == (120, 1000)
    assert selector.PALETTES == protocol.PALETTES
    assert frozen["cutoffs"] == {"EN": None, "FI": None}

    books = cases.load_books()
    counts = cases.train(books, protocol.TRAIN)
    model_sha = stamp(protocol.dumps(counts))["sha256"]
    assert model_sha == frozen["model_sha256"]
    assert books == pressure.independent_books()
    tokens = {}
    for language, runes in books.items():
        indexed = Counter(
            tuple(runes[number][start:start + 3])
            for number in protocol.TRAIN for start in range(len(runes[number]) - 2)
        )
        assert counts[language] == [[*triple, total] for triple, total in sorted(indexed.items())]
        tokens[language] = sum(indexed.values())
    return books, counts, {
        "sha256": model_sha, "runes": list(protocol.TRAIN),
        "trigram_types": {language: len(table) for language, table in counts.items()},
        "trigram_tokens": tokens, "independent_normalization_and_counts_agree": True,
    }


def load_eye(protocol):
    from physical_audit import reconstruct

    raw = {path: path.read_bytes() for path in (CSV, PHYSICAL)}
    physical = reconstruct(raw[CSV], raw[PHYSICAL], protocol.MOD)
    protocol.validate(physical.bodies)
    assert tuple(len(body) - 1 for body in physical.bodies) == protocol.PAYLOAD
    return physical, {str(path.relative_to(ROOT)): stamp(data) for path, data in raw.items()}


def inspect(output, ticket, physical, counts, cutoffs, protocol, verify):
    from physical_audit import prefix_certificate

    assert set(output["rows"]) == {ticket}
    row = output["rows"][ticket]
    status = row["status"]
    assert status in {"complete", "capped", "incomplete"}
    report = {
        "solver_started_utc": output["started"], "solver_finished_utc": output["finished"],
        "status": status, "selector_cpu_seconds": row["cpu_seconds"],
        "frame": physical.describe(protocol.BODIES, protocol.INDICATOR),
    }
    if status != "complete":
        assert row["offer"] is None
        return {**report, "legal_cells": None, "offer": None, "independent_census_agrees": None}

    verified = verify.check_solution(physical.bodies, row, counts, cutoffs)
    prefix = prefix_certificate(physical.bodies, protocol.BODIES, protocol.KEYS,
                                protocol.PALETTES, protocol.MOD, verified)
    offer = row["offer"]
    replay = None
    if offer is not None:
        assert [verify.emit(body, offer["key"]) for body in offer["text"]] == physical.bodies
        replay = physical.replay(offer["text"], offer["key"], protocol.INDICATOR)
    return {
        **report, "legal_cells": {language: len(rows) for language, rows in verified.items()},
        "offer": {field: offer[field] for field in ("language", "key", "score")} if offer else None,
        "independent_census_agrees": True, "offer_physical_replay": replay, "prefix_certificate": prefix,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("controls", "run", "audit"))
    command = parser.parse_args().command
    if not __debug__:
        parser.error("Run with assertions enabled.")
    if command == "run" and any(path.exists() for path in (ATTEMPT, INPUT, OUTPUT, RECEIPT)):
        parser.error("One-shot files already exist. Use audit for verification without another invocation.")
    started = utc()
    started_clock = time.monotonic()
    frozen = load_freeze()
    protocol, selector, cases, verify, pressure = frozen_modules()
    books, counts, model = build_counts(frozen, protocol, selector, cases, pressure)
    cutoffs = frozen["cutoffs"]
    pins = local_pins()
    audit_settings = {
        "freeze_sha256": FROZEN_SHA256, "verified_input_pins": len(frozen["input_pins"]),
        "python": platform.python_version(), "model": model, "cutoffs": cutoffs, "w311_pins": pins,
    }
    OUT.mkdir(parents=True, exist_ok=True)

    if command == "controls":
        from controls import exercise

        checks = exercise(books, counts, cutoffs, protocol, cases, selector, verify)
        report = {
            **audit_settings, "started_utc": started, "finished_utc": utc(),
            "wall_seconds": time.monotonic() - started_clock, **checks,
        }
        protocol.write(CONTROL, report)
        print(json.dumps(report, sort_keys=True))
        return

    controls = protocol.read(CONTROL)
    assert all(controls[field] == actual for field, actual in audit_settings.items())
    physical, sources = load_eye(protocol)
    audit_settings.update(sources=sources, controls=stamp(CONTROL.read_bytes()))

    if command == "run":
        ticket = secrets.token_hex(16)
        challenge = {"counts": counts, "cutoffs": cutoffs, "packets": {ticket: physical.bodies}}
        SCRATCH.mkdir(parents=True, exist_ok=True)
        input_sha = protocol.write(INPUT, challenge)
        attempt = {
            **audit_settings, "started_utc": started, "sealed_utc": utc(),
            "input_sha256": input_sha, "opaque_ticket": ticket, "body_order": frozen["bodies"],
            "selector": str((W295 / "decode_gate.py").relative_to(ROOT)) + ":solve_packets",
            "keys_per_language": frozen["key_count"], "menu_cells": len(cutoffs) * frozen["key_count"],
            "cpu_cap_seconds": frozen["cpu_seconds_per_packet"],
        }
        protocol.write(ATTEMPT, attempt)
        launch = time.monotonic()
        output = selector.solve_packets(protocol.read(INPUT))
        elapsed = time.monotonic() - launch
        output_sha = protocol.write(OUTPUT, output)
        report = inspect(output, ticket, physical, counts, cutoffs, protocol, verify)
        protocol.write(RECEIPT, {
            **report, "output_sha256": output_sha, "attempt": stamp(ATTEMPT.read_bytes()),
            "sealed_and_audited_utc": utc(), "selector_wall_seconds": elapsed,
            "runner_wall_seconds": time.monotonic() - started_clock,
        })
    else:
        attempt = protocol.read(ATTEMPT)
        receipt = protocol.read(RECEIPT)
        assert all(attempt[field] == actual for field, actual in audit_settings.items())
        assert receipt["attempt"] == stamp(ATTEMPT.read_bytes())
        ticket = attempt["opaque_ticket"]
        challenge = {"counts": counts, "cutoffs": cutoffs, "packets": {ticket: physical.bodies}}
        assert protocol.dumps(challenge) == INPUT.read_bytes()
        assert attempt["input_sha256"] == stamp(INPUT.read_bytes())["sha256"]
        raw_output = OUTPUT.read_bytes()
        assert receipt["output_sha256"] == stamp(raw_output)["sha256"]
        output = json.loads(raw_output)
        report = inspect(output, ticket, physical, counts, cutoffs, protocol, verify)
        assert all(receipt[field] == actual for field, actual in report.items())

    row = output["rows"][ticket]
    print(json.dumps({field: report[field] for field in (
        "status", "legal_cells", "selector_cpu_seconds", "offer", "independent_census_agrees",
    )}, sort_keys=True))
    selector.print_offer(ticket, row)


if __name__ == "__main__":
    main()
