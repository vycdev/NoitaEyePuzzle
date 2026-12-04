"""Calibrate, freeze, hold the fresh answers, and verify a sealed gate."""

import argparse
import math
import platform
import secrets
import time

from audit import check_null, check_solved, check_source, exhaust_small_fields, forward
from samples import load_books, make_cohort, train
from selector import models, select, solve_ticket
from spec import (
    BODIES, BULK, CALIBRATION, CPU_SECONDS, FRESH, HERE, KEYS, LENGTHS, NOTE, OUT,
    PACKET_DRAWS, PALETTES, PREFIX, ROOT, SEED, SHUFFLE_DRAWS, SOURCES, TRAIN,
    digest, dumps, hamming, pin, read, repeats, utc, write,
)

FROZEN = OUT / "freeze.json"
DEVELOPMENT = BULK / "development.json"
CHALLENGE = BULK / "fresh_input.json"
SOLVED = BULK / "fresh_solved.json"
JUDGMENTS = BULK / "judgments.json"
SEAL = OUT / "seal.json"
REVEAL = BULK / "reveal.json"
PROTOCOL = OUT / "protocol.md"
CODE = (
    *(HERE / name for name in ("spec.py", "samples.py", "selector.py", "audit.py",
                               "pressure.py", "healing.py", "source_stress.py", "verify_dev.py",
                               "repeat_domain.py", "window_capacity.py", "gate.py")),
    ROOT / "scripts/work/W214/core.py",
    ROOT / "scripts/work/W214/source.py",
    ROOT / "scripts/lag4_isomorph_precision.py",
    ROOT / "scripts/class_xgak.py",
)
PREFLIGHT = (
    "calibration.json", "pressure.json", "healing.json", "verify_dev.json", "repeat_domain.json",
    "source_stress_1_41.json", "source_stress_42_82.json", "window_capacity.json",
)


def compact_preflight(solved, case):
    offer = solved["offer"]
    return {
        "kind": case["kind"], "language": case["language"], "group": case["group"],
        "status": solved["status"], "cpu_seconds": solved["cpu_seconds"],
        "key": case.get("key"),
        "scores": [{k: row[k] for k in ("key", "language", "score")} for row in solved["census"]],
        "cipher_repeats": [repeats(body) for body in case["cipher"] or []],
        "changed": case.get("changed"),
        "packet_draws": case.get("packet_draws"),
        "body_proposals": case.get("body_proposals"),
        "offer": {k: offer[k] for k in ("key", "language", "score")} if offer else None,
    }


def calibrate():
    started = utc()
    cpu_start = time.process_time()
    tiny = exhaust_small_fields()
    books = load_books()
    counts = train(books, TRAIN)
    tables = models(counts)
    uncut = dict.fromkeys(PALETTES)
    all_cases = make_cohort(books, "calibration")
    solved = {key: solve_ticket(case["cipher"], tables, uncut) for key, case in all_cases.items()}
    for key, result in solved.items():
        assert result["status"] == "complete", (key, all_cases[key].get("error"), result["status"])

    plants = {(case["language"], case["group"]): case for case in all_cases.values()
              if case["kind"] == "plant"}
    used = {language: [] for language in PALETTES}
    for key, case in all_cases.items():
        if case["kind"] == "plant":
            check_source(case, books, used)
        else:
            plant = plants[case["language"], case["group"]]["cipher"]
            check_null(plant, case["cipher"], case["kind"])
            case["changed"] = hamming(case["cipher"], plant)
        check_solved(case["cipher"], solved[key], counts, uncut)

    maxima = {}
    cutoffs = {}
    for language in PALETTES:
        null_scores = [
            row["score"] for ticket, case in all_cases.items()
            if case["language"] == language and case["kind"] != "plant"
            for row in solved[ticket]["census"] if row["language"] == language
        ]
        maxima[language] = max(null_scores, default=None)
        cutoffs[language] = (math.nextafter(maxima[language], math.inf)
                             if null_scores else None)

    table = {}
    for ticket, case in all_cases.items():
        result = solved[ticket]
        result["offer"] = select(result["census"], cutoffs)
        row = compact_preflight(result, case)
        if case["kind"] == "plant":
            offer = result["offer"]
            row["correct"] = sum(LENGTHS) - hamming(offer["text"], case["text"]) if offer else 0
            row["source_windows"] = case["windows"]
        table[ticket] = row
    dev_hash = write(DEVELOPMENT, {
        "tickets": all_cases, "solved": solved, "counts": counts, "cutoffs": cutoffs,
    })
    write(OUT / "calibration.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "train_runes": list(TRAIN), "calibration_runes": list(CALIBRATION),
        "tiny_oracles": tiny, "cutoffs": cutoffs, "complete_null_maxima": maxima,
        "development_sha256": dev_hash, "tickets": table,
    })
    print("calibration", cutoffs, "tickets", len(table), "tiny oracles", tiny, flush=True)


