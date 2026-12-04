"""Calibrate, freeze, hold answers until review is sealed, and reconstruct W314."""

import argparse
import math
import platform
import secrets
import sys
import time

from check import replay, tiny_clock, tiny_euler, verify_census, verify_frame, verify_plant
from clock import (
    BULK, HERE, MIN_CORRECT, MIN_PLANTS, NOTE, NULLS, OUT, ROOT, SEED, TOTAL,
    cohort, frame, frame_audit, gear, gear_audit, run, sampling, search, solve_ticket,
)
from work.W297.protocol import digest, dumps, pin, read, utc, write

DEVELOPMENT = OUT / "development.json"
DEVELOPMENT_REVIEW = OUT / "development_review.json"
PROTOCOL = OUT / "protocol.md"
FREEZE = OUT / "freeze.json"
COMMITMENT = OUT / "answer_commitment.json"
SEAL = OUT / "seal.json"
EVALUATION = OUT / "evaluation.json"
MANIFEST = OUT / "bulk_manifest.json"
COUNTS = BULK / "counts.json"
CHALLENGE = BULK / "fresh_input.json"
SOLVED = BULK / "fresh_solved.json"
REVEAL = BULK / "fresh_reveal.json"
CODE = (
    HERE / "clock.py", HERE / "check.py", HERE / "gate.py",
    *(ROOT / "scripts/work/W297" / name
      for name in ("protocol.py", "sampling.py", "clock_search.py", "audit.py")),
    *(ROOT / "scripts/work/W295" / name for name in ("protocol.py", "cases.py", "verify.py")),
    *(ROOT / "scripts/work/W273" / name for name in ("spec.py", "samples.py", "selector.py", "audit.py")),
    ROOT / "scripts/work/W276/rotation.py",
    ROOT / "scripts/work/W214/core.py", ROOT / "scripts/work/W214/source.py",
    ROOT / "scripts/lag4_isomorph_precision.py", ROOT / "scripts/class_xgak.py",
)


def protocol_bytes():
    section = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    return ("# W314 frozen gate protocol\n\n"
            + section.split("\n## What was run\n", 1)[0].strip() + "\n").encode()


def summarize(offer):
    return {k: v for k, v in offer.items() if k != "text"} if offer is not None else None


def audit_stage(cases, solved, books, scoring, cutoffs, exhaustive=False):
    parents = {(case["language"], case["ordinal"]): case for case in cases.values()
               if case["kind"] == "plant"}
    used = {language: [] for language in gear.PALETTES}
    rows = {}
    for ticket, case in sorted(cases.items()):
        row = solved[ticket]
        packet = case["cipher"]
        kind = case["kind"]
        language = case["language"]
        receipt = {
            "language": language, "ordinal": case["ordinal"], "kind": kind,
            "runes": case["runes"], "status": row["status"],
            "cpu_seconds": row["cpu_seconds"], "offer": summarize(row["offer"]),
        }
        rows[ticket] = receipt
        if packet is None:
            assert row["status"] == "incomplete"
            receipt["error"] = case["error"]
            continue
        if kind == "plant":
            verify_plant(case, books, used)
            receipt["source_proposals"] = case["source_proposals"]
        else:
            verify_frame(packet)
            assert 1 <= case["packet_draws"] <= frame.PACKET_DRAWS
            parent = parents[language, case["ordinal"]]["cipher"]
            invariant = frame_audit.check_null(parent, packet, kind)
            assert invariant["changed"] == case["changed"] and case["mutable"] == frame.MUTABLE[kind]
            receipt |= {**invariant, "packet_draws": case["packet_draws"],
                        "body_proposals": case["body_proposals"], "mutable": case["mutable"]}
        if row["status"] == "capped":
            assert not row["census"] and row["offer"] is None
            continue
        truth_key = case["key"] if kind == "plant" else None
        receipt |= verify_census(packet, row, scoring, cutoffs, exhaustive and kind == "plant",
                                 truth_key)
        receipt["accounted_key_palette_cells"] = row["accounted_key_palette_cells"]
        receipt["rotation"] = row["rotation"]
        if kind != "plant":
            continue
        assert any(c["language"] == language and c["key"] == case["key"] and c["text"] == case["text"]
                   for c in row["census"])
        receipt["planted_key"] = case["key"]
        receipt["phase_overlap"] = len(set(row["rotation"]["phases"]) & set(case["key"][1]))
        receipt["shortlist_delta_exact"] = row["rotation"]["delta"] == case["key"][0]
        if row["offer"] is not None:
            offer = row["offer"]
            receipt["correct"] = TOTAL - frame.hamming(offer["text"], case["text"])
            receipt["exact_key"] = offer["key"] == case["key"]
            receipt["exact_replays"] = (
                replay(offer["text"], offer["key"]) == replay(case["text"], case["key"]) == packet
            )
            assert receipt["exact_replays"]
    return rows


