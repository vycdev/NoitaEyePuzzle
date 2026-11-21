"""Grade the fully sealed puzzle outputs, without printing texts or keys."""
import argparse
from pathlib import Path

from gt1542_runtime import BULK, OUT, PLANTS, ROOT, RULE, SHUFFLES, WORK, local_pin, setup, utc, verify_local, write
from sc1409_replay_io import parse, read, text_hash


def grade(directory, rehearsal):
    from ds1484_packets import replay
    from nm1399_run import physical

    cohort = WORK / "rehearsal.json" if rehearsal else OUT / "PANEL.json"
    seal_path = directory / "OUTPUT_SEAL.json"
    seal = read(seal_path)
    assert seal["panel"] == local_pin(cohort) and seal["plan"] == local_pin(OUT / "PLAN.md")
    panel = read(cohort)
    order = panel["order"] if rehearsal else [*PLANTS, *SHUFFLES]
    assert seal["order"] == order and set(seal["completed"]) == set(order)
    cells = panel["cells"]
    rows = {}
    for label in order:
        marker = verify_local(seal["completed"][label])
        assert marker == directory / "cells" / label / "COMPLETE.json"
        row = read(marker)
        assert row["label"] == label and row["cell"] == cells[label]
        assert row["status"] in {"DONE", "ERROR"} and row["timing"]["reaped"]
        if row["raw"]:
            verify_local(row["raw"])
        if row["C1"]:
            verify_local(row["C1"]["witness"])
        rows[label] = row

    # All cell outcomes and answer-free C1 decisions are committed before
    # the first evaluator packet is opened.
    answers = panel["sealed_answers"]
    roots = {label for label in order if cells[label]["kind"] == "root"}
    assert set(answers) == roots
    opened_utc = utc()
    grades, hits, wrong, silent = {}, 0, 0, 0
    for label, row in rows.items():
        case = parse(verify_local(cells[label]["packet"]))
        choice = row["C1"]
        record = dict(kind=cells[label]["kind"], status=row["status"], C1=None,
                      first_certificate_seconds=row["first_certificate_seconds"], admitted=row["admitted"],
                      readable=row["readable"], attempt=row["attempt"], C1_rule=row.get("C1_rule"))
        if label in roots:
            answer = read(verify_local(answers[label]))["key"]
            reference = replay(case.packet(), answer)
            assert len(reference) == RULE["total"]
        if choice:
            picked = read(verify_local(choice["witness"]))
            recovered = replay(case.packet(), picked)
            physical(case.packet(), picked, picked["plaintext"], case.names, case.moves)
            assert len(recovered) == RULE["total"] and text_hash(picked["plaintext"]) == choice["text_sha256"]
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
            record["silent"] = row["status"] == "DONE" and not choice and not row["readable"]
            silent += record["silent"]
        grades[label] = record
    needed = 1 if rehearsal else RULE["required_hits"]
    completed = all(row["status"] == "DONE" for row in rows.values())
    passed = hits >= needed and not wrong and silent == len(cells) - len(roots)
    status = "INCOMPLETE" if not completed else "PASS" if passed else "FAIL"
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
