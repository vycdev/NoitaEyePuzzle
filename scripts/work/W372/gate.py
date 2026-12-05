"""Write-once freeze, memory-held evaluator, solver, review, seal, and audit."""

import argparse
import os
import secrets
import sys
import time

import replay
import samples
import selector
from model import (
    BULK, CELLS, CPU_LIMIT, FRESH, KEYS, LENGTHS, MIN_CORRECT, MUTABLE, NOTE,
    OUT, PALETTES, PREFIX, ROOT, ROOT_SEED, SOURCES, hamming, digest, dumps,
    normalized, pin, read, rng_for, utc, write,
)

CHALLENGE = BULK / "fresh_input.json"
SOLVED = BULK / "fresh_output.json"
JUDGMENTS = BULK / "judgments.json"
REVEAL = BULK / "fresh_reveal.json"
FREEZE = OUT / "freeze.json"
PROTOCOL = OUT / "protocol.md"
SEAL = OUT / "seal.json"
ASSESSMENT = OUT / "evaluation.json"
CODES = (
    "scripts/work/W372/model.py", "scripts/work/W372/samples.py",
    "scripts/work/W372/selector.py", "scripts/work/W372/replay.py",
    "scripts/work/W372/preflight.py", "scripts/work/W372/gate.py",
    "scripts/work/W372/rehearse.py",
    "scripts/work/W060/solver.py", "scripts/work/W214/core.py",
    "scripts/work/W214/source.py", "scripts/lag4_isomorph_precision.py",
    "scripts/class_xgak.py",
)


def freeze():
    preflight = read(OUT / "preflight.json")
    assert preflight["status"] == "pass"
    note = NOTE.read_text().split("## Test as fixed before running\n\n", 1)[1]
    protocol = note.split("\n## What was run\n", 1)[0].strip() + "\n"
    with PROTOCOL.open("x", encoding="utf-8") as stream:
        stream.write(protocol)
    receipts = [OUT / name for name in ("preflight.json", "handoff_rehearsal.json")]
    pinned = [ROOT / path for path in CODES] + [*SOURCES.values(), PROTOCOL, *receipts]
    write(FREEZE, {
        "utc": utc(),
        "pins": {str(path.relative_to(ROOT)): pin(path) for path in pinned},
        "training_counts_sha256": preflight["tetragrams_sha256"],
        "fresh_runo_bands": [list(band) for band in FRESH],
        "lengths": LENGTHS,
        "menu": len(KEYS),
        "cell_threshold": MIN_CORRECT,
        "prefix": PREFIX,
        "mutable_cells": MUTABLE,
        "cpu_seconds_per_ticket": CPU_LIMIT,
        "root_seed": ROOT_SEED,
        "python": sys.version.split()[0],
    })


def checked_freeze():
    manifest = read(FREEZE)
    assert all(pin(ROOT / path) == expected for path, expected in manifest["pins"].items())
    assert manifest["menu"] == len(KEYS) and manifest["cpu_seconds_per_ticket"] == CPU_LIMIT
    assert manifest["root_seed"] == ROOT_SEED and manifest["lengths"] == list(LENGTHS)
    return manifest


def assemble(books, counts, salt):
    opaque = [f"P{i:02d}" for i in range(1, 13)]
    rng_for("fresh", salt, "ticket-order").shuffle(opaque)
    ids = iter(opaque)
    key = {}
    packets = {}
    for language in PALETTES:
        for index, band in enumerate(FRESH, 1):
            seed = ("fresh", salt, language, index)
            family = f"{language}-{index}"
            plant_id = next(ids)
            try:
                plant = samples.plant(samples.Starts(books[language], band), seed)
            except samples.Exhausted as exc:
                plant = {"wire": None, "error": str(exc)}
            key[plant_id] = {"kind": "plant", "language": language, "family": family, **plant}
            packets[plant_id] = plant["wire"]
            drawn = []
            for arm in (1, 2):
                ticket = next(ids)
                if plant["wire"] is None:
                    null = {"wire": None, "error": "Source plant incomplete"}
                else:
                    try:
                        null = samples.null_wire(plant["wire"], [plant["wire"], *drawn],
                                                 (*seed, "Euler", arm))
                    except RuntimeError as exc:
                        null = {"wire": None, "error": str(exc)}
                    if null["wire"] is not None:
                        drawn.append(null["wire"])
                key[ticket] = {"kind": f"Euler-{arm}", "plant": plant_id, "family": family,
                               "language": language, **null}
                packets[ticket] = null["wire"]
    answer = {"salt": salt, "tickets": key}
    challenge = {"freeze_sha256": pin(FREEZE)["sha256"], "answer_sha256": digest(dumps(answer)),
                 "counts": counts, "packets": packets}
    return challenge, answer