def calibrate():
    started = utc()
    protocol_digest = digest(protocol_bytes())
    cpu_start = time.process_time()
    tiny = {"clock": tiny_clock(), "euler": tiny_euler()}
    books = sampling.load_books()
    counts = sampling.train(books, gear.TRAIN)
    independent = gear_audit.independent_books()
    assert books == independent and counts == gear_audit.independent_counts(independent)
    tables = search.models(counts)
    uncut = dict.fromkeys(gear.PALETTES)
    cases = cohort(books, "development")
    solved = {tid: solve_ticket(case["cipher"], tables, uncut) for tid, case in cases.items()}
    maxima = {}
    for language in gear.PALETTES:
        maxima[language] = max((candidate["score"] for ticket, case in cases.items()
                                if case["kind"] in NULLS and case["language"] == language
                                for candidate in solved[ticket]["census"]
                                if candidate["language"] == language), default=None)
    cutoffs = {lang: None if value is None else math.nextafter(value, math.inf)
               for lang, value in maxima.items()}
    for row in solved.values():
        row["offer"] = search.select(row["census"], cutoffs)
    audits = audit_stage(cases, solved, independent, gear_audit.independent_scores(counts),
                         cutoffs, exhaustive=True)
    ready = all(row["status"] == "complete" for row in audits.values())
    if ready:
        good_packet = next(case["cipher"] for case in cases.values() if case["kind"] == "plant")
        for bad_rank in (65, good_packet[0][1]):
            wrong_indicator = [[bad_rank, *good_packet[0][1:]], *good_packet[1:]]
            assert solve_ticket(wrong_indicator, tables, cutoffs)["status"] == "invalid-frame"
        boundary_double = [[66, 66, *good_packet[0][2:]], *good_packet[1:]]
        assert solve_ticket(boundary_double, tables, cutoffs)["status"] == "invalid-frame"
        assert solve_ticket(None, tables, cutoffs)["status"] == "incomplete"
        capped = solve_ticket(good_packet, tables, cutoffs, seconds=0.005)
        assert capped["status"] == "capped" and capped["census"] == [] and capped["offer"] is None
    outputs = {
        "cases_sha256": write(BULK / "development_cases.json", cases),
        "solution_sha256": write(BULK / "development_solved.json", {"rows": solved}),
        "counts_sha256": write(COUNTS, counts),
    }
    write(DEVELOPMENT, {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "protocol_sha256": protocol_digest, "tiny_checks": tiny, "ready": ready,
        "maxima": maxima, "cutoffs": cutoffs, "rows": audits, **outputs,
    })
    print("Development ready:", ready, "Cutoffs:", cutoffs)


def review(stem, ticket_ids):
    rows = read(BULK / f"{stem}_solved.json")["rows"]
    for ticket in ticket_ids or sorted(rows):
        result = rows[ticket]
        offer = result["offer"]
        print(ticket, result["status"], len(result["census"]), "legal cells")
        if offer is None:
            print("  no offer")
            continue
        print(f"  {offer['language']} {offer['key']} | {offer['score']:.16f}")
        for name, body in zip(gear.BODIES, offer["text"]):
            print(f"  {name}  {gear.text(body)}")
        print()


def verify_judgments(judgments, offered):
    assert set(judgments) == set(offered)
    for result in judgments.values():
        assert type(result["readable"]) is bool and result["reading"].strip()


def freeze(review_path):
    dev = read(DEVELOPMENT)
    assert dev["ready"]
    judgments = read(review_path)
    verify_judgments(judgments, (tid for tid, row in dev["rows"].items() if row["offer"]))
    write(DEVELOPMENT_REVIEW, {"recorded_utc": utc(), "judgments": judgments})
    protocol = protocol_bytes()
    assert dev["protocol_sha256"] == digest(protocol)
    with PROTOCOL.open("xb") as stream:
        stream.write(protocol)
    pins = (PROTOCOL, DEVELOPMENT, DEVELOPMENT_REVIEW, *gear.SOURCES.values(), *CODE)
    write(FREEZE, {
        "frozen_utc": utc(), "python": platform.python_version(),
        "seed_root": SEED, "increments": gear.INCREMENTS, "baseline": gear.BASE,
        "modulus": gear.MOD, "dose": gear.DOSE, "key_menu": gear.SIZE,
        "key_palette_cells": 2 * gear.SIZE, "framed_lengths": frame.LENGTHS,
        "arithmetic_lengths": frame.PAYLOAD, "indicator": frame.INDICATOR,
        "score_terms": frame.TERMS, "training": gear.TRAIN, "development": gear.CALIBRATION,
        "fresh": gear.FRESH, "palettes": {name: sorted(p) for name, p in gear.PALETTES.items()},
        "source_proposals_per_body": frame.SOURCE_DRAWS,
        "packet_draws": frame.PACKET_DRAWS, "histogram_draws": frame.SHUFFLE_DRAWS,
        "mutable_cells": frame.MUTABLE, "nulls": NULLS, "null_distance_floor": [1, 4],
        "cpu_seconds_per_packet": gear.CPU_SECONDS, "min_correct": MIN_CORRECT,
        "min_qualifying_plants": MIN_PLANTS, "matched_null_count": 12,
        "cutoffs": dev["cutoffs"], "counts_sha256": dev["counts_sha256"],
        "rng_format": "random.Random('|'.join(map(str, ('W314', SEED, *parts))))",
        "pins": {str(path.relative_to(ROOT)): pin(path) for path in pins},
    })
    print("Frozen:", pin(FREEZE)["sha256"])


