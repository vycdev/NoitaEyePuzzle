"""Select, seal and evaluate frozen C1 outputs for the practice gate."""
from pathlib import Path
import subprocess
from unittest.mock import patch

import ag1539_grade as grading
from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import text_hash
from ug1560_run import MINIMUM, NULL, PAIRS, PILOT, PLANTS
from ug1560_runtime import CAP, HARD, OUT, RESERVE, WORK, awake, batch, checkpoint, pin, read, start, verify, worker, write
from ug1560_worker import local_case

ELIGIBLE = {"UNSAT_ROOT", "UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}


def validate_publication():
    frozen = read(OUT / "PREFREEZE.json")
    for record in (frozen["plan"], frozen["sources"], *frozen["wrapper"], pin(OUT / "COHORT.json"),
                   pin(OUT / "STAGE1.json"), pin(OUT / "PREFREEZE.json")):
        path = Path(verify(record)["path"])
        assert subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=15) == path.read_bytes(), path
    pins = read(OUT / "PINS.json")
    for record in [*pins["frozen"].values(), *pins["assets"].values(), pins["exporter"]]:
        verify(record)


def case_spec(label):
    if label == PILOT:
        return read(OUT / "STAGE0.json")["pilot"]
    data = read(OUT / "COHORT.json")
    return data["null"] if label == NULL else data["plants"][label]


def job(label, name, ties):
    spec = case_spec(label)
    packet, root = (Path(verify(spec[field])["path"]).resolve() for field in ("packet", "root"))
    path = WORK / "outputs" / f"{name}.json"
    assert not path.exists(), path
    return worker(name, CAP, "solve", packet, root, path.resolve(), 0, 0,
                  ties.resolve() if ties else "-", snapshot=path)


def select(label, name, timing, ties):
    packet = Path(case_spec(label)["packet"]["path"])
    grading.WORK, grading.OUT, grading.SHUFFLE = WORK, OUT, NULL
    with (patch.object(grading, "packet", lambda _: packet),
          patch.object(grading, "load_case", local_case)):
        stats, pool, chosen = grading.select(name, label, grading.EAGER, timing)
    raw = read(stats["solver_snapshot"]["path"]) if stats["solver_snapshot"] else {}
    tie_clauses = raw.get("initial_families", {}).get("copy_ties", {}).get("clauses", 0)
    if not ties:
        assert tie_clauses == 0
    else:
        from ct1544_worker import matches
        groups = read(ties)["nonsingleton_classes"]
        assert all(matches(entry["witness"]["plaintext"], groups) for entry in pool)
    if label == PILOT and raw:
        assert raw["initial_cnf"] == read(OUT / "STAGE0.json")["check"]["formula"]["counts"]
    receipt = None
    if chosen:
        witness = WORK / "certificates" / f"{name}-pick.json"
        write(witness, chosen["witness"])
        receipt = pin(witness)
    stats.update(pick=receipt, tie_clauses=tie_clauses, initial_cnf=raw.get("initial_cnf"),
                 evaluable=bool(raw) and stats["status"] in ELIGIBLE,
                 solver_conflicts=timing["solver_conflicts"])
    write(OUT / f"{name.upper()}_SEAL.json", stats)
    return stats


def solve_batch(configs):
    jobs = [job(label, name, ties) for label, name, ties in configs]
    timings = batch(jobs)
    return {name: select(label, name, timings[name], ties) for label, name, ties in configs}


def verify_seal(name):
    stats = read(OUT / f"{name.upper()}_SEAL.json")
    for field in ("pick", "certificate_file", "solver_snapshot"):
        if stats[field]:
            verify(stats[field])
    return stats


def evaluate(stats, spec):
    case = local_case(verify(spec["packet"])["path"])
    key = read(verify(spec.get("answer_commitment", spec.get("answer")))["path"])
    truth = replay(case.packet(), key)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    hit, wrong, correct, differences = False, False, None, None
    if stats["pick"]:
        witness = read(verify(stats["pick"])["path"])
        recovered = replay(case.packet(), witness)
        physical(case.packet(), witness, witness["plaintext"], case.names, case.moves)
        assert text_hash(witness["plaintext"]) == stats["C1_pick_sha256"]
        differences = [[b, t] for b, (x, y) in enumerate(zip(key["plaintext"], witness["plaintext"], strict=True))
                       for t, (a, c) in enumerate(zip(x, y, strict=True)) if a != c]
        assert len(differences) == sum(a != b for a, b in zip(truth, recovered, strict=True))
        correct = 1027 - len(differences)
        hit = stats["evaluable"] and correct >= MINIMUM
        wrong = correct < MINIMUM
    best = None
    pool = stats["certificate_file"]
    if pool:
        best = max((sum(a == b for a, b in zip(truth, (x for row in entry["witness"]["plaintext"] for x in row),
                                              strict=True))
                    for entry in grading.complete_lines(Path(pool["path"]))), default=None)
    return dict(stats, C1_correct=correct, best_correct=best, read=hit, wrong_pick=wrong,
                exact_messages=9 if differences is not None else None,
                planted_replay_messages=9, residual_positions=differences,
                certified_equivalent=differences is not None)


def stage2():
    validate_publication()
    checkpoint("STAGE2_START", status="RUNNING",
               published_revision=subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip())
    solve_batch([(PILOT, PILOT, None), (NULL, NULL, None)])
    pilot = evaluate(verify_seal(PILOT), case_spec(PILOT))
    null = verify_seal(NULL)
    checkpoint("STAGE2", status="PILOT_PASS" if pilot["read"] else "PILOT_STOP",
               pilot=pilot, null=null, null_silent=null["evaluable"] and null["pick"] is None)


def stage3():
    assert read(OUT / "STAGE2.json")["status"] == "PILOT_PASS"
    assert awake() + 2*CAP < start() + HARD - RESERVE
    checkpoint("STAGE3_START", status="RUNNING", pairs=PAIRS)
    for i, pair in enumerate(PAIRS, 1):
        solve_batch([(label, label, None) for label in pair])
        checkpoint(f"STAGE3_BATCH{i}", status="SEALED", sealed=[pin(OUT / f"{label.upper()}_SEAL.json") for label in pair])
    seals = [pin(OUT / f"{label.upper()}_SEAL.json") for label in PLANTS]
    checkpoint("STAGE3", status="SEALED", seals=seals, answers_opened=False)


def stage4():
    manifest = read(OUT / "STAGE3.json")
    assert manifest["status"] == "SEALED" and not manifest["answers_opened"]
    for seal in manifest["seals"]:
        verify(seal)
    sealed = {label: verify_seal(label) for label in PLANTS}
    null = verify_seal(NULL)
    checkpoint("STAGE4_START", status="VERIFIED_ALL_OUTPUT_SEALS")
    rows = {label: evaluate(seal, case_spec(label)) for label, seal in sealed.items()}
    silent = null["evaluable"] and null["pick"] is None
    wrong = sum(row["wrong_pick"] for row in rows.values()) + int(null["pick"] is not None)
    reads = sum(row["read"] for row in rows.values())
    complete = null["evaluable"] and all(row["evaluable"] for row in rows.values())
    verdict = ("GATE330-PASS" if reads >= 3 and not wrong and silent else "GATE330-FAIL") if complete else "UNGRADED"
    checkpoint("STAGE4", status=verdict, reads=reads, wrong_picks=wrong, null_silent=silent,
               plants=rows, null=null, eye_run_authorized=False,
               seed_reveal=read(WORK / "sealed/master-seed.json"),
               provenance={label: read(verify(case_spec(label)["provenance_commitment"])["path"])
                           for label in PLANTS})
