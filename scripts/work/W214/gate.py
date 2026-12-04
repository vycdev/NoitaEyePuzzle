"""Freeze, stage, seal and evaluate the fresh W214 owner gate."""

import argparse
import subprocess
import sys
import time

from audit import audit_books, audit_models, audit_result, forward_y, paired_null_checks
from core import (
    ALPHABET, BODY_NAMES, BUDGET, BULK, HERE, HOLDOUT, KEY_COUNT, LENGTHS, MOD, NOTE, OUT,
    PALETTES, ROOT, SEED, SOURCES, TAPS, TRAIN, digest, glyph_text, no_doubles, pin, read,
    rng_for, utc, validate_packet, write,
)
from develop import case_metrics
from source import fresh, load_books, train

FROZEN = OUT / "freeze.json"
MODEL = BULK / "model.json"
PACKETS = BULK / "packets.json"
SOLUTION = BULK / "solution.json"
DECISIONS = OUT / "readability.json"
SEAL = OUT / "seal.json"
RECEIPT = OUT / "gate.json"

CODE_PATHS = (
    *(HERE / f"{stem}.py" for stem in (
        "core", "source", "solve", "audit", "develop", "pressure", "euler_dose",
        "shared_head", "worker", "gate",
    )),
    ROOT / "scripts/lag4_isomorph_precision.py",
    ROOT / "scripts/class_xgak.py",
)


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    body = note.split("## Test as fixed before running\n", 1)[1]
    return digest(body.split("\n## What was run\n", 1)[0].encode())


def path_pins():
    pinned = [*SOURCES.values(), *CODE_PATHS, MODEL,
              *(OUT / name for name in (
                  "development.json", "stress.json", "source_pressure.json",
                  "euler_dose.json", "shared_head.json",
              ))]
    return {str(path.relative_to(ROOT)): pin(path) for path in pinned}


def freeze():
    development = read(OUT / "development.json")
    stress = read(OUT / "stress.json")
    assert len(development["cases"]) == 12 and len(stress["cases"]) == 2 * len(TAPS)
    assert len(stress["engineered_aliases"]) == 8
    assert len(read(OUT / "source_pressure.json")["cases"]) == 24
    assert len(read(OUT / "euler_dose.json")["cases"]) == 112
    assert len(read(OUT / "shared_head.json")["cases"]) == 112
    books = load_books()
    model = train(books, TRAIN)
    independent = audit_books()
    assert books == independent
    audit_models(independent, TRAIN, model)
    write(MODEL, model)
    write(FROZEN, {
        "utc": utc(), "seed": SEED, "python_version": sys.version, "planned_packet_ids": 12,
        "protocol_sha256": protocol_hash(), "pins": path_pins(),
        "cutoff": development["cutoff"], "cpu_seconds_per_packet": BUDGET,
        "training_runes": TRAIN, "holdout_runes": HOLDOUT, "body_lengths": LENGTHS,
        "alphabet_prefix": ALPHABET, "palettes": {lang: sorted(p) for lang, p in PALETTES.items()},
        "taps": len(TAPS), "keys": KEY_COUNT, "key_language_cells": KEY_COUNT * len(PALETTES),
        "required_plant_passes": 3, "minimum_correct_cells": 1007,
    })
    print("Frozen", pin(FROZEN)["sha256"])


def verify_freeze():
    frozen = read(FROZEN)
    assert frozen["python_version"] == sys.version
    assert frozen["protocol_sha256"] == protocol_hash()
    assert frozen["pins"] == path_pins()
    return frozen


def generate():
    verify_freeze()
    packet, _ = fresh(load_books())
    write(PACKETS, packet)
    print("Opaque packet set", pin(PACKETS)["sha256"])


