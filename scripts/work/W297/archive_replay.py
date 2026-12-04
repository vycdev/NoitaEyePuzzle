"""Reproduce the W297 frozen challenge from compact receipts and pinned sources."""

import time
from runpy import run_path

from audit import check_null, check_solution, check_source, independent_books
from audit import independent_counts, independent_scores, physical
from clock_search import models, solve_ticket
from protocol import BULK, HERE, LENGTHS, OUT, ROOT, TRAIN, difference, digest, dumps, pin, read, utc, write
from sampling import cohort, load_books, train


def without_cpu(row):
    return {key: value for key, value in row.items() if key != "cpu_seconds"}


def main():
    start = time.process_time()
    gate = run_path(str(HERE / "gate.py"))
    frozen = read(OUT / "freeze.json")
    commit = read(OUT / "answer_commitment.json")
    sealed = read(OUT / "seal.json")
    evaluation = read(OUT / "evaluation.json")
    for path, declared in frozen["pins"].items():
        assert pin(ROOT / path) == declared
    for filename, stated in (
        ("freeze.json", commit["freeze_sha256"]),
        ("answer_commitment.json", sealed["answer_commitment_sha256"]),
    ):
        assert pin(OUT / filename)["sha256"] == stated
    salt = evaluation["salt"]
    assert digest(salt.encode()) == commit["salt_commitment"]
    books = load_books()
    counts = train(books, TRAIN)
    assert books == independent_books() and counts == independent_counts(books)
    assert digest(dumps(counts)) == frozen["counts_sha256"]
    answers = cohort(books, "fresh", salt)
    assert digest(dumps(answers)) == commit["answers_sha256"]
    cutoffs = frozen["cutoffs"]
    payload = {
        "counts": counts, "cutoffs": cutoffs,
        "packets": {ticket: answers[ticket]["cipher"] for ticket in sorted(answers)},
    }
    assert digest(dumps(payload)) == commit["challenge_sha256"] == sealed["challenge_sha256"]
    tables, audit_tables = models(counts), independent_scores(counts)
    used, stable = {}, {}
    plants = {(case["language"], case["group"]): case for case in answers.values()
              if case["kind"] == "plant"}
    qualifying, quiet_controls = 0, 0
    for ticket, packet in payload["packets"].items():
        case = answers[ticket]
        row = solve_ticket(packet, tables, cutoffs)
        stable[ticket] = without_cpu(row)
        was = evaluation["rows"][ticket]
        assert was["readable"] == sealed["readable"][ticket]
        for key, value in without_cpu(gate["summarize"](row)).items():
            assert was[key] == value, (ticket, key)
        planted = case.get("key")
        key_rank = check_solution(packet, row, audit_tables, cutoffs, truth=planted)
        if case["kind"] == "plant":
            if packet is not None:
                check_source(case, books, used)
                assert physical(case["text"], dict.fromkeys(planted[1], planted[0])) == packet
            if row["status"] == "complete":
                for field, value in gate["rotation_metrics"](row, planted, key_rank).items():
                    assert was[field] == value
            offer = row["offer"]
            correct = sum(LENGTHS) - difference(case["text"], offer["text"]) if offer else None
            assert was.get("correct") == correct
            accepted = (
                offer is not None and was["readable"] and correct >= frozen["min_correct"]
                and (correct == sum(LENGTHS) or was["key_count"] > 1)
            )
            assert accepted == was.get("qualifies", False)
            qualifying += accepted
        else:
            if packet is not None:
                parent = plants[case["language"], case["group"]]["cipher"]
                assert was["changed"] == check_null(parent, packet, case["kind"])
            quiet_controls += row["status"] == "complete" and not was["readable"]
    assert qualifying == evaluation["qualifying"]
    assert evaluation["passed"] == (
        qualifying >= frozen["min_qualifying_plants"] and quiet_controls == frozen["matched_null_count"]
    )
    original = BULK / "fresh_solved.json"
    if original.exists():
        assert stable == {key: without_cpu(row) for key, row in read(original)["rows"].items()}
        assert pin(original)["sha256"] == sealed["outputs_sha256"]
    output = OUT / "archive_replay.json"
    proof = {
        "challenge_sha256": digest(dumps(payload)), "answer_sha256": digest(dumps(answers)),
        "stable_output_sha256": digest(dumps(stable)), "qualifying": qualifying,
        "quiet_controls": quiet_controls, "packets": len(stable),
    }
    if output.exists():
        recorded = read(output)
        assert all(recorded[key] == value for key, value in proof.items())
    else:
        write(output, {**proof, "verified_utc": utc(), "cpu_seconds": time.process_time() - start})
    print("Archive reconstruction verified ciphertexts, candidates, and gate grades.", flush=True)


if __name__ == "__main__":
    main()
