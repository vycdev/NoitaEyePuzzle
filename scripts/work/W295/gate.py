"""Calibrate, freeze, hold out answers, seal reviews, and replay W295."""

import argparse
import math
import platform
import secrets
import time
from collections import Counter

from protocol import (
    BODIES, BULK, CALIBRATION, CPU_SECONDS, FRESH, HERE, INDICATOR, KEYS, LENGTHS,
    MUTABLE, NOTE, OUT, PACKET_DRAWS, PALETTES, PAYLOAD, ROOT, SEED, SHUFFLE_DRAWS,
    SOURCE_DRAWS, SOURCES, TRAIN, digest, dumps, hamming, pin, read, utc, write,
)
from cases import load_books, make_cohort, train
from decode_gate import models, select, solve_ticket
from verify import check_null, check_solution, check_source, emit

DEVELOPMENT = BULK / "development.json"
FROZEN = OUT / "freeze.json"
PROTOCOL = OUT / "protocol.md"
CHALLENGE = BULK / "fresh_input.json"
SOLVED = BULK / "fresh_solved.json"
JUDGMENTS = BULK / "judgments.json"
SEAL = OUT / "seal.json"
REVEAL = BULK / "reveal.json"
EVALUATION = OUT / "evaluation.json"
CELLS = sum(PAYLOAD)
DEPENDENCIES = (
    *(HERE / name for name in ("protocol.py", "cases.py", "decode_gate.py", "verify.py", "gate.py",
                               "pressure.py", "source_capacity.py", "reorder.py", "shared_opening.py",
                               "disjoint_capacity.py", "euler_space.py", "reconstruct.py")),
    *(ROOT / "scripts/work/W273" / name for name in ("spec.py", "selector.py", "samples.py", "audit.py")),
    *(ROOT / "scripts/work/W214" / name for name in ("source.py", "core.py")),
    ROOT / "scripts/lag4_isomorph_precision.py",
    ROOT / "scripts/class_xgak.py",
)


def omit_text(offer):
    return {key: value for key, value in offer.items() if key != "text"} if offer else None


def summarize(case, solved):
    fields = ("kind", "language", "group", "runes", "key", "source_proposals", "windows",
              "packet_draws", "body_proposals", "mutable", "error")
    return {**{field: case[field] for field in fields if field in case},
            "status": solved["status"], "cpu_seconds": solved["cpu_seconds"],
            "census": [omit_text(row) for row in solved["census"]],
            "offer": omit_text(solved["offer"])}


def audit_cases(tickets, solved, books, counts, cutoffs, judgments=None):
    plants = {(case["language"], case["group"]): case for case in tickets.values()
              if case["kind"] == "plant"}
    used = {language: [] for language in PALETTES}
    report = {}
    for ticket, case in tickets.items():
        found = solved[ticket]
        offer = found["offer"]
        packet = case["cipher"]
        row = summarize(case, found)
        if judgments is not None:
            row["readable"] = judgments[ticket]["readable"]
        if found["status"] == "complete":
            verified = check_solution(packet, found, counts, cutoffs)
            distinct = {tuple(tuple(body) for body in plaintext)
                        for nominations in verified.values() for plaintext in nominations.values()}
            row["distinct_legal_plaintexts"] = len(distinct)
            row["independent_census_and_replay"] = True
        if case["kind"] == "plant":
            correct, equivalent = 0, False
            if packet is not None:
                check_source(case, books, used)
                if offer is not None:
                    correct = CELLS - hamming(offer["text"], case["text"])
                    truth_legal = verified[case["language"]][tuple(case["key"])] == case["text"]
                    offered_witness = [emit(body, offer["key"]) for body in offer["text"]]
                    equivalent = truth_legal and offered_witness == packet
            row.update(correct=correct, exact=correct == CELLS, equivalent=equivalent)
            row["credited"] = (equivalent and 100 * correct >= 98 * CELLS
                               and (row["distinct_legal_plaintexts"] > 1 or row["exact"]))
        elif packet is not None:
            parent = plants[case["language"], case["group"]]["cipher"]
            stats = check_null(parent, packet, case["kind"])
            assert stats["changed"] == case["changed"]
            row.update(stats)
        report[ticket] = row
    return report


