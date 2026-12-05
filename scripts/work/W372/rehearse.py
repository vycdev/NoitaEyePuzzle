"""Rehearse the grading handoff with exposed development inputs only."""

from copy import deepcopy
from time import process_time

import gate
import samples
import selector
from model import BULK, OUT, digest, dumps, read, utc, write


def expect_assertion(func, *args):
    try:
        func(*args)
    except AssertionError:
        return
    raise AssertionError("Corruption passed evaluation")


def main():
    before = process_time()
    books = samples.audit_books()
    ciphertexts, truth = {}, {}
    for i, plant in enumerate(read(BULK / "development.json"), 1):
        language = "EN" if i <= 2 else "FI"
        identifier = f"D{i}"
        truth[identifier] = {**plant, "language": language, "family": identifier, "kind": "plant"}
        ciphertexts[identifier] = plant["wire"]
        distinct = [plant["wire"]]
        for arm in (1, 2):
            decoy = samples.null_wire(plant["wire"], distinct, ("gate-rehearsal", i, arm))
            ticket = f"{identifier}-Euler-{arm}"
            ciphertexts[ticket] = decoy["wire"]
            truth[ticket] = {**decoy, "language": language, "family": identifier,
                             "kind": f"Euler-{arm}", "plant": identifier}
            distinct.append(decoy["wire"])
    answer = {"salt": "exposed-development-rehearsal", "tickets": truth}
    challenge = {"counts": samples.counts_for(books), "answer_sha256": digest(dumps(answer)),
                 "packets": ciphertexts}
    solved = gate.output_for(challenge)
    judgments = {ticket: {"readable": row["offer"] is not None, "observation": "simulated"}
                 for ticket, row in solved.items()}
    result = gate.evaluate(challenge, answer, solved, judgments, books)
    assert result["status"] == "passed" and result["exact_plants"] == 4
    first = read(BULK / "one_difference.json")
    tables = selector.tables_for(challenge["counts"])
    capped = selector.solve(first["wire"], tables, cpu_limit=0.001)
    assert capped["decision"] == "cap" and capped["offer"] is None
    target = "D1-Euler-1"
    capped_rows = {**solved, target: capped}
    assert gate.evaluate(challenge, answer, capped_rows, judgments, books)["status"] == "failed"

    missing_answer = deepcopy(answer)
    missing_answer["tickets"][target]["wire"] = None
    missing_answer["tickets"][target]["error"] = "simulated control draw exhaustion"
    missing_challenge = {**challenge, "answer_sha256": digest(dumps(missing_answer)),
                         "packets": {**ciphertexts, target: None}}
    missing_rows = {**solved, target: {"decision": "missing", "offer": None, "searched": 0,
                                    "cpu_seconds": 0.0}}
    assert gate.evaluate(missing_challenge, missing_answer, missing_rows, judgments,
                         books)["status"] == "failed"

    wrong_answer = {**answer, "salt": "mutated-answer-commitment"}
    expect_assertion(gate.evaluate, challenge, wrong_answer, solved, judgments, books)
    wrong_output = deepcopy(solved)
    offer = wrong_output["D1"]["offer"]
    offer["key"] = ((offer["key"][0] + 1) % 82, *offer["key"][1:])
    expect_assertion(gate.evaluate, challenge, answer, wrong_output, judgments, books)
    write(OUT / "handoff_rehearsal.json", {
        "utc": utc(), "cpu_seconds": process_time() - before, "exposed_exact": result["exact_plants"],
        "exposed_nulls": 8, "mutated_answer_rejected": True, "mutated_key_rejected": True,
        "simulated_missing_fails_gate": True, "real_cpu_cap_fails_gate": True,
        "short_cap_exercise": capped, "judgments_simulated": True,
    })


if __name__ == "__main__":
    main()
