"""Seal replayed puzzle picks before opening the evaluator's answer copies."""
from pathlib import Path
from unittest.mock import patch

import ag1539_grade as grading
from bg1535_run import verify_certificate
from me1566_runtime import WORK, pin, read, verify, write
from me1566_worker import local_case
from sc1409_replay_io import text_hash

ELIGIBLE = {"UNSAT_ROOT", "UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}


def selection(label, name, timing, spec, shared_cpu):
    packet = Path(verify(spec["packet"])["path"])
    grading.WORK = WORK
    grading.SHUFFLE = "en0-shuffle"
    with (patch.object(grading, "packet", lambda _: packet),
          patch.object(grading, "load_case", local_case)):
        full = grading.select(name, label, grading.EAGER, timing)
    stats, entries, chosen = full
    raw = read(stats["solver_snapshot"]["path"]) if stats["solver_snapshot"] else {}
    cpu_marks = raw.get("cpu_at_certificate", [])
    certificates = {record["text_sha256"]: cpu for record, cpu
                    in zip(raw.get("certificates", []), cpu_marks, strict=True)}
    assert cpu_marks == sorted(cpu_marks)
    matched_entries = [row for row in entries if certificates[row["text_sha256"]] <= shared_cpu]
    pool = grading.c1.Pool(packet, local_case(packet), matched_entries, {})
    matched_chosen, matched_rule = grading.c1.choose_c1(pool, grading.c1.ranked(pool))
    stats["first_certificate_cpu_seconds"] = min(cpu_marks) if entries else None
    stats["continuation_trace"] = raw.get("continuation", [])
    stats["initial_cnf"] = raw.get("initial_cnf")
    stats["C1_pick"] = seal_pick(name, chosen)
    matched_stats = dict(stats, certificates=len(matched_entries), C1_rule=matched_rule,
                         C1_pick_sha256=matched_chosen["text_sha256"] if matched_chosen else None,
                         C1_pick=seal_pick(f"{name}-matched", matched_chosen), common_cpu_seconds=shared_cpu)
    return full, (matched_stats, matched_entries, matched_chosen)


def seal_pick(name, record):
    if record is None:
        return None
    path = WORK / "certificates" / f"{name}-pick.json"
    write(path, record["witness"])
    return pin(path)


def grade(selection, spec):
    stats, entries, chosen = selection
    packet = verify(spec["packet"])["path"]
    case = local_case(packet)
    if chosen:
        assert verify(stats["C1_pick"])
        verify_certificate(case, chosen)
    truth = read(verify(spec["answer"])["path"]) if "answer" in spec else None
    if truth:
        verify_certificate(case, dict(witness=truth, text_sha256=text_hash(truth["plaintext"])))
        flat_truth = [x for line in truth["plaintext"] for x in line]

        def correct(entry):
            return sum(a == b for a, b in zip(entry["flat"], flat_truth, strict=True))

        best = max(map(correct, entries), default=None)
        picked = correct(chosen) if chosen else None
    else:
        best = picked = None
    eligible = stats["status"] in ELIGIBLE
    return dict(stats, best_correct=best, C1_correct=picked, evaluable=eligible,
                hit=eligible and picked is not None and picked >= 1007,
                wrong_pick=chosen is not None and (picked is None or picked < 1007),
                exact_planted_text_in_pool=(best == 1027) if truth else None,
                certified_equivalent=bool(chosen and truth),
                null_silent=eligible and chosen is None if truth is None else None)