def calibrate():
    start = utc()
    cpu_start = time.process_time()
    books = load_books()
    counts = train(books, TRAIN)
    tables = models(counts)
    tickets = make_cohort(books, "development")
    uncut = dict.fromkeys(PALETTES)
    solved = {ticket: solve_ticket(case["cipher"], tables, uncut) for ticket, case in tickets.items()}
    complete = all(row["status"] == "complete" for row in solved.values())
    null_maxima = {}
    cutoffs = {}
    for language in PALETTES:
        null_scores = [candidate["score"] for ticket, case in tickets.items()
                       if case["language"] == language and case["kind"] != "plant"
                       for candidate in solved[ticket]["census"] if candidate["language"] == language]
        null_maxima[language] = max(null_scores, default=None)
        cutoffs[language] = math.nextafter(max(null_scores), math.inf) if null_scores else None
    effective_cutoffs = cutoffs if complete else uncut
    for row in solved.values():
        row["offer"] = select(row["census"], effective_cutoffs)
    results = audit_cases(tickets, solved, books, counts, effective_cutoffs)
    write(DEVELOPMENT, {"tickets": tickets, "rows": solved, "counts": counts})
    write(OUT / "calibration.json", {
        "started_utc": start, "finished_utc": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "complete": complete, "cutoffs": cutoffs if complete else None, "null_maxima": null_maxima,
        "counts_sha256": digest(dumps(counts)), "tickets": results,
    })
    print("Calibration", Counter(row["status"] for row in results.values()),
          "cutoffs", cutoffs if complete else "blocked", flush=True)
    for ticket, row in results.items():
        if row.get("error"):
            print(ticket, row["language"], row["group"], row["kind"], row["error"], flush=True)


def freeze():
    development = read(OUT / "calibration.json")
    assert development["complete"], "Incomplete development blocks the fresh gate"
    section = "## Test as fixed before running\n"
    fixed_text = NOTE.read_text().split(section, 1)[1].split("## What was run\n", 1)[0]
    with PROTOCOL.open("xb") as stream:
        stream.write(("# Frozen W295 protocol\n\n" + section + fixed_text).encode())
    receipts = ("calibration.json", "pressure.json", "source_capacity.json", "disjoint_capacity.json",
                "reorder.json", "euler_space.json", "shared_opening_1_41.json", "shared_opening_42_82.json")
    files = [*SOURCES.values(), *DEPENDENCIES, PROTOCOL, *(OUT / name for name in receipts)]
    print(write(FROZEN, {
        "frozen_utc": utc(), "python": platform.python_version(),
        "input_pins": {str(path.relative_to(ROOT)): pin(path) for path in files},
        "seed": SEED, "indicator": INDICATOR, "bodies": BODIES,
        "framed_lengths": LENGTHS, "payload_lengths": PAYLOAD, "required_correct": 998,
        "required_plants": 3, "key_count": len(KEYS), "cpu_seconds_per_packet": CPU_SECONDS,
        "palettes": {language: sorted(palette) for language, palette in PALETTES.items()},
        "train": TRAIN, "development": CALIBRATION, "fresh": FRESH,
        "cutoffs": development["cutoffs"], "model_sha256": development["counts_sha256"],
        "mutable": MUTABLE, "packet_draws": PACKET_DRAWS, "source_proposals": SOURCE_DRAWS,
        "histogram_shuffle_proposals": SHUFFLE_DRAWS,
    }))


def frozen_settings():
    frozen = read(FROZEN)
    for path, fingerprint in frozen["input_pins"].items():
        assert pin(ROOT / path) == fingerprint, path
    return frozen


def holdout():
    frozen = frozen_settings()
    books = load_books()
    counts = train(books, TRAIN)
    assert digest(dumps(counts)) == frozen["model_sha256"]
    salt = secrets.token_hex(32)
    tickets = make_cohort(books, "fresh", salt)
    answers = {"salt": salt, "tickets": tickets}
    challenge = {
        "prepared_utc": utc(), "freeze_sha256": pin(FROZEN)["sha256"],
        "answer_sha256": digest(dumps(answers)), "cutoffs": frozen["cutoffs"], "counts": counts,
        "packets": {ticket: case["cipher"] for ticket, case in sorted(tickets.items())},
    }
    print("Challenge ready", write(CHALLENGE, challenge), flush=True)
    assert input().strip() == "VERIFY SEALED OUTPUTS"
    evaluate(answers, books, frozen)