def frozen_settings():
    settings = read(FREEZE)
    assert settings["python"] == platform.python_version()
    assert pin(COUNTS)["sha256"] == settings["counts_sha256"]
    for name, expected in settings["pins"].items():
        assert pin(ROOT / name) == expected, name
    return settings


def fresh_challenge(books, salt, frozen):
    cases = cohort(books, "fresh", salt)
    answers = {"salt": salt, "cases": cases}
    challenge = {
        "counts": read(COUNTS), "cutoffs": frozen["cutoffs"],
        "packets": {ticket: cases[ticket]["cipher"] for ticket in sorted(cases)},
    }
    return answers, challenge


def holdout():
    frozen = frozen_settings()
    answers, challenge = fresh_challenge(sampling.load_books(), secrets.token_hex(32), frozen)
    challenge_hash = write(CHALLENGE, challenge)
    write(COMMITMENT, {
        "committed_utc": utc(), "freeze_sha256": pin(FREEZE)["sha256"],
        "answer_sha256": digest(dumps(answers)), "input_sha256": challenge_hash,
        "tickets": len(challenge["packets"]),
    })
    print("Opaque challenge ready; answer commitment written.", flush=True)
    if input("Type release after sealing the solved batch and readings: ").strip() != "release":
        raise RuntimeError("Reveal stopped before release")
    verify_seal()
    write(REVEAL, {"revealed_utc": utc(), "answers": answers})
    print("Answers released under the verified seal.")


def solve_fresh():
    frozen_settings()
    commitment = read(COMMITMENT)
    assert pin(CHALLENGE)["sha256"] == commitment["input_sha256"]
    assert pin(FREEZE)["sha256"] == commitment["freeze_sha256"]
    output = run(CHALLENGE, SOLVED)
    print("Selected offers:", [tid for tid, row in output["rows"].items() if row["offer"]])


def seal(review_path):
    assert not REVEAL.exists()
    frozen_settings()
    solved = read(SOLVED)
    judgments = read(review_path)
    verify_judgments(judgments, (tid for tid, row in solved["rows"].items() if row["offer"]))
    write(SEAL, {
        "sealed_utc": utc(), "input_sha256": pin(CHALLENGE)["sha256"],
        "commitment_sha256": pin(COMMITMENT)["sha256"], "solver_sha256": pin(SOLVED)["sha256"],
        "judgments": judgments,
    })
    verify_seal()
    print("Solver outputs and full-text judgments sealed.")


def verify_seal():
    sealed = read(SEAL)
    commitment = read(COMMITMENT)
    solved = read(SOLVED)
    assert commitment["committed_utc"] <= solved["started"] <= solved["finished"] <= sealed["sealed_utc"]
    assert commitment["input_sha256"] == sealed["input_sha256"] == pin(CHALLENGE)["sha256"]
    assert sealed["commitment_sha256"] == pin(COMMITMENT)["sha256"]
    assert sealed["solver_sha256"] == pin(SOLVED)["sha256"]
    assert set(solved["rows"]) == set(read(CHALLENGE)["packets"])
    verify_judgments(sealed["judgments"], (tid for tid, row in solved["rows"].items() if row["offer"]))
    return sealed, commitment, solved


def deterministic_solution(output):
    return {ticket: {k: v for k, v in row.items() if k != "cpu_seconds"}
            for ticket, row in output["rows"].items()}


