"""Open the synthetic evaluator only after verifying the untied output seal."""
import argparse

from bg1565_grade import key_replay
from bg1565_prepare import EVALUATOR
from bg1565_runtime import RULE
from sc1409_replay_io import parse, text_hash
from un1567_common import BULK, local_pin, read, setup, utc, verify_local, write
from un1567_job import THRESHOLDS, marker_path, panel, sealed, verify_completed


def grade(directory, rehearsal):
    inputs = panel(rehearsal)
    order = [label for batch in inputs["batches"] for label in batch]
    seal_path = directory / "OUTPUT_SEAL.json"
    seal = read(seal_path)
    assert seal == sealed(directory, order, rehearsal)
    rows = {}
    for label in order:
        marker = verify_local(seal["completed"][label])
        assert marker == marker_path(directory, label)
        row = read(marker)
        verify_completed(row, label, inputs["cells"][label])
        assert row.get("tie_clauses", 0) == 0
        if row["raw"]:
            raw = read(verify_local(row["raw"]))
            assert raw["initial_families"].get("copy_ties", {}).get("clauses", 0) == 0
        rows[label] = row

    opened_utc = utc()
    answers = {}
    for plant, commitment in inputs["answers_sha256"].items():
        path = verify_local(inputs["answer"]) if rehearsal else EVALUATOR / f"{plant}.json"
        assert local_pin(path)["sha256"] == commitment
        answers[plant] = read(path)

    grades = {}
    for label, row in rows.items():
        cell = inputs["cells"][label]
        case = parse(verify_local(cell["packet"]))
        root = cell["kind"] == "root"
        if root:
            reference = key_replay(case, answers[cell["plant"]], [])
        choice = row["C1"]
        first = row["first_certificate_including_prior_seconds"]
        cpu = row["first_certificate_including_prior_cpu_seconds"]
        record = dict(kind=cell["kind"], status=row["status"], C1=None, hit=False, wrong_pick=False,
                      first_certificate_awake_seconds=first, first_certificate_cpu_seconds=cpu,
                      attempt_first_certificate_awake_seconds=row["first_certificate_seconds"],
                      attempt_first_certificate_cpu_seconds=row["first_certificate_cpu_seconds"],
                      first_certificate_under_awake_seconds={str(v): first < v if first is not None else None
                                                             for v in THRESHOLDS},
                      first_certificate_under_cpu_seconds={str(v): cpu < v if cpu is not None else None
                                                           for v in THRESHOLDS},
                      admitted=row["admitted"], readable=row["readable"], attempt=row["attempt"],
                      tie_clauses=row.get("tie_clauses"), C1_rule=row.get("C1_rule"),
                      solver_status=row["solver_status"], total_awake_seconds=row["timing"]["awake_seconds"],
                      total_cpu_seconds=row["timing"].get("cpu_seconds"))
        if choice:
            picked = read(verify_local(choice["witness"]))
            recovered = key_replay(case, picked, [])
            assert text_hash(picked["plaintext"]) == choice["text_sha256"]
            record["C1"] = dict(text_sha256=choice["text_sha256"], rank=choice["rank"], exact_messages=9)
            if root:
                differences = [i for i, (a, b) in enumerate(zip(reference, recovered, strict=True)) if a != b]
                correct = len(reference) - len(differences)
                record["C1"].update(correct=correct, total=len(reference), ciphertext_equivalent=True,
                                    certified_residual_positions=differences)
                record.update(hit=correct >= RULE["min_correct"], wrong_pick=correct < RULE["min_correct"])
            else:
                record["wrong_pick"] = True
        if root:
            record["miss"] = None if record["hit"] else "muddle" if row["admitted"] else "wall"
        else:
            record["silent"] = (row["status"] == "DONE" and row["raw"] is not None
                                and choice is None and row["readable"] == 0)
        grades[label] = record

    hits = sum(row["hit"] for row in grades.values())
    wrong = sum(row["wrong_pick"] for row in grades.values())
    silent = sum(row.get("silent", False) for row in grades.values())
    complete = all(row["status"] == "DONE" for row in grades.values())
    target = 1 if rehearsal else RULE["required_hits"]
    passed = complete and hits >= target and wrong == 0 and silent == (1 if rehearsal else 4)
    status = "PASS" if passed else "FAIL" if complete else "INCOMPLETE"
    write(directory / "RESULT.json", dict(mode="rehearsal" if rehearsal else "gate", cells=grades,
          status=status, verdict=f"UNTIED360-{status}", hits=hits, required_hits=target, wrong_picks=wrong,
          silent_shuffles=silent, output_seal=local_pin(seal_path), answers_opened_utc=opened_utc, graded_utc=utc()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehearsal", action="store_true")
    args = parser.parse_args()
    setup()
    grade(BULK / "rehearsal" if args.rehearsal else BULK, args.rehearsal)
