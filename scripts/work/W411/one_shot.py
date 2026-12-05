"""Verify the frozen W397 gate and invoke its selector on the Eye wire once."""

import argparse
from itertools import product
import json
from pathlib import Path
import sys
from time import monotonic, process_time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W397 = ROOT / "scripts/work/W397"
PRIOR = ROOT / "results/work/W397"
OUT = ROOT / "results/work/W411"
SCRATCH = ROOT / "generated/work_W411/scratch"
NOTE = ROOT / "notes/work/WORK_W411.md"
FREEZE_SHA = "a512199ae8b6be80b0c2aba301c8db84ca22f5b97a8cd88079e6d60a45cb4097"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
INPUT = SCRATCH / "frozen_input.json"
OUTPUT = SCRATCH / "frozen_output.json"
CONTROL = OUT / "controls.json"
ATTEMPT = OUT / "attempt.json"
SEAL = OUT / "seal.json"
AUDIT = OUT / "audit.json"

sys.path[:0] = [str(W397), str(ROOT / "scripts")]
import gate
import audit as frozen_audit
import factor
from common import Starts, check_plant, checked_books, model, plant, replay, samples

import certificate
import physical


def fixed_section(path):
    fixed = path.read_text().split("## Test as fixed before running\n\n", 1)[1]
    return fixed.split("\n## What was run\n", 1)[0].strip()


def context():
    freeze_path = PRIOR / "freeze.json"
    assert model.pin(freeze_path)["sha256"] == FREEZE_SHA
    frozen = gate.checked_freeze()
    assert len(frozen["pins"]) == 20
    prior_note = ROOT / "notes/work/WORK_W397.md"
    assert fixed_section(prior_note).split("\n### Follow-up", 1)[0].rstrip() + "\n" == (
        PRIOR / "protocol.md").read_text()

    seal_path, replay_path = PRIOR / "seal.json", PRIOR / "replay.json"
    seal, independent = model.read(seal_path), model.read(replay_path)
    assert seal["files"]["freeze.json"] == model.pin(freeze_path)
    assert independent["pins"]["seal.json"] == model.pin(seal_path)
    assert independent["tickets"] == 12 and frozen["utc"] < seal["utc"] < independent["utc"]
    assert all(independent["pins"][name] == seal["files"][name] for name in
               ("challenge.json", "solved.json", "judgments.json"))
    assert independent["pins"]["reveal.json"]["sha256"] == seal["answer_sha256"]

    origins = {
        "common": W397 / "common.py", "factor": W397 / "factor.py",
        "audit": W397 / "audit.py", "gate": W397 / "gate.py",
        "model": ROOT / "scripts/work/W372/model.py", "replay": ROOT / "scripts/work/W372/replay.py",
        "selector": ROOT / "scripts/work/W372/selector.py", "samples": ROOT / "scripts/work/W372/samples.py",
        "solver": ROOT / "scripts/work/W060/solver.py",
        "work.W214.source": ROOT / "scripts/work/W214/source.py",
        "core": ROOT / "scripts/work/W214/core.py",
        "lag4_isomorph_precision": ROOT / "scripts/lag4_isomorph_precision.py",
        "class_xgak": ROOT / "scripts/class_xgak.py",
        "corpus": ROOT / "scripts/corpus.py",
        "work.W292.framing": ROOT / "scripts/work/W292/framing.py",
        "work.W391.prefix_certificate": ROOT / "scripts/work/W391/prefix_certificate.py",
        "certificate": HERE / "certificate.py", "physical": HERE / "physical.py",
    }
    for module, path in origins.items():
        assert Path(sys.modules[module].__file__).resolve() == path, module
    assert model.BASE_KEYS == tuple(product(range(82), (1, -1, 3), (1, -1, 2)))
    assert (model.RADIX, model.HEAD, model.CELLS, model.TERMS) == (82, 66, 1027, 1000)
    assert model.ALPHABET == "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    assert list(model.PALETTES.items()) == [("EN", 26), ("FI", 29)]
    assert model.BODY_NAMES == ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
    assert physical.framing.NAMES == tuple(
        ("east" if name[0] == "E" else "west") + name[1:] for name in model.BODY_NAMES)
    assert factor.solve.__defaults__ == (120,) and model.CPU_LIMIT == 120

    books, counts = checked_books()
    digest = model.digest(model.dumps(counts))
    assert digest == frozen["training_counts_sha256"]
    local_paths = [Path(__file__), *(path for path in origins.values()
                                    if str(path.relative_to(ROOT)) not in frozen["pins"])]
    return books, counts, {
        "freeze": model.pin(freeze_path), "verified_frozen_pins": len(frozen["pins"]),
        "prior_seal": model.pin(seal_path), "prior_independent_replay": model.pin(replay_path),
        "fixed_test_sha256": model.digest(fixed_section(NOTE).encode()),
        "local_pins": {str(path.relative_to(ROOT)): model.pin(path) for path in local_paths},
        "settings": frozen["settings"], "training_counts_sha256": digest,
        "training_counts": {name: {"types": len(rows), "tokens": sum(row[-1] for row in rows)}
                            for name, rows in counts.items()},
    }