def evaluate():
    started = utc()
    cpu_start = time.process_time()
    frozen = frozen_settings()
    sealed, commitment, solved = verify_seal()
    release = read(REVEAL)
    answers = release["answers"]
    assert sealed["sealed_utc"] <= release["revealed_utc"]
    assert digest(dumps(answers)) == commitment["answer_sha256"]
    books = gear_audit.independent_books()
    rebuilt, challenge = fresh_challenge(books, answers["salt"], frozen)
    counts = gear_audit.independent_counts(books)
    assert digest(dumps(rebuilt)) == commitment["answer_sha256"]
    assert digest(dumps(challenge)) == commitment["input_sha256"]
    assert counts == challenge["counts"]
    audits = audit_stage(answers["cases"], solved["rows"], books, gear_audit.independent_scores(counts),
                         frozen["cutoffs"])

    for ticket, receipt in audits.items():
        review = sealed["judgments"].get(ticket)
        receipt["readable"] = False if review is None else review["readable"]
    plants = [receipt for receipt in audits.values() if receipt["kind"] == "plant"]
    nulls = [receipt for receipt in audits.values() if receipt["kind"] in NULLS]
    assert len(plants) == 4 and len(nulls) == 12
    for row in plants:
        row["qualifies"] = bool(
            row.get("correct", 0) >= MIN_CORRECT and row["readable"] and row["exact_replays"]
            and (row["distinct_texts"] > 1 or row["correct"] == TOTAL)
        )
    nqual = sum(row["qualifies"] for row in plants)
    clean_nulls = sum(row["status"] == "complete" and not row["readable"] for row in nulls)
    status = "passed" if nqual >= MIN_PLANTS and clean_nulls == len(nulls) else "failed"
    write(EVALUATION, {
        "started": started, "finished": utc(), "revealed_utc": release["revealed_utc"],
        "cpu_seconds": time.process_time() - cpu_start, "salt": answers["salt"],
        "ready": True, "gate": status, "qualifying_plants": nqual, "clean_nulls": clean_nulls,
        "exact_plants": sum(row.get("correct") == TOTAL for row in plants),
        "exact_keys": sum(row.get("exact_key", False) for row in plants),
        "solver_cpu_seconds": sum(row["cpu_seconds"] for row in audits.values()),
        "deterministic_solution_sha256": digest(dumps(deterministic_solution(solved))),
        "rows": audits,
    })
    write(MANIFEST, {
        "files": {p.name: pin(p) for p in (COUNTS, CHALLENGE, SOLVED, REVEAL,
                                          BULK / "development_cases.json",
                                          BULK / "development_solved.json")},
        "regenerate": "python3 -B scripts/work/W314/gate.py reconstruct",
    })
    print("Gate:", status, "Qualifying plants:", nqual, "Complete unreadable nulls:", clean_nulls)


def reconstruct():
    started = utc()
    evaluation = read(EVALUATION)
    settings = read(FREEZE)
    for name, expected in settings["pins"].items():
        assert pin(ROOT / name) == expected
    books = sampling.load_books()
    independent = gear_audit.independent_books()
    counts = sampling.train(books, gear.TRAIN)
    assert books == independent and counts == gear_audit.independent_counts(independent)
    assert digest(dumps(counts)) == settings["counts_sha256"]
    cases = cohort(books, "fresh", evaluation["salt"])
    packets = {ticket: cases[ticket]["cipher"] for ticket in sorted(cases)}
    challenge = {"counts": counts, "cutoffs": settings["cutoffs"], "packets": packets}
    commitment = read(COMMITMENT)
    assert digest(dumps(challenge)) == commitment["input_sha256"]
    assert digest(dumps({"salt": evaluation["salt"], "cases": cases})) == commitment["answer_sha256"]
    tables = search.models(counts)
    rows = {tid: solve_ticket(packet, tables, settings["cutoffs"]) for tid, packet in packets.items()}
    rerun = digest(dumps(deterministic_solution({"rows": rows})))
    assert rerun == evaluation["deterministic_solution_sha256"]
    print(f"Reconstructed both commitments and all solver decisions, {started}–{utc()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("calibrate", "review-development", "freeze", "holdout",
                                           "solve", "review", "seal", "evaluate", "reconstruct"))
    parser.add_argument("args", nargs="*")
    ns = parser.parse_args()
    if ns.command in {"freeze", "seal"}:
        if len(ns.args) != 1:
            parser.error("Provide the path to one JSON judgments file")
        (freeze if ns.command == "freeze" else seal)(ROOT / ns.args[0])
    elif ns.command in {"review", "review-development"}:
        review("fresh" if ns.command == "review" else "development", ns.args)
    else:
        if ns.args:
            parser.error("This command takes no extra argument")
        {"calibrate": calibrate, "holdout": holdout, "solve": solve_fresh,
         "evaluate": evaluate, "reconstruct": reconstruct}[ns.command]()


if __name__ == "__main__":
    main()
