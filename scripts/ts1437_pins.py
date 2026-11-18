"""Check the saved CERTREPAIR synthetic inputs and rebuild the prefix replay."""
from datetime import datetime, timezone
from importlib.metadata import version
import os
from pathlib import Path
import shutil
import sys

import lr1434_run as previous
from sc1409_replay_io import parse, pin, read, write

supervisor = previous.supervisor
REPLAY = os.environ.get("TS1437_REPLAY") == "1"
WORK = Path("generated/ts1437") / ("replay" if REPLAY else "")
CANONICAL_OUT = Path("results/tailsolve_1437_20261118")
OUT = WORK / "receipts" if REPLAY else CANONICAL_OUT
PAST = previous.OUT
REVISION = "fc0371719"
HARD = 12600
GIB = 1 << 30
PREFIX = WORK / "stock/cg1426_pool.py"
NEED, CHECK = supervisor.need, supervisor.checked

supervisor.WORK, supervisor.OUT, supervisor.HARD = WORK, OUT, HARD


def configure():
    start = OUT / "START.json"
    if not start.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        OUT.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc)
        first = now if REPLAY else datetime.fromisoformat("2026-11-18T21:51:34+00:00")
        write(start, dict(utc=first.isoformat(), first_awake_sample_utc=now.isoformat(),
                          start_awake=supervisor.awake() - (now - first).total_seconds(),
                          available_initial_df=None if REPLAY else "110 GiB",
                          free_bytes=shutil.disk_usage(WORK).free,
                          hard_seconds=HARD, disk_floor_bytes=6*GIB, worker_limit=2,
                          watchdog_rss_bytes=4*GIB))
    supervisor.configure()


def old(name):
    return previous.historical(PAST / f"{name}.json", REVISION)


def truth_key(case, spec):
    from nm1399_run import physical

    reference = spec["answer"]
    source = Path(reference["path"])
    if source.is_absolute():
        local = Path("generated/cr1413/answers") / source.name
        if local.is_file():
            source = local
    raw = read(CHECK(reference, source))
    key = {field: raw.get("key", raw)[field] for field in ("q", "T")}
    key["plaintext"] = raw["plaintext"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert previous.answer(case, spec) == key["plaintext"]
    return key


def stage0(resume_prefix=False):
    from cn1420_stages import validate_witness
    from lr1434_score import RULES, Model, select

    supervisor.begin(0)
    pinned = old("STAGE0")
    expected_pins = old("STAGE0_PINS")
    prior = previous.checked_prior()
    versions = dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))
    NEED(versions == prior["versions"], f"historical runtime differs: {versions}")
    PREFIX.write_bytes(previous.git_blob(previous.FROZEN, previous.ENGINE_SOURCE))
    CHECK(expected_pins["engine"], PREFIX)
    compile(PREFIX.read_bytes(), str(PREFIX), "exec")
    pools = previous.load_pools()
    spec = prior["cases"]["EN_a"]
    packet, root = CHECK(spec["solver_input"]), CHECK(spec["root"])
    prefix = WORK / "outputs/prefix_EN_a.json"
    if resume_prefix:
        completed = read(OUT / "PREFIX.json")
        CHECK(completed["prefix_output"], prefix)
        timing = completed["timing"]
        NEED(completed["status"] == "PASS" and timing["reaped"] and
             timing["returncode"] == 0 and timing["watchdog"] is None, "prefix replay was incomplete")
    else:
        timing = supervisor.child(*supervisor.sat_job("prefix_EN_a", PREFIX, packet, root,
                                                       1800, 8, "adaptive"))
    replay = read(prefix)
    NEED(replay["status"] == "TEXT_LIMIT", "prefix replay did not reach eight")
    case = parse(packet)
    truth = previous.answer(case, spec)
    grades = [validate_witness(case, row, truth) for row in replay["certificates"]]
    NEED(grades == expected_pins["prefix"], "prefix certificate hashes or grades differ")
    NEED([r["text_sha256"] for r in grades] ==
         [r["text_sha256"] for r in pools["EN_a"]["records"][:8]], "prefix differs from pool")
    supervisor.checkpoint("PREFIX", status="PASS", engine=pin(PREFIX), versions=versions,
                          prefix=grades, prefix_output=pin(prefix), timing=timing)
    cases = {}
    for tag, pool in pools.items():
        spec = prior["cases"][tag]
        case = parse(CHECK(spec["solver_input"]))
        truth = truth_key(case, spec)["plaintext"]
        records = pool["records"]
        grades = [validate_witness(case, row, truth) for row in records]
        model = Model(case)
        choices, scores = select(model, records, prior["scoring"]["thresholds"])
        leader = min(range(len(scores)), key=lambda i: (-scores[i]["S"], i))
        historical = pinned["cases"][tag]
        seed = CHECK(historical["seed"])
        NEED(read(seed)["witness"] == records[leader]["witness"], f"{tag}: seed differs")
        fields = dict(start=grades[leader], start_R2=scores[leader]["S"], leader=leader,
                      decisions={name: None if choices[name] is None else grades[choices[name]]["correct"]
                                 for name in RULES}, pool=len(records),
                      saved_pool=pin(pool["path"]), seed=pin(seed))
        if "differences" in historical:
            plant_score = model.score(truth)
            fields.update(differences=previous.differences(records[leader]["witness"]["plaintext"], truth),
                          planted_R2=plant_score, planted_minus_start_R2=plant_score - scores[leader]["S"])
        NEED(all(value == historical[key] for key, value in fields.items() if key != "leader"),
             f"{tag}: historical Stage 0 error map differs")
        cases[tag] = fields

    null_row = old("STAGE2")["runs"]["pool_null"]
    NEED(null_row["timing"]["reaped"] and null_row["timing"]["watchdog"] is None,
         "saved null did not exit cleanly")
    null_pool = read(CHECK(null_row["output"]))
    NEED(null_pool["status"] == "UNSAT" and not null_pool["certificates"], "saved null differs")
    supervisor.checkpoint("STAGE0", status="PASS", cases=cases, replayed=sum(
        item["pool"] for item in cases.values()), prefix=pin(OUT / "PREFIX.json"),
        null=dict(status=null_pool["status"], count=0, pool=null_row["output"]),
        answer_paths={tag: prior["cases"][tag]["answer"] for tag in cases})


if __name__ == "__main__":
    configure()
    try:
        stage0(sys.argv[1:] == ["--resume-prefix"])
    except Exception as error:
        supervisor.checkpoint("STAGE0_ERROR", status="FAIL", error=repr(error))
        raise
