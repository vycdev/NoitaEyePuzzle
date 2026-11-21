"""Verify and grade the sealed synthetic outputs with exact all-nine replay."""
import argparse
from pathlib import Path

from bg1565_job import marker_path, verify_completed
from bg1565_prepare import COHORT, EVALUATOR, PLAN, PROTOCOL, REHEARSAL
from bg1565_runtime import BULK, PLANTS, RULE, SHUFFLES, local_pin, setup, utc, verify_local, write
from ct1544_worker import matches
from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, read, text_hash


def key_replay(case, key, groups):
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
    protocol = read(PROTOCOL)
    assert protocol["rule"] == RULE
    thresholds = protocol["timing_thresholds_awake"]
    panel = read(panel_path)
    order = [label for batch in panel["batches"] for label in batch]
    cells = panel["cells"]
    assert seal["order"] == order and set(seal["completed"]) == set(order)
    rows = {}
    for label in order:
        marker = verify_local(seal["completed"][label])
        assert marker == marker_path(directory, label)
        rows[label] = read(marker)
        verify_completed(rows[label], label, cells[label])

    # The completion receipts bind every pool and C1 pick before this process reads truth.
    opened_utc = utc()
    answers = {}
    for plant, commitment in panel["answers_sha256"].items():
        path = verify_local(panel["answer"]) if rehearsal else EVALUATOR / f"{plant}.json"
        assert local_pin(path)["sha256"] == commitment
        answers[plant] = read(path)

    grades = {}
    for label, row in rows.items():
        cell = cells[label]
        case = parse(verify_local(cell["packet"]))
        groups = read(verify_local(cell["ties"]))["nonsingleton_classes"] if cell["ties"] else []
        root = cell["kind"] == "root"
        if root:
            reference = key_replay(case, answers[cell["plant"]], groups)
        choice = row["C1"]
        first = row["first_certificate_including_prior_seconds"]
        record = dict(kind=cell["kind"], status=row["status"], C1=None, hit=False, wrong_pick=False,
                      first_certificate_awake_seconds=first,
                      first_certificate_cpu_seconds=row["first_certificate_including_prior_cpu_seconds"],
                      attempt_first_certificate_awake_seconds=row["first_certificate_seconds"],
                      attempt_first_certificate_cpu_seconds=row["first_certificate_cpu_seconds"],
                      first_certificate_under_awake_seconds={str(v): first < v if first is not None else None
                                                             for v in thresholds},
                      admitted=row["admitted"], readable=row["readable"], attempt=row["attempt"],
                      tie_clauses=row.get("tie_clauses"), C1_rule=row.get("C1_rule"),
                      solver_status=row["solver_status"], total_awake_seconds=row["timing"]["awake_seconds"],
                      total_cpu_seconds=row["timing"].get("cpu_seconds"))
        if choice:
            picked = read(verify_local(choice["witness"]))
            recovered = key_replay(case, picked, groups)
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
            record["miss"] = (None if record["hit"] else "muddle" if row["admitted"] else "wall")
        else:
            record["silent"] = (row["status"] == "DONE" and row["raw"] is not None
                                and choice is None and row["readable"] == 0)
        grades[label] = record

    report = dict(mode="rehearsal" if rehearsal else "gate", cells=grades, output_seal=local_pin(seal_path),
                  answers_opened_utc=opened_utc, graded_utc=utc())
    if rehearsal:
        hits = sum(row["hit"] for row in grades.values())
        practices = [row for row in grades.values() if row["kind"] == "root"]
        complete = all(row["status"] == "DONE" for row in grades.values())
        report.update(status="PASS" if hits and complete else "FAIL", hits=hits,
                      required_hits=1, roots=len(practices))
    else:
        nulls = [grades[label] for label in SHUFFLES]
        silent = sum(row["silent"] for row in nulls)
        null_wrong = sum(row["wrong_pick"] for row in nulls)
        verdicts, paired = {}, {}
        for arm, name in (("tied", "BLIND360"), ("untied", "UNTIED360")):
            runs = [grades[f"{plant}-{arm}"] for plant in PLANTS]
            hits, wrong = sum(row["hit"] for row in runs), sum(row["wrong_pick"] for row in runs) + null_wrong
            complete = all(row["status"] == "DONE" for row in runs + nulls)
            passed = complete and hits >= RULE["required_hits"] and wrong == 0 and silent == 4
            verdicts[arm] = dict(verdict=f'{name}-{"PASS" if passed else "FAIL"}', hits=hits, wrong_picks=wrong,
                                 required_hits=RULE["required_hits"], complete=complete)
        for plant in PLANTS:
            delta = grades[f"{plant}-tied"]["hit"] - grades[f"{plant}-untied"]["hit"]
            paired[plant] = {-1: "TIES-HURT", 0: "EVEN", 1: "TIES-HELP"}[delta]
        delta = verdicts["tied"]["hits"] - verdicts["untied"]["hits"]
        phase = ("INCOMPLETE" if not all(v["complete"] for v in verdicts.values())
                 else "PASS" if verdicts["tied"]["verdict"] == "BLIND360-PASS" else "FAIL")
        report.update(status=phase, verdicts=verdicts, paired_by_root=paired, silent_shuffles=silent,
                      paired_overall="TIES-HELP" if delta > 0 else "TIES-HURT" if delta < 0 else "EVEN",
                      shuffle_wrong_picks=null_wrong)
    write(directory / "RESULT.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--rehearsal", action="store_true")
    args = parser.parse_args()
    setup()
    expected = BULK / "rehearsal" if args.rehearsal else BULK
    assert args.directory.resolve() == expected
    grade(expected, args.rehearsal)