def freeze():
    development = read(DEVELOPMENT)
    calibration = read(OUT / "calibration.json")
    assert pin(DEVELOPMENT)["sha256"] == calibration["development_sha256"]
    assert development["cutoffs"] == calibration["cutoffs"]
    with PROTOCOL.open("xb") as stream:
        stream.write(NOTE.read_bytes())
    inputs = [*SOURCES.values(), *CODE, PROTOCOL, *(OUT / name for name in PREFLIGHT)]
    freeze_hash = write(FROZEN, {
        "frozen_utc": utc(),
        "code_and_inputs": {str(path.relative_to(ROOT)): pin(path) for path in inputs},
        "python": platform.python_version(),
        "seed": SEED, "key_menu": len(KEYS), "rank_palettes": {k: sorted(v) for k, v in PALETTES.items()},
        "bodies": BODIES, "lengths": LENGTHS, "cpu_seconds_per_packet": CPU_SECONDS,
        "trained_model_sha256": digest(dumps(development["counts"])),
        "train_runes": TRAIN, "calibration_runes": CALIBRATION, "fresh_runes": FRESH,
        "cutoffs": development["cutoffs"], "prefix": PREFIX,
        "packet_draws": PACKET_DRAWS, "shuffle_draws": SHUFFLE_DRAWS,
    })
    print("freeze", freeze_hash, flush=True)


def read_freeze():
    freeze_row = read(FROZEN)
    for name, fingerprint in freeze_row["code_and_inputs"].items():
        assert pin(ROOT / name) == fingerprint, name
    return freeze_row


def holdout():
    frozen = read_freeze()
    books = load_books()
    counts = train(books, TRAIN)
    assert digest(dumps(counts)) == frozen["trained_model_sha256"]

    salt = secrets.token_hex(32)
    tickets = make_cohort(books, "fresh", salt)
    answers = {"salt": salt, "tickets": tickets}
    challenge_hash = write(CHALLENGE, {
        "prepared_utc": utc(), "freeze_sha256": pin(FROZEN)["sha256"],
        "answer_sha256": digest(dumps(answers)),
        "packets": {ticket: case["cipher"] for ticket, case in tickets.items()},
        "counts": counts, "cutoffs": frozen["cutoffs"],
    })
    print(f"Challenge {challenge_hash} is ready. Awaiting the independent selection seal.", flush=True)
    assert input().strip() == "VERIFY SEALED OUTPUTS"
    evaluate(answers, books, frozen)


def seal():
    frozen = read_freeze()
    challenge, solved, judgments = [read(path) for path in (CHALLENGE, SOLVED, JUDGMENTS)]
    assert challenge["cutoffs"] == frozen["cutoffs"]
    assert set(challenge["packets"]) == set(solved["rows"]) == set(judgments)
    for ticket, decision in judgments.items():
        assert type(decision["readable"]) is bool and isinstance(decision["reason"], str)
        if solved["rows"][ticket]["offer"] is None:
            assert decision["readable"] is False
    seal_hash = write(SEAL, {
        "sealed_utc": utc(),
        "prepared_utc": challenge["prepared_utc"],
        "solver_started": solved["started"],
        "solver_finished": solved["finished"],
        "freeze_sha256": pin(FROZEN)["sha256"],
        "challenge_sha256": pin(CHALLENGE)["sha256"],
        "answer_sha256": challenge["answer_sha256"],
        "solved_sha256": pin(SOLVED)["sha256"],
        "judgments_sha256": pin(JUDGMENTS)["sha256"],
        "readability": judgments,
    })
    print("seal", seal_hash, flush=True)