def check_challenge():
    manifest = checked_freeze()
    challenge = read(CHALLENGE)
    assert challenge["freeze_sha256"] == pin(FREEZE)["sha256"]
    assert digest(dumps(challenge["counts"])) == manifest["training_counts_sha256"]
    assert set(challenge) == {"freeze_sha256", "answer_sha256", "counts", "packets"}
    assert len(challenge["packets"]) == 12
    return challenge


def output_for(challenge):
    tables = selector.tables_for(challenge["counts"])
    return {ticket: (selector.solve(wire, tables) if wire is not None else
                     {"decision": "missing", "offer": None, "searched": 0, "cpu_seconds": 0})
            for ticket, wire in sorted(challenge["packets"].items())}


def solves_and_judgments(challenge):
    solved, judgments = read(SOLVED), read(JUDGMENTS)
    assert set(challenge["packets"]) == set(solved) == set(judgments)
    for ticket, output in solved.items():
        review = judgments[ticket]
        assert type(review["readable"]) is bool
        if output["offer"] is None:
            assert not review["readable"] and review["bodies_read"] == 0
        else:
            assert review["bodies_read"] == len(LENGTHS) and review["observation"].strip()
    return solved, judgments


def seal():
    challenge = check_challenge()
    solves_and_judgments(challenge)
    pending = BULK / "seal_pending.json"
    write(pending, {
        "utc": utc(),
        "answer_sha256": challenge["answer_sha256"],
        "freeze": pin(FREEZE), "challenge": pin(CHALLENGE), "solved": pin(SOLVED),
        "judgments": pin(JUDGMENTS),
    })
    os.link(pending, SEAL)


def verified_seal(challenge):
    record = read(SEAL)
    assert record["answer_sha256"] == challenge["answer_sha256"]
    for name, path in (("freeze", FREEZE), ("challenge", CHALLENGE), ("solved", SOLVED),
                       ("judgments", JUDGMENTS)):
        assert record[name] == pin(path)
    return solves_and_judgments(challenge)


def evaluate(challenge, answer, solved, judgments, books):
    begin = time.process_time()
    models = replay.model_for(challenge["counts"])
    assert challenge["answer_sha256"] == digest(dumps(answer))
    assert challenge["counts"] == replay.recount(books)
    hidden = answer["tickets"]
    assert set(challenge["packets"]) == set(hidden)
    trials = {}
    draw_usage = {language: [] for language in PALETTES}
    for ticket, target in sorted(hidden.items()):
        wire = challenge["packets"][ticket]
        assert wire == target["wire"]
        row = solved[ticket]
        offer = row["offer"]
        stat = {
            "language": target["language"], "family": target["family"], "kind": target["kind"],
            "decision": row["decision"], "searched": row["searched"],
            "cpu_seconds": row["cpu_seconds"], "readable": judgments[ticket]["readable"],
            "observation": judgments[ticket]["observation"], "success": False,
        }
        if wire is None or row["decision"] == "cap":
            if wire is None:
                stat["error"] = target["error"]
            trials[ticket] = stat
            continue
        census = replay.check(wire, row, models)
        stat.update(legal_keys=len(census), distinct_texts=row["classes"], proposal=target["proposal"])
        if offer is not None:
            stat.update(selected_key=offer["key"], scores=offer["scores"],
                        selected_language=offer["language"])
        if target["kind"] == "plant":
            language = target["language"]
            samples.check_source(target, books[language], language)
            for runo, lo, hi in target["windows"]:
                assert all(runo != n or hi <= start or lo >= end
                           for n, start, end in draw_usage[language])
                draw_usage[language].append((runo, lo, hi))
            key = tuple(target["key"])
            assert [replay.emit(body, key) for body in target["plain"]] == wire
            assert census[key] == target["plain"]
            stat.update(planted_key=key, runos=target["band"], windows=target["windows"],
                        later_66=sum(body[1:].count(66) for body in wire))
            if offer:
                correct = CELLS - hamming(target["plain"], offer["text"])
                assert [replay.emit(body, tuple(offer["key"])) for body in offer["text"]] == wire
                differences = [[body_id, pos, a, b]
                               for body_id, (old, new) in enumerate(zip(target["plain"], offer["text"]))
                               for pos, (a, b) in enumerate(zip(old, new)) if a != b]
                stat.update(correct=correct, residual_differences=differences, exact=(correct == CELLS))
                stat["success"] = correct >= MIN_CORRECT and (row["classes"] > 1 or correct == CELLS)
        else:
            parent = hidden[target["plant"]]["wire"]
            stat["distance_from_plant"] = samples.check_null(parent, wire)
            siblings = [other["wire"] for other_id, other in hidden.items()
                        if other_id != ticket and other.get("plant") == target["plant"]]
            assert wire not in siblings
        trials[ticket] = stat
    plants = [trial for trial in trials.values() if trial["kind"] == "plant"]
    nulls = [trial for trial in trials.values() if trial["kind"] != "plant"]
    passed_count = sum(trial["success"] for trial in plants)
    complete = all(trial["decision"] not in ("missing", "cap") for trial in trials.values())
    passed = passed_count >= 3 and complete and not any(trial["readable"] for trial in nulls)
    return {
        "status": "passed" if passed else "failed",
        "successful_plants": passed_count, "exact_plants": sum(p.get("exact", False) for p in plants),
        "readable_nulls": sum(n["readable"] for n in nulls), "complete": complete,
        "selector_cpu_seconds": sum(row["cpu_seconds"] for row in trials.values()),
        "independent_cpu_seconds": time.process_time() - begin, "trials": trials,
    }