def checked_census(packet, counts, output, sparse=False):
    wire = packet[-1]
    assert output["decision"] in ("empty", "tie", "selected")
    assert output["cpu_seconds"] < model.CPU_LIMIT
    rectangles = frozen_audit.check(wire, output, counts)
    prefixes = certificate.prefix_report(wire, rectangles, sparse)
    assert prefixes["FI"]["complete_legal_keys"] == output["keys"]
    emitted = None
    if output["offer"] is not None:
        emitted = physical.reemit(packet, output["offer"], model, replay)
    return prefixes, emitted


def malformed_checks(wire):
    csv_bytes, json_bytes = physical.make_carriers(wire)
    lines = csv_bytes.splitlines()
    first = lines[1].split(b",")
    first[-1] = str((int(first[-1]) + 1) % 83).encode()
    lines[1] = b",".join(first)
    bad_head = [body.copy() for body in wire]
    bad_head[0][0] = 65
    double = [body.copy() for body in wire]
    double[0][1] = model.HEAD
    cases = (
        ("csv digit/value", (b"\n".join(lines), json_bytes), "CSV digits disagree"),
        ("common head", physical.make_carriers(bad_head), "Wrong common reset head"),
        ("adjacent double", physical.make_carriers(double), "Adjacent ciphertext double"),
    )
    rejected = []
    for name, carriers, message in cases:
        try:
            physical.rebuild(*carriers, model)
        except ValueError as error:
            assert message in str(error), (name, str(error))
            rejected.append(name)
        else:
            raise AssertionError(f"Malformed control accepted: {name}")
    return rejected


def controls(books, counts, provenance):
    assert not CONTROL.exists()
    start_utc, start = model.utc(), process_time()
    tiny = certificate.tiny_controls()
    results = {}
    later_66 = 0
    rejected = None
    for language in model.PALETTES:
        seed = ("W411-wrapper", language)
        parent = plant(Starts(books[language], range(17, 21)), seed)
        check_plant(parent, books[language], language)
        siblings = gate.twins(parent["wire"], seed)
        assert len(siblings) == 2 and siblings[0]["wire"] != siblings[1]["wire"]
        rows = []
        for i, ticket in enumerate([parent, *siblings]):
            wire = ticket["wire"]
            assert wire is not None
            packet = physical.rebuild(*physical.make_carriers(wire), model)
            assert packet[-1] == wire
            output = factor.solve(wire, counts, model.CPU_LIMIT)
            prefixes, emitted = checked_census(packet, counts, output)
            if i == 0:
                offer = output["offer"]
                assert offer is not None and offer["text"] == parent["plain"]
                assert offer["key"] == parent["key"] and offer["language"] == language
                assert emitted["bodies"] == len(model.BODY_NAMES)
                distance = None
                later_66 += sum(body[1:].count(model.HEAD) for body in wire)
            else:
                distance = samples.check_null(parent["wire"], wire)
                assert output["decision"] == "empty" and output["keys"] == output["classes"] == 0
            rows.append({
                "kind": "plant" if i == 0 else f"Euler-{i}", "selector_cpu_seconds": output["cpu_seconds"],
                "searched": output["searched"], "legal_bases": output["legal_bases"],
                "legal_keys": output["keys"], "distinct_plaintexts": output["classes"],
                "distance": distance, "replayed": emitted,
                "first_joint_empty": {name: value["joint_first_empty"] for name, value in prefixes.items()},
            })
        results[language] = rows
        if language == "EN":
            rejected = malformed_checks(parent["wire"])
    assert later_66 > 0 and len(rejected) == 3
    model.write(CONTROL, {"provenance": provenance, "started_utc": start_utc, "finished_utc": model.utc(),
                          "cpu_seconds": process_time() - start, "tiny": tiny, "packets": results,
                          "plant_later_66s": later_66, "malformed_rejected": rejected})
    print("Physical handoff and independent prefix controls passed.")