def seal():
    frozen = frozen_settings()
    challenge, solved, judgments = (read(path) for path in (CHALLENGE, SOLVED, JUDGMENTS))
    assert challenge["cutoffs"] == frozen["cutoffs"]
    assert set(challenge["packets"]) == set(solved["rows"]) == set(judgments)
    for ticket, decision in judgments.items():
        assert type(decision["readable"]) is bool and decision["reason"].strip()
        if solved["rows"][ticket]["offer"] is None:
            assert not decision["readable"]
    print(write(SEAL, {
        "sealed_utc": utc(), "freeze_sha256": pin(FROZEN)["sha256"],
        "prepared_utc": challenge["prepared_utc"], "answer_sha256": challenge["answer_sha256"],
        "solver_started": solved["started"], "solver_finished": solved["finished"],
        "challenge_sha256": pin(CHALLENGE)["sha256"], "solved_sha256": pin(SOLVED)["sha256"],
        "judgments_sha256": pin(JUDGMENTS)["sha256"], "readability": judgments,
    }))


def evaluate(answers, books, frozen, replay=False):
    cpu_start = time.process_time()
    sealed, challenge, solved, judgments = (read(path) for path in (SEAL, CHALLENGE, SOLVED, JUDGMENTS))
    for field, path in (("freeze", FROZEN), ("challenge", CHALLENGE),
                        ("solved", SOLVED), ("judgments", JUDGMENTS)):
        assert sealed[f"{field}_sha256"] == pin(path)["sha256"]
    assert sealed["freeze_sha256"] == challenge["freeze_sha256"]
    assert sealed["answer_sha256"] == challenge["answer_sha256"] == digest(dumps(answers))
    assert challenge["prepared_utc"] <= solved["started"] <= solved["finished"] <= sealed["sealed_utc"]
    assert challenge["cutoffs"] == frozen["cutoffs"]
    assert challenge["counts"] == train(books, TRAIN)
    assert sealed["readability"] == judgments
    tickets = answers["tickets"]
    assert digest(dumps(tickets)) == digest(dumps(make_cohort(books, "fresh", answers["salt"])))
    assert challenge["packets"] == {ticket: case["cipher"] for ticket, case in tickets.items()}
    rows = audit_cases(tickets, solved["rows"], books, challenge["counts"], frozen["cutoffs"], judgments)
    exact = sum(row.get("exact", False) for row in rows.values())
    credited = sum(row.get("credited", False) for row in rows.values())
    readable_nulls = sum(row["readable"] for row in rows.values() if row["kind"] != "plant")
    missing = sum(row["status"] != "complete" for row in rows.values())
    findings = {"passed": credited >= 3 and readable_nulls == 0 and missing == 0,
                "exact": exact, "credited": credited, "readable_nulls": readable_nulls,
                "incomplete_or_capped": missing, "tickets": rows}
    if replay:
        expected = read(EVALUATION)
        assert digest(dumps(findings)) == digest(dumps({key: expected[key] for key in findings}))
    else:
        write(REVEAL, answers)
        write(EVALUATION, {
            **findings, "revealed_utc": utc(), "salt_after_seal": answers["salt"],
            "audit_cpu_seconds": time.process_time() - cpu_start,
            "solver_cpu_seconds": sum(row["cpu_seconds"] for row in rows.values()),
        })
    print(f"Gate passed={findings['passed']}, exact={exact}, credited={credited}, "
          f"readable nulls={readable_nulls}, incomplete/capped={missing}", flush=True)


def replay():
    evaluate(read(REVEAL), load_books(), frozen_settings(), replay=True)


def manifest():
    diagnostics = ("source_support_counts.json", "reorder_selected.json",
                   "shared_opening_1_41.json", "shared_opening_42_82.json")
    files = (DEVELOPMENT, CHALLENGE, SOLVED, JUDGMENTS, REVEAL, *(BULK / name for name in diagnostics))
    write(OUT / "bulk_manifest.json", {
        "artifacts": {str(path.relative_to(ROOT)): pin(path) for path in files if path.exists()},
        "command_directory": "repository root",
        "replay": "python3 -B scripts/work/W295/gate.py replay",
        "rebuild": "python3 -B scripts/work/W295/reconstruct.py",
    })


def main():
    commands = {command.__name__: command for command in (calibrate, freeze, holdout, seal, replay, manifest)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    args = parser.parse_args()
    BULK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    commands[args.command]()


if __name__ == "__main__":
    main()