def evaluate(answers, books, frozen, verify_only=False):
    started = utc()
    audit_start = time.process_time()
    challenge, solved, sealed = [read(path) for path in (CHALLENGE, SOLVED, SEAL)]
    assert sealed["freeze_sha256"] == challenge["freeze_sha256"] == pin(FROZEN)["sha256"]
    assert sealed["solved_sha256"] == pin(SOLVED)["sha256"]
    assert sealed["challenge_sha256"] == pin(CHALLENGE)["sha256"]
    assert sealed["judgments_sha256"] == pin(JUDGMENTS)["sha256"]
    assert sealed["readability"] == read(JUDGMENTS)
    assert challenge["prepared_utc"] <= solved["started"] <= solved["finished"] <= sealed["sealed_utc"]
    assert sealed["answer_sha256"] == challenge["answer_sha256"] == digest(dumps(answers))
    tickets = answers["tickets"]
    assert tickets == make_cohort(books, "fresh", answers["salt"])
    assert challenge["packets"] == {ticket: case["cipher"] for ticket, case in tickets.items()}

    plants = {(case["language"], case["group"]): case for case in tickets.values()
              if case["kind"] == "plant"}
    used = {language: [] for language in PALETTES}
    rows = {}
    cells = sum(LENGTHS)
    for ticket, case in tickets.items():
        found = solved["rows"][ticket]
        offer = found["offer"]
        row = compact_preflight(found, case)
        row["readable"] = sealed["readability"][ticket]["readable"]
        row["runes"] = case["runes"]
        row["error"] = case.get("error")
        if found["status"] == "complete":
            verified = check_solved(case["cipher"], found, challenge["counts"], frozen["cutoffs"])
            distinct = {tuple(tuple(body) for body in plain)
                        for branch in verified.values() for plain in branch.values()}
            row["distinct_legal_plaintexts"] = len(distinct)
            row["independent_survivor_check"] = True
        if case["kind"] == "plant":
            correct = 0
            equivalent = False
            if case["cipher"] is not None:
                check_source(case, books, used)
                row["source_windows"] = case["windows"]
                if offer is not None and found["status"] == "complete":
                    correct = cells - hamming(offer["text"], case["text"])
                    equivalent = [forward(body, offer["key"]) for body in offer["text"]] == case["cipher"]
                    equivalent &= tuple(tuple(body) for body in case["text"]) in distinct
            row["correct"] = correct
            row["exact"] = correct == cells
            row["equivalent"] = equivalent
            row["credited"] = (
                equivalent and 100 * correct >= 98 * cells
                and (row["distinct_legal_plaintexts"] > 1 or row["exact"])
            )
        elif case["cipher"] is not None:
            parent = plants[case["language"], case["group"]]["cipher"]
            check_null(parent, case["cipher"], case["kind"])
            row["changed"] = hamming(parent, case["cipher"])
        rows[ticket] = row

    certified = sum(row.get("credited", False) for row in rows.values())
    exact = sum(row.get("exact", False) for row in rows.values())
    readable_nulls = sum(row["readable"] for row in rows.values() if row["kind"] != "plant")
    incomplete = sum(row["status"] != "complete" for row in rows.values())
    passed = certified >= 3 and readable_nulls == 0 and incomplete == 0
    findings = {
        "passed": passed, "certified": certified, "exact": exact,
        "readable_nulls": readable_nulls, "incomplete_or_capped": incomplete, "tickets": rows,
    }
    if verify_only:
        original = read(OUT / "evaluation.json")
        assert all(value == original[key] for key, value in findings.items())
    else:
        write(REVEAL, answers)
        write(OUT / "evaluation.json", {
            **findings, "audit_started": started, "revealed_utc": utc(),
            "audit_cpu_seconds": time.process_time() - audit_start,
            "revealed_salt": answers["salt"], "answer_sha256": digest(dumps(answers)),
            "solver_cpu_seconds": sum(row["cpu_seconds"] for row in rows.values()),
        })
    print("gate", "passed" if passed else "failed", "certified", certified, "exact", exact,
          "readable nulls", readable_nulls, "incomplete/capped", incomplete, flush=True)


def replay():
    frozen = read_freeze()
    books = load_books()
    evaluate(read(REVEAL), books, frozen, verify_only=True)


def reconstruct():
    frozen, sealed, evaluation = read_freeze(), read(SEAL), read(OUT / "evaluation.json")
    books = load_books()
    counts = train(books, TRAIN)
    assert digest(dumps(counts)) == frozen["trained_model_sha256"]
    salt = evaluation["revealed_salt"]
    tickets = make_cohort(books, "fresh", salt)
    answers = {"salt": salt, "tickets": tickets}
    assert digest(dumps(answers)) == sealed["answer_sha256"]
    packets = {ticket: case["cipher"] for ticket, case in tickets.items()}
    challenge = {
        "prepared_utc": sealed["prepared_utc"], "freeze_sha256": sealed["freeze_sha256"],
        "answer_sha256": sealed["answer_sha256"], "packets": packets,
        "counts": counts, "cutoffs": frozen["cutoffs"],
    }

    tables = models(counts)
    rows = {ticket: solve_ticket(ciphers, tables, frozen["cutoffs"])
            for ticket, ciphers in packets.items()}
    for ticket, result in rows.items():
        assert result["status"] == evaluation["tickets"][ticket]["status"]
        result["cpu_seconds"] = evaluation["tickets"][ticket]["cpu_seconds"]
    selection = {
        "started": sealed["solver_started"], "finished": sealed["solver_finished"], "rows": rows,
    }
    for path, data, expected in (
        (CHALLENGE, challenge, sealed["challenge_sha256"]),
        (SOLVED, selection, sealed["solved_sha256"]),
        (JUDGMENTS, sealed["readability"], sealed["judgments_sha256"]),
        (REVEAL, answers, sealed["answer_sha256"]),
    ):
        assert digest(dumps(data)) == expected, path
        if path.exists():
            assert pin(path)["sha256"] == expected, path
        else:
            write(path, data)
    replay()


def manifest():
    files = sorted(path for path in BULK.iterdir() if path.is_file())
    write(OUT / "bulk_manifest.json", {
        "files": {str(path.relative_to(ROOT)): pin(path) for path in files},
        "reconstruct_fresh": "python3 -B scripts/work/W273/gate.py reconstruct",
        "replay_existing": "python3 -B scripts/work/W273/gate.py replay",
        "note": "Reconstruct fresh artifacts byte-for-byte from pinned inputs and compact receipts. "
                "The original solve timing metadata is reused when comparing artifact hashes.",
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = {
        cmd.__name__: cmd for cmd in (calibrate, freeze, holdout, seal, replay, reconstruct, manifest)
    }
    parser.add_argument("command", choices=commands)
    args = parser.parse_args()
    BULK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    commands[args.command]()


if __name__ == "__main__":
    main()