def load_eye():
    data = {CSV: CSV.read_bytes(), JSON: JSON.read_bytes()}
    packet = physical.rebuild(data[CSV], data[JSON], model)
    sources = {str(path.relative_to(ROOT)): {"size": len(raw), "sha256": model.digest(raw)}
               for path, raw in data.items()}
    return packet, sources


def run(counts, provenance):
    assert all(not path.exists() for path in (ATTEMPT, INPUT, OUTPUT, SEAL)), "One-shot path already used"
    assert model.read(CONTROL)["provenance"] == provenance
    packet, sources = load_eye()
    challenge = {"wire": packet[-1], "counts": counts, "freeze_sha256": FREEZE_SHA}
    model.write(INPUT, challenge)
    model.write(ATTEMPT, {
        "utc": model.utc(), "selector": "scripts/work/W397/factor.py:solve", "cpu_limit": model.CPU_LIMIT,
        "provenance": provenance, "controls": model.pin(CONTROL), "carriers": sources,
        "input": model.pin(INPUT), "frame": physical.describe(packet, model.BODY_NAMES),
    })
    started = monotonic()
    try:
        output = factor.solve(challenge["wire"], challenge["counts"], model.CPU_LIMIT)
    except Exception as error:
        output = {"decision": "invalid", "offer": None, "selector_error": repr(error)}
    elapsed = monotonic() - started
    model.write(OUTPUT, output)
    model.write(SEAL, {"utc": model.utc(), "attempt": model.pin(ATTEMPT), "frozen_output": model.pin(OUTPUT),
                       "selector_wall_seconds": elapsed})
    print(f"One sealed selector call returned {output['decision']}.")


def sealed_output():
    seal = model.read(SEAL)
    assert seal["attempt"] == model.pin(ATTEMPT) and seal["frozen_output"] == model.pin(OUTPUT)
    return seal, model.read(OUTPUT)


def audit_run(counts, provenance):
    seal, output = sealed_output()
    start = process_time()
    attempt = model.read(ATTEMPT)
    assert attempt["provenance"] == provenance and attempt["controls"] == model.pin(CONTROL)
    packet, sources = load_eye()
    assert sources == attempt["carriers"]
    assert physical.describe(packet, model.BODY_NAMES) == attempt["frame"]
    challenge = {"wire": packet[-1], "counts": counts, "freeze_sha256": FREEZE_SHA}
    assert model.dumps(challenge) == INPUT.read_bytes()
    assert model.pin(INPUT) == attempt["input"]
    prefixes, emitted = (None, None)
    if output["decision"] not in ("cap", "invalid"):
        prefixes, emitted = checked_census(packet, counts, output, sparse=True)
    record = {
        "decision": output["decision"], "seal": model.pin(SEAL), "selector_searched": output.get("searched"),
        "selector_cpu_seconds": output.get("cpu_seconds"), "selector_wall_seconds": seal["selector_wall_seconds"],
        "body_head_trials": output.get("body_head_trials"), "legal_bases": output.get("legal_bases"),
        "legal_keys": output.get("keys"), "distinct_plaintexts": output.get("classes"),
        "census_sha256": output.get("census_sha256"), "independent_census_agrees": prefixes is not None,
        "has_offer": output["offer"] is not None, "physical_offer_replay": emitted, "prefixes": prefixes,
    }
    if AUDIT.exists():
        prior = model.read(AUDIT)
        assert all(prior[name] == value for name, value in record.items())
    else:
        model.write(AUDIT, {**record, "utc": model.utc(), "audit_cpu_seconds": process_time() - start})
    print("Sealed output and both carriers verified.", json.dumps({
        name: record[name] for name in ("decision", "legal_bases", "legal_keys", "distinct_plaintexts",
                                         "independent_census_agrees", "has_offer")
    }))


def review():
    _, row = sealed_output()
    if row["offer"] is None:
        print(f"{row['decision']}: no selected bodies.")
        return
    offer = row["offer"]
    print(offer["language"], offer["key"], offer["scores"])
    for name, body in zip(model.BODY_NAMES, offer["text"]):
        print(name, model.normalized(body))


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("controls", "run", "audit", "review"))
    command = parser.parse_args().command
    if command == "review":
        review()
        return
    books, counts, provenance = context()
    if command == "controls":
        controls(books, counts, provenance)
    elif command == "run":
        run(counts, provenance)
    else:
        audit_run(counts, provenance)


if __name__ == "__main__":
    main()