def solve():
    frozen = verify_freeze()
    started = utc()
    start = time.monotonic()
    ids = sorted(read(PACKETS)["packets"])
    results = {}
    for packet_id in ids:
        result_path = BULK / f"{packet_id}.json"
        subprocess.run(
            [sys.executable, "-B", str(HERE / "worker.py"), str(MODEL), str(PACKETS),
             packet_id, str(frozen["cutoff"]), str(result_path)],
            check=True,
        )
        results[packet_id] = read(result_path)
    write(SOLUTION, {
        "start_utc": started, "end_utc": utc(), "wall_seconds": round(time.monotonic() - start, 3),
        "packets_sha256": pin(PACKETS)["sha256"], "freeze_sha256": pin(FROZEN)["sha256"],
        "packets": results,
    })
    print("Selection output", pin(SOLUTION)["sha256"])


def readable_groups(result):
    seen = set()
    for index, row in enumerate(result["candidates"], 1):
        body_rows = tuple(map(bytes, row["text"]))
        if body_rows not in seen:
            yield index, row
            seen.add(body_rows)


def review(ids):
    rows = read(SOLUTION)["packets"]
    for packet_id in ids or sorted(rows):
        result = rows[packet_id]
        print(f"\n{packet_id}: {result['status']}, {len(result['candidates'])} legal cells, "
              f"offered={result['offered']}")
        for index, row in readable_groups(result):
            print(f"Distinct candidate at rank {index}, {row['language']}, {row['score']}")
            for name, body in zip(BODY_NAMES, row["text"]):
                print(f"{name} {glyph_text(body)}")


def seal():
    verify_freeze()
    solved = read(SOLUTION)
    assert solved["packets_sha256"] == pin(PACKETS)["sha256"]
    assert solved["freeze_sha256"] == pin(FROZEN)["sha256"]
    decisions = read(DECISIONS)
    assert set(decisions) == set(solved["packets"])
    for packet_id, result in solved["packets"].items():
        decision = decisions[packet_id]
        assert isinstance(decision["readable"], bool) and decision["reason"].strip()
        assert decision["distinct_candidates_read"] == sum(1 for _ in readable_groups(result))
        assert not decision["readable"] or decision["distinct_candidates_read"] > 0
    write(SEAL, {
        "utc": utc(), "freeze": pin(FROZEN), "packet": pin(PACKETS),
        "solution": pin(SOLUTION), "readability": pin(DECISIONS),
        "answer_sha256": read(PACKETS)["answer_sha256"],
    })
    print("Selections and manual readability judgments sealed", pin(SEAL)["sha256"])


def audit_source(books, row, band, used):
    language = row["language"]
    runes = books[language]
    numbers = HOLDOUT[band]
    label = f"{language}-{band + 1}"
    key_rng = rng_for("gate", label, "key")
    taps = key_rng.choice(TAPS)
    assert row["key"] == (*taps, key_rng.randrange(1, MOD), key_rng.randrange(MOD))
    window_rng = rng_for("gate", label, "source")
    for length, expected, p, y, proposals in zip(
        LENGTHS, row["windows"], row["text"], row["cipher"], row["proposals"]
    ):
        sizes = {n: len(runes[n]) - length + 1 for n in numbers}
        for attempt in range(1, 257):
            for _ in range(10_000):
                start = window_rng.randrange(sum(sizes.values()))
                for n, count in sizes.items():
                    if start < count:
                        break
                    start -= count
                end = start + length
                if all(n != other or end <= lo or start >= hi for other, lo, hi in used):
                    break
            else:
                raise AssertionError("Independent source start cap")
            text = list(runes[n][start:end])
            encoded = forward_y(text, row["key"])
            if no_doubles(encoded):
                break
        else:
            raise AssertionError("Independent source body cap")
        window = (n, start, end)
        assert window == expected and attempt == proposals and text == p and encoded == y
        assert all(value in PALETTES[language] for value in p)
        used.append(window)


