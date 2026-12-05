"""Exercise the grade on development data and rejected handoff mutations."""

from copy import deepcopy
from time import process_time

import gate
from common import OUT, checked_books, model


def simulate(output):
    return {ticket: {"readable": row["offer"] is not None, "observation": "Simulated.",
                     "bodies_read": 0 if row["offer"] is None else len(model.LENGTHS)}
            for ticket, row in output.items()}


def expect_assertion(run):
    try:
        run()
    except AssertionError:
        return
    raise AssertionError("Corruption passed evaluation")


def main():
    before = process_time()
    books, counts = checked_books()
    challenge, answer = gate.assemble(books, counts, "exposed-development", "rehearsal",
                                      model.DEVELOPMENT, "rehearsal")
    solved = gate.solve_for(challenge)

    def evaluate(challenge, answer, solved):
        return gate.evaluate(challenge, answer, solved, simulate(solved), books, model.DEVELOPMENT)

    baseline = evaluate(challenge, answer, solved)
    assert baseline["status"] == "passed" and baseline["exact_plants"] == 4
    cap_ticket = next(key for key, row in answer["tickets"].items() if row["kind"] == "Euler-1")
    plant_ticket = answer["tickets"][cap_ticket]["plant"]
    capped = gate.factor.solve(challenge["packets"][cap_ticket], counts, 0.0001)
    assert capped["decision"] == "cap" and capped["offer"] is None
    changed = {**solved, cap_ticket: capped}
    assert evaluate(challenge, answer, changed)["status"] == "failed"

    missing = deepcopy(answer)
    missing["tickets"][cap_ticket].update(wire=None, error="Simulated draw exhaustion")
    reduced = {**challenge, "answer_sha256": model.digest(model.dumps(missing)),
               "packets": {**challenge["packets"], cap_ticket: None}}
    changed = {**solved, cap_ticket: {"decision": "missing", "offer": None,
                                    "searched": 0, "cpu_seconds": 0}}
    assert evaluate(reduced, missing, changed)["status"] == "failed"

    expect_assertion(lambda: evaluate(challenge, {**answer, "salt": "changed"}, solved))
    damaged = deepcopy(solved)
    key = damaged[plant_ticket]["offer"]["key"]
    key[0] = (key[0] + 1) % model.RADIX
    expect_assertion(lambda: evaluate(challenge, answer, damaged))
    model.write(OUT / "rehearsal.json", {
        "utc": model.utc(), "exact": baseline["exact_plants"], "controls": 8,
        "reading_flags_simulated": True, "cap": capped, "missing_rejected": True,
        "bad_commitment_rejected": True, "bad_selection_rejected": True,
        "cpu_seconds": process_time() - before,
    })


if __name__ == "__main__":
    main()
