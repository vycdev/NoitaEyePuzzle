"""Calibrate, freeze, hold answers until review is sealed, and replay W297."""

import argparse
import itertools
import math
import platform
import secrets
import subprocess
import sys
import time

from audit import (
    check_null, check_solution, check_source, independent_books,
    independent_counts, independent_scores, physical, tiny_exhaustion,
)
from protocol import (
    BASE, BULK, CALIBRATION, CPU_SECONDS, FRESH, HERE, INCREMENTS, LENGTHS, NOTE,
    OUT, PALETTES, PREFIX, ROOT, SEED, SIZE, SOURCES, TRAIN, difference, digest,
    dumps, pin, read, utc, validate_key, write,
)
from sampling import alternatives, cohort, load_books, train
from clock_search import models, select, solve_ticket

DEVELOPMENT = OUT / "development.json"
DEV_REVIEW = OUT / "development_review.json"
FREEZE = OUT / "freeze.json"
PROTOCOL = OUT / "protocol.md"
CHALLENGE = BULK / "fresh_input.json"
SOLVED = BULK / "fresh_solved.json"
JUDGMENTS = BULK / "judgments.json"
SEAL = OUT / "seal.json"
REVEAL = BULK / "reveal.json"
COMMIT = OUT / "answer_commitment.json"
EVALUATION = OUT / "evaluation.json"
CODE = (
    *(HERE / name for name in ("protocol.py", "sampling.py", "clock_search.py", "audit.py", "gate.py")),
    ROOT / "scripts/work/W273/spec.py",
    ROOT / "scripts/work/W273/samples.py",
    ROOT / "scripts/work/W273/selector.py",
    ROOT / "scripts/work/W276/rotation.py",
    ROOT / "scripts/work/W214/core.py",
    ROOT / "scripts/work/W214/source.py",
    ROOT / "scripts/lag4_isomorph_precision.py",
    ROOT / "scripts/class_xgak.py",
)


def reduce_offer(offer):
    return {k: v for k, v in offer.items() if k != "text"} if offer is not None else None


def summarize(row):
    unique_keys = {(c["key"][0], tuple(c["key"][1])) for c in row["census"]}
    return {
        "status": row["status"], "cpu_seconds": row["cpu_seconds"],
        "key_count": len(unique_keys),
        "palette_counts": {language: sum(c["language"] == language for c in row["census"])
                           for language in PALETTES},
        "offer": reduce_offer(row["offer"]),
        "first_legal_rotation_rank": min((c["rotation_rank"] for c in row["census"]), default=None),
        "rotation": row.get("rotation"),
    }