def holdout():
    manifest = checked_freeze()
    books = samples.load_books()
    counts = samples.counts_for(books)
    assert digest(dumps(counts)) == manifest["training_counts_sha256"]
    challenge, answer = assemble(books, counts, secrets.token_hex(32))
    write(CHALLENGE, challenge)
    print(f"{utc()} Fresh challenge published. Waiting for the written selection seal.", flush=True)
    end = time.monotonic() + 1800
    while not SEAL.is_file():
        if time.monotonic() >= end:
            raise TimeoutError("Seal wait expired without disclosure")
        time.sleep(0.5)
    solved, judgments = verified_seal(challenge)
    write(REVEAL, answer)
    result = evaluate(challenge, answer, solved, judgments, samples.audit_books())
    write(ASSESSMENT, {"utc": utc(), "salt": answer["salt"], **result})
    print(f"{utc()} Verified and evaluated {len(result['trials'])} tickets.", flush=True)


def review():
    solved = read(SOLVED)
    for ticket, row in sorted(solved.items()):
        offer = row["offer"]
        print(ticket, row["decision"], row.get("classes"), flush=True)
        if offer is not None:
            for body_id, body in enumerate(offer["text"], 1):
                print(f"{body_id}: {normalized(body)}")
            print()


def verify():
    challenge = check_challenge()
    solved, judgments = verified_seal(challenge)
    answer = read(REVEAL)
    books = samples.audit_books()
    recreated, truth = assemble(books, replay.recount(books), answer["salt"])
    assert recreated == challenge and truth == answer
    fresh = output_for(recreated)
    for ticket, output in fresh.items():
        compare = {**output}
        compare.pop("cpu_seconds")
        recorded = {**solved[ticket]}
        recorded.pop("cpu_seconds")
        assert dumps(compare) == dumps(recorded)
    independent = evaluate(challenge, answer, solved, judgments, books)
    receipt = read(ASSESSMENT)
    assert all(dumps(receipt[key]) == dumps(value) for key, value in independent.items()
               if key != "independent_cpu_seconds")
    write(OUT / "replay.json", {
        "utc": utc(), "challenge": pin(CHALLENGE), "answer": pin(REVEAL),
        "seal": pin(SEAL), "tickets": len(challenge["packets"]),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("freeze", "holdout", "solve", "review", "seal", "verify"))
    args = parser.parse_args()
    commands = {"freeze": freeze, "holdout": holdout,
                "solve": lambda: write(SOLVED, output_for(check_challenge())),
                "review": review, "seal": seal, "verify": verify}
    commands[args.command]()


if __name__ == "__main__":
    main()
