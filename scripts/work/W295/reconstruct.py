"""Rebuild the blinded artifacts from the frozen source, disclosed salt, and seal."""

from gate import (
    CHALLENGE, EVALUATION, JUDGMENTS, REVEAL, SEAL, SOLVED, frozen_settings, evaluate,
)
from cases import load_books, make_cohort, train
from decode_gate import solve_packets
from protocol import BULK, TRAIN, digest, dumps, pin, read, write


def recover(path, value, expected):
    assert digest(dumps(value)) == expected, path
    if path.exists():
        assert pin(path)["sha256"] == expected, path
    else:
        write(path, value)


def main():
    BULK.mkdir(parents=True, exist_ok=True)
    frozen, sealed, evaluated = frozen_settings(), read(SEAL), read(EVALUATION)
    books = load_books()
    counts = train(books, TRAIN)
    assert digest(dumps(counts)) == frozen["model_sha256"]
    salt = evaluated["salt_after_seal"]
    tickets = make_cohort(books, "fresh", salt)
    answers = {"salt": salt, "tickets": tickets}
    challenge = {
        "prepared_utc": sealed["prepared_utc"], "freeze_sha256": sealed["freeze_sha256"],
        "answer_sha256": sealed["answer_sha256"], "counts": counts, "cutoffs": frozen["cutoffs"],
        "packets": {ticket: case["cipher"] for ticket, case in sorted(tickets.items())},
    }
    solved = solve_packets(challenge)
    for id_, row in solved["rows"].items():
        assert row["status"] == evaluated["tickets"][id_]["status"], id_
        row["cpu_seconds"] = evaluated["tickets"][id_]["cpu_seconds"]
    solved.update(started=sealed["solver_started"], finished=sealed["solver_finished"])
    recover(CHALLENGE, challenge, sealed["challenge_sha256"])
    recover(SOLVED, solved, sealed["solved_sha256"])
    recover(JUDGMENTS, sealed["readability"], sealed["judgments_sha256"])
    recover(REVEAL, answers, sealed["answer_sha256"])
    evaluate(answers, books, frozen, replay=True)


if __name__ == "__main__":
    main()