def rotation_metrics(row, key, key_rank):
    predicted = row["rotation"]
    delta, phases = key
    subsets = itertools.combinations(range(len(BASE)), len(phases))
    subset_rank = next(i for i, sub in enumerate(subsets, 1) if sub == tuple(phases))
    return {
        "phase_overlap": len(set(predicted["phases"]) & set(phases)),
        "delta_exact": predicted["delta"] == delta,
        "true_rotation_rank": key_rank,
        "true_lex_rank": (delta - 1) * (SIZE // 82) + subset_rank,
    }


def calibrate():
    started = utc()
    cpu_start = time.process_time()
    tiny = tiny_exhaustion()
    books = load_books()
    audit_books = independent_books()
    counts = train(books, TRAIN)
    assert books == audit_books and counts == independent_counts(audit_books)
    tables, audit_tables = models(counts), independent_scores(counts)
    uncut = dict.fromkeys(PALETTES)
    used = {language: [] for language in PALETTES}
    primary = cohort(books, "development", used=used)
    rows = {ticket: solve_ticket(case["cipher"], tables, uncut)
            for ticket, case in primary.items()}
    for ticket, row in rows.items():
        assert row["status"] == "complete", (ticket, primary[ticket].get("error"), row["status"])

    maxima, cutoffs = {}, {}
    for language in PALETTES:
        scores = [
            c["score"] for ticket, case in primary.items()
            if case["language"] == language and case["kind"] != "plant"
            for c in rows[ticket]["census"] if c["language"] == language
        ]
        maxima[language] = max(scores, default=None)
        cutoffs[language] = math.nextafter(max(scores), math.inf) if scores else None
    for row in rows.values():
        row["offer"] = select(row["census"], cutoffs)

    outside = alternatives(books, used)
    rows.update({ticket: solve_ticket(case["cipher"], tables, cutoffs)
                 for ticket, case in outside.items()})
    cases = {**primary, **outside}
    parents = {(case["language"], case["group"]): case for case in primary.values()
               if case["kind"] == "plant"}
    audit_used = {}
    receipt = {}
    for ticket, case in cases.items():
        row, packet = rows[ticket], case["cipher"]
        assert row["status"] == "complete", (ticket, row["status"])
        kind = case["kind"]
        key = case.get("key")
        key_rank = check_solution(packet, row, audit_tables, cutoffs,
                                  exhaustive=kind == "plant", truth=key)
        detail = {"language": case["language"], "kind": kind, "group": case["group"],
                  **summarize(row)}
        if kind in {"plant", "exact-fold", "distinct-increments"}:
            if kind != "distinct-increments":
                check_source(case, audit_books, audit_used)
            else:
                partner = outside[ticket.replace("distinct-increments", "exact-fold")]
                assert partner["windows"] == case["windows"] and partner["text"] == case["text"]
            second = dict(case["second"]) if key is None else dict.fromkeys(key[1], key[0])
            assert physical(case["text"], second) == packet
            detail["offer_correct"] = (
                sum(LENGTHS) - difference(case["text"], row["offer"]["text"])
                if row["offer"] is not None else None
            )
            if key is not None:
                assert any(c["language"] == case["language"] and c["key"] == key
                           and c["text"] == case["text"] for c in row["census"])
                detail |= {"planted_key": key, **rotation_metrics(row, key, key_rank)}
        else:
            parent = parents[case["language"], case["group"]]
            detail["changed"] = check_null(parent["cipher"], packet, kind)
            detail["packet_draws"] = case["packet_draws"]
            detail["body_proposals"] = case["body_proposals"]
        receipt[ticket] = detail

    # Exercise cap and incomplete output schemas without affecting the live cap.
    assert solve_ticket(None, tables, cutoffs)["status"] == "incomplete"
    capped = solve_ticket(primary["D01"]["cipher"], tables, cutoffs, seconds=0.005)
    assert capped["status"] == "capped" and capped["census"] == [] and capped["offer"] is None
    hashes = {
        "packets_sha256": write(BULK / "development_cases.json", cases),
        "outputs_sha256": write(BULK / "development_solved.json", {"rows": rows}),
        "counts_sha256": write(BULK / "counts.json", counts),
    }
    write(DEVELOPMENT, {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "toy_censuses": tiny, "exhaustive_full_censuses": 4,
        "null_maxima": maxima, "cutoffs": cutoffs, "rows": receipt, **hashes,
    })
    print("Development complete", "offers", sum(row["offer"] is not None for row in rows.values()),
          "cutoffs", cutoffs, flush=True)


def freeze():
    development = read(DEVELOPMENT)
    review = read(DEV_REVIEW)
    assert set(review["readable"]) == {ticket for ticket, row in development["rows"].items()
                                      if row["offer"] is not None}
    assert all(type(verdict) is bool for verdict in review["readable"].values())
    source = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = "# W297 frozen gate protocol\n\n" + source.split("\n## What was run\n", 1)[0].strip() + "\n"
    with PROTOCOL.open("x", encoding="utf-8") as file:
        file.write(protocol)
    pinned = (
        PROTOCOL, DEVELOPMENT, DEV_REVIEW, *SOURCES.values(), *CODE,
    )
    frozen = {
        "frozen_utc": utc(), "python": platform.python_version(),
        "seed_root": SEED, "increments": INCREMENTS, "baseline": BASE, "key_menu": SIZE,
        "lengths": LENGTHS, "training": TRAIN, "development": CALIBRATION, "fresh": FRESH,
        "palettes": {name: sorted(palette) for name, palette in PALETTES.items()},
        "cpu_seconds_per_packet": CPU_SECONDS, "preserved_prefix": PREFIX,
        "min_correct": 1007, "min_qualifying_plants": 3, "matched_null_count": 8,
        "cutoffs": development["cutoffs"], "counts_sha256": development["counts_sha256"],
        "pins": {str(path.relative_to(ROOT)): pin(path) for path in pinned},
    }
    write(FREEZE, frozen)
    print("Frozen", frozen["frozen_utc"], flush=True)


def frozen_settings():
    frozen = read(FREEZE)
    for name, declared in frozen["pins"].items():
        assert pin(ROOT / name) == declared, name
    assert pin(BULK / "counts.json")["sha256"] == frozen["counts_sha256"]
    return frozen


def challenge(books, salt, frozen):
    answers = cohort(books, "fresh", salt)
    # Opaque IDs are also sorted here for display, independent of generator order.
    return answers, {
        "counts": read(BULK / "counts.json"), "cutoffs": frozen["cutoffs"],
        "packets": {ticket: answers[ticket]["cipher"] for ticket in sorted(answers)},
    }


def holdout():
    frozen = frozen_settings()
    assert not any(path.exists() for path in (CHALLENGE, SOLVED, COMMIT, SEAL, REVEAL))
    # Keep the seed and answers in this evaluator process. Only input goes to the solver.
    salt = secrets.token_hex(32)
    answers, payload = challenge(load_books(), salt, frozen)
    answer_hash = digest(dumps(answers))
    write(COMMIT, {
        "prepared_utc": utc(), "salt_commitment": digest(salt.encode()),
        "answers_sha256": answer_hash, "freeze_sha256": pin(FREEZE)["sha256"],
        "challenge_sha256": write(CHALLENGE, payload),
    })
    subprocess.run([sys.executable, "-B", str(HERE / "clock_search.py"), "run"], check=True)
    print("Opaque outputs ready. Waiting for the sealed review.", flush=True)
    if input().strip() != "reveal":
        raise RuntimeError("Expected a reveal instruction after sealing")
    sealed = read(SEAL)
    check_seal(sealed)
    write(REVEAL, {"revealed_utc": utc(), "salt": salt, "answers": answers})
    grade(answers, frozen, salt, sealed)


def check_seal(sealed):
    assert sealed["answer_commitment_sha256"] == pin(COMMIT)["sha256"]
    assert sealed["challenge_sha256"] == pin(CHALLENGE)["sha256"]
    assert sealed["outputs_sha256"] == pin(SOLVED)["sha256"]
    assert sealed["judgments_sha256"] == pin(JUDGMENTS)["sha256"]


def seal():
    assert not REVEAL.exists()
    output = read(SOLVED)["rows"]
    judgments = read(JUDGMENTS)
    assert set(judgments["readable"]) == set(output)
    for ticket, call in judgments["readable"].items():
        assert type(call) is bool
        assert not call or output[ticket]["offer"] is not None
    write(SEAL, {
        "sealed_utc": utc(), "answer_commitment_sha256": pin(COMMIT)["sha256"],
        "challenge_sha256": pin(CHALLENGE)["sha256"], "outputs_sha256": pin(SOLVED)["sha256"],
        "judgments_sha256": pin(JUDGMENTS)["sha256"], **judgments,
    })
    print("Sealed", flush=True)


def evaluate(answers, frozen, sealed):
    start = time.process_time()
    books = independent_books()
    counts = independent_counts(books)
    assert counts == read(BULK / "counts.json")
    tables = independent_scores(counts)
    output = read(SOLVED)["rows"]
    cutoff = frozen["cutoffs"]
    assert set(output) == set(answers)
    parents = {(case["language"], case["group"]): case for case in answers.values()
               if case["kind"] == "plant"}
    used = {}
    rows = {}
    for ticket, result in output.items():
        case = answers[ticket]
        packet, kind, key = case["cipher"], case["kind"], case.get("key")
        readable = sealed["readable"][ticket]
        detail = {"language": case["language"], "group": case["group"],
                  "runes": case["runes"], "kind": kind, "readable": readable,
                  "sampling_error": case.get("error"), **summarize(result)}
        offer = result["offer"]
        key_rank = check_solution(packet, result, tables, cutoff, truth=key)
        if kind == "plant" and packet is not None:
            validate_key(key)
            check_source(case, books, used)
            assert physical(case["text"], dict.fromkeys(key[1], key[0])) == packet
            if result["status"] == "complete":
                assert any(c["key"] == key and c["language"] == case["language"]
                           and c["text"] == case["text"] for c in result["census"])
                detail |= rotation_metrics(result, key, key_rank)
            correct = sum(LENGTHS) - difference(case["text"], offer["text"]) if offer else None
            qualifies = (
                offer is not None and readable and correct >= frozen["min_correct"]
                and (correct == sum(LENGTHS) or detail["key_count"] > 1)
            )
            # Distinct sparse keys differ on an observed phase and yield distinct texts.
            # The two forward checks above certify equal-ciphertext differences.
            detail |= {"correct": correct, "planted_key": key, "qualifies": qualifies,
                       "exact_text": correct == sum(LENGTHS),
                       "exact_key": bool(offer and offer["key"] == key),
                       "independent_body_replays": len(LENGTHS) if offer is not None else 0}
        elif kind != "plant" and packet is not None:
            parent = parents[case["language"], case["group"]]
            detail["changed"] = check_null(parent["cipher"], packet, kind)
            detail["packet_draws"] = case["packet_draws"]
            detail["body_proposals"] = case["body_proposals"]
        rows[ticket] = detail
    plants = [row for row in rows.values() if row["kind"] == "plant"]
    nulls = [row for row in rows.values() if row["kind"] != "plant"]
    assert len(plants) == 4 and len(nulls) == frozen["matched_null_count"]
    qualifying = sum(row.get("qualifies", False) for row in plants)
    null_ok = all(row["status"] == "complete" and not row["readable"] for row in nulls)
    return {
        "rows": rows, "qualifying": qualifying, "all_matched_nulls_complete_and_unreadable": null_ok,
        "passed": qualifying >= frozen["min_qualifying_plants"] and null_ok,
        "audit_cpu_seconds": time.process_time() - start,
    }


def grade(answers, frozen, salt, sealed):
    commitment = read(COMMIT)
    assert digest(salt.encode()) == commitment["salt_commitment"]
    assert digest(dumps(answers)) == commitment["answers_sha256"]
    assert commitment["freeze_sha256"] == pin(FREEZE)["sha256"]
    assert commitment["challenge_sha256"] == pin(CHALLENGE)["sha256"]
    evaluation = evaluate(answers, frozen, sealed)
    write(EVALUATION, {
        **evaluation, "evaluated_utc": utc(), "revealed_utc": read(REVEAL)["revealed_utc"],
        "salt": salt, "revealed_bundle_sha256": pin(REVEAL)["sha256"],
    })
    print("Gate passed:", evaluation["passed"], "qualifying:", evaluation["qualifying"], flush=True)


def reconstruct():
    frozen = frozen_settings()
    sealed = read(SEAL)
    check_seal(sealed)
    expected = read(EVALUATION)
    salt = expected["salt"]
    answers, payload = challenge(load_books(), salt, frozen)
    assert payload == read(CHALLENGE) and answers == read(REVEAL)["answers"]
    assert digest(dumps(answers)) == read(COMMIT)["answers_sha256"]
    assert digest(salt.encode()) == read(COMMIT)["salt_commitment"]
    assert digest(dumps(payload)) == read(COMMIT)["challenge_sha256"]
    previous = read(SOLVED)["rows"]
    tables = models(payload["counts"])
    for ticket, packet in payload["packets"].items():
        now = solve_ticket(packet, tables, frozen["cutoffs"])
        recorded = previous[ticket]
        assert {k: v for k, v in now.items() if k != "cpu_seconds"} == {
            k: v for k, v in recorded.items() if k != "cpu_seconds"
        }
    audited = evaluate(answers, frozen, sealed)
    for key in ("rows", "qualifying", "all_matched_nulls_complete_and_unreadable", "passed"):
        assert expected[key] == audited[key]
    print("Reconstruction reproduced all sealed outputs, source windows, and grades.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = {f.__name__: f for f in (calibrate, freeze, holdout, seal, reconstruct)}
    parser.add_argument("command", choices=tuple(commands))
    args = parser.parse_args()
    commands[args.command]()


if __name__ == "__main__":
    main()
