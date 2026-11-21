"""Grade every sealed Noita cell with legal-key replay and no plaintext output."""
import argparse
from pathlib import Path

from cg1551_job import PLAN, marker_path, verify_completed
from cg1551_prepare import COHORT, EVALUATOR, OPENED, PROTOCOL, REHEARSAL
from cg1551_runtime import BULK, RULE, SOLVER, local_pin, setup, utc, verify_local, write
from ct1544_worker import matches
from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, read, text_hash


def check_key(case, key, groups):
    assert matches(key["plaintext"], groups)
    flat = replay(case.packet(), key)
    assert len(flat) == RULE["total"] and len(case.ciphertext) == RULE["messages"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return flat


def grade(directory, rehearsal):
    panel_path = REHEARSAL if rehearsal else COHORT
    seal_path = directory / "OUTPUT_SEAL.json"
    seal = read(seal_path)
    assert seal["panel"] == local_pin(panel_path) and seal["plan"] == local_pin(PLAN)
    assert seal["protocol"] == local_pin(PROTOCOL)
    assert read(PROTOCOL)["rule"] == RULE
    panel = read(panel_path)
    order, cells = panel["order"], panel["cells"]
    assert seal["order"] == order and set(seal["completed"]) == set(order)
    rows = {}
    for label in order:
        marker = verify_local(seal["completed"][label])
        assert marker == marker_path(directory, label)
        row = read(marker)
        verify_completed(row, label, cells[label])
        rows[label] = row

    # The output seal includes every decision and pool before evaluator access.
    answers = panel["answers_sha256"]
    roots = {label for label in order if cells[label]["kind"] == "root"}
    assert set(answers) == roots
    opened_utc = utc()
    groups = read(SOLVER / "CORE_TIES.json")["nonsingleton_classes"]
    grades, hits, wrong, silent = {}, 0, 0, 0
    for label, row in rows.items():
        case = parse(verify_local(cells[label]["packet"]))
        choice = row["C1"]
        first = row.get("first_certificate_including_prior_seconds")
        record = dict(kind=cells[label]["kind"], status=row["status"], C1=None,
                      first_certificate_seconds=first, attempt_first_certificate_seconds=row["first_certificate_seconds"],
                      first_under_1500=None if first is None else first < 1500,
                      first_under_4200=None if first is None else first < 4200,
                      admitted=row["admitted"], readable=row["readable"], attempt=row["attempt"],
                      C1_rule=row.get("C1_rule"), solver_status=row["solver_status"])
        if label in roots:
            answer_path = OPENED / f"{label}.answer.json" if rehearsal else EVALUATOR / f"{label}.json"
            assert local_pin(answer_path)["sha256"] == answers[label]
            reference = check_key(case, read(answer_path), groups)
        if choice:
            picked = read(verify_local(choice["witness"]))
            recovered = check_key(case, picked, groups)
            assert text_hash(picked["plaintext"]) == choice["text_sha256"]
            record["C1"] = dict(text_sha256=choice["text_sha256"], rank=choice["rank"],
                               exact_messages=len(case.ciphertext))
            if label in roots:
                differences = [i for i, (a, b) in enumerate(zip(reference, recovered, strict=True)) if a != b]
                correct = len(reference) - len(differences)
                record["C1"].update(correct=correct, total=len(reference), ciphertext_equivalent=True,
                                    certified_residual_positions=differences)
                hits += correct >= RULE["min_correct"]
                wrong += correct < RULE["min_correct"]
            else:
                wrong += 1
        if label not in roots:
            record["silent"] = (row["status"] == "DONE" and row["raw"] is not None
                                and choice is None and row["readable"] == 0)
            silent += record["silent"]
        grades[label] = record
    needed = 1 if rehearsal else RULE["required_hits"]
    complete = all(row["status"] == "DONE" for row in rows.values())
    passed = hits >= needed and wrong == RULE["wrong_picks"] and silent == len(cells) - len(roots)
    status = "INCOMPLETE" if not complete else "PASS" if passed else "FAIL"
    write(directory / "RESULT.json", dict(status=status, mode="rehearsal" if rehearsal else "gate",
          hits=hits, required_hits=needed, roots=len(roots), wrong_picks=wrong, silent_shuffles=silent,
          shuffles=len(cells) - len(roots), cells=grades, output_seal=local_pin(seal_path),
          answers_opened_utc=opened_utc, graded_utc=utc()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--rehearsal", action="store_true")
    args = parser.parse_args()
    setup()
    expected = BULK / "rehearsal" if args.rehearsal else BULK
    assert args.directory.resolve() == expected
    grade(expected, args.rehearsal)