def evaluate():
    frozen = verify_freeze()
    started = utc()
    start = time.process_time()
    sealed = read(SEAL)
    assert sealed["freeze"] == pin(FROZEN) and sealed["packet"] == pin(PACKETS)
    assert sealed["solution"] == pin(SOLUTION) and sealed["readability"] == pin(DECISIONS)
    books = load_books()
    freshly_generated, hidden = fresh(books)
    assert freshly_generated == read(PACKETS)
    assert freshly_generated["answer_sha256"] == sealed["answer_sha256"]
    independent_books = audit_books()
    assert independent_books == books
    model = audit_models(independent_books, TRAIN, read(MODEL))
    used = {language: [] for language in PALETTES}
    for answer in hidden.values():
        if answer["kind"] == "plant" and answer["row"] is not None:
            row = answer["row"]
            audit_source(independent_books, row, (answer["group"] - 1) % len(HOLDOUT),
                         used[row["language"]])
    solved = read(SOLUTION)
    decisions = read(DECISIONS)
    grading = {}
    for packet_id, result in solved["packets"].items():
        answer = hidden[packet_id]
        kind = answer["kind"]
        row = answer["row"]
        y = answer["packet"]["cipher"]
        summary = {
            "kind": kind, "group": answer["group"], "status": result["status"],
            "readable": decisions[packet_id]["readable"], "budget_cpu": result["cpu_seconds"],
            "tail_survivors": result["tail_survivors"], "offered": result["offered"],
        }
        if result["status"] != "complete":
            summary["generation_error"] = answer["packet"].get("error")
            grading[packet_id] = summary
            continue
        validate_packet(y)
        summary["candidates"] = audit_result(y, model, result, frozen["cutoff"])
        if kind == "plant":
            summary.update(case_metrics(result, row))
            summary.update({field: row[field] for field in ("language", "key", "windows", "proposals")})
            candidate = result["candidates"][0]
            replay = all(forward_y(body, candidate["key"]) == wire
                         for body, wire in zip(candidate["text"], y))
            assert replay and all(forward_y(body, row["key"]) == wire
                                  for body, wire in zip(row["text"], y))
            if summary["distinct_texts"] == 1:
                assert summary["diff"] == 0
            summary["correct_cells"] = sum(LENGTHS) - summary["diff"]
            summary["exact_original_key"] = summary["best_key"] == list(row["key"])
            summary["exact_replay"] = replay
            summary["certified_equivalent"] = replay
        else:
            summary.update(paired_null_checks(row["cipher"], y, kind == "euler"))
            summary["proposals"] = answer["packet"].get("proposals")
        grading[packet_id] = summary
    plants = [row for row in grading.values() if row["kind"] == "plant"]
    nulls = [row for row in grading.values() if row["kind"] != "plant"]
    complete_nulls = sum(row["status"] == "complete" for row in nulls)
    readable_nulls = sum(row["readable"] for row in nulls)
    passed_plants = sum(row.get("passes_recovery", False) for row in plants)
    passed = passed_plants >= 3 and complete_nulls == 8 and readable_nulls == 0
    write(RECEIPT, {
        "start_utc": started, "end_utc": utc(), "audit_cpu_seconds": round(time.process_time() - start, 3),
        "selection_wall_seconds": solved["wall_seconds"], "complete_nulls": complete_nulls,
        "passed_plants": passed_plants, "readable_nulls": readable_nulls,
        "gate": "passed" if passed else "failed", "eye_data": False,
        "seal_sha256": pin(SEAL)["sha256"], "cases": grading,
    })
    print(f"Gate {'passed' if passed else 'failed'}: {passed_plants}/4 plants, "
          f"{readable_nulls}/{complete_nulls} complete nulls readable.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "generate", "solve", "review", "seal", "evaluate"))
    parser.add_argument("packet_ids", nargs="*")
    args = parser.parse_args()
    if args.stage == "review":
        review(args.packet_ids)
    else:
        assert not args.packet_ids
        {"freeze": freeze, "generate": generate, "solve": solve, "seal": seal,
         "evaluate": evaluate}[args.stage]()


if __name__ == "__main__":
    main()
