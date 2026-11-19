"""Verify the two frozen synthetic practice runs and the saved certificate pools."""
from pathlib import Path
from importlib.metadata import version
import os
import re
import shutil

import bt1440_pins as best
from cn1420_stages import validate_witness
from lr1434_score import Model, select
from sc1409_replay_io import parse, pin, read, write

REPLAY = os.environ.get("TO1442_REPLAY")
if REPLAY is not None and not re.fullmatch(r"[a-zA-Z0-9_-]+", REPLAY):
    raise ValueError("invalid TO1442_REPLAY name")
WORK = Path("generated/to1442") / ("replays" if REPLAY else "")
if REPLAY:
    WORK /= REPLAY
CANONICAL = Path("results/tailopt_1442_20261119")
OUT = WORK / "receipts" if REPLAY else CANONICAL
PYTHON = best.PYTHON
CHECK = best.CHECK
supervisor = best.supervisor
awake = supervisor.awake
TAGS = best.TAGS
PILOTS = best.PILOTS
PILOT_SCORES = {"EN_a": -2.0685361940111746, "cr_fi0": -2.3722010329026055}


def configure():
    supervisor.WORK, supervisor.OUT, supervisor.HARD = WORK, OUT, 10800
    if REPLAY and not (OUT / "START.json").exists():
        OUT.mkdir(parents=True, exist_ok=True)
        write(OUT / "START.json", dict(utc=supervisor.utc(), start_awake=awake(),
                                     free_bytes=shutil.disk_usage(WORK).free, hard_seconds=10800,
                                     disk_floor_bytes=6 << 30, worker_limit=2,
                                     watchdog_rss_bytes=4 << 30))
    assert (OUT / "START.json").exists(), "record the UTC/disk start before configuring"
    supervisor.configure()


def historical(directory, name, revision):
    return best.previous.historical(directory / f"{name}.json", revision)


def stage0():
    supervisor.begin(0)
    old = {name: historical(best.CANONICAL, name, revision) for name, revision in (
        ("FREEZE", "85e762092"), ("STAGE0", "85e762092"), ("STAGE1", "85e762092"),
        ("PILOT", "11c8591a3"), ("PILOT_SEAL", "11c8591a3"))}
    legacy = {name: best.past(name) for name in ("FREEZE", "STAGE0", "STAGE1", "PREFIX", "STAGE2", "STAGE3")}
    protocol = old["FREEZE"]
    assert protocol["cases"] == legacy["FREEZE"]["cases"]
    assert protocol["scoring"] == legacy["FREEZE"]["scoring"]
    for spec in (protocol, legacy["FREEZE"]):
        for item in spec["source"] + spec["scoring"]["assets"]:
            CHECK(item)
        for name in ("r2", "guard"):
            CHECK(spec["scoring"][name])
        for name in ("stage0", "stage1"):
            CHECK(spec[name])
    for item in protocol["historical"]:
        CHECK(item)

    clause = read("results/clauseguide_1426_20261118/FREEZE.json")
    for item in clause["sources"]:
        CHECK(item)
    assert clause["engine"]["layout"] == "adaptive"
    assert protocol["scoring"]["floor"] == -2.46
    assert protocol["scoring"]["required"] == 1007
    old0 = old["STAGE0"]
    for name in ("prefix_output", "old_engine", "null_pool"):
        CHECK(old0[name])
    for run in old["PILOT_SEAL"]["runs"].values():
        CHECK(run["output"])

    rows = {}
    for tag in TAGS:
        packet, root, seed = best.paths(tag, protocol)
        case, saved = parse(packet), read(seed)["witness"]
        assert (case.n, case.a, len(case.crib), sum(map(len, case.crib))) == (29, 27, 9, 1027)
        assert sum(x is not None for line in case.crib for x in line) == 385
        assert read(root)["status"] == "ROOT_COMPLETE"
        answer = best.answer_key(case, tag)["plaintext"]
        pool = read(CHECK(protocol["cases"][tag]["pool"]))["certificates"]
        grades = [validate_witness(case, row, answer) for row in pool]
        model = Model(case)
        choices, scores = select(model, pool, protocol["scoring"]["thresholds"])
        leader = min(range(len(scores)), key=lambda i: (-scores[i]["S"], i))
        ref, baseline = old0["cases"][tag], legacy["STAGE0"]["cases"][tag]
        assert leader == ref["leader"] == baseline["leader"]
        assert pool[leader]["witness"] == saved
        assert grades[leader] == ref["start"] == baseline["start"]
        assert scores[leader]["S"] == ref["start_R2"] == baseline["start_R2"]
        rows[tag] = dict(leader=leader, start=grades[leader], start_R2=scores[leader]["S"],
                         pool=len(pool), C1=None if choices["C1"] is None else grades[choices["C1"]]["correct"])
        if tag in PILOTS:
            score = model.score(answer)
            assert score == baseline["planted_R2"] == old["STAGE1"]["legacy"]["member"][tag]["planted_R2"]
            assert score == PILOT_SCORES[tag]
            assert old["PILOT"]["runs"][f"pilot_{tag}_whole"]["planted_R2"] == score
            rows[tag]["planted_R2"] = score

    tag = "cr_fi0"
    case = parse(best.paths(tag, protocol)[0])
    prior_run = read(CHECK(legacy["STAGE2"]["runs"]["tail_cr_fi0"]["output"]))
    repair = prior_run["witness"]
    grade = validate_witness(case, {"witness": repair, "text_sha256": old0["fi0_repair"]["text_sha256"]},
                             best.answer_key(case, tag)["plaintext"])
    assert grade["correct"] == legacy["STAGE3"]["panel"][tag]["final_correct"] == 1012
    assert grade | {"R2": Model(case).score(repair["plaintext"])} == old0["fi0_repair"]
    null = read(CHECK(protocol["null_pool"]))
    assert protocol["null_pool"] == legacy["FREEZE"]["null"]["pool"]
    assert null["status"] == "UNSAT" and not null["certificates"]
    return supervisor.checkpoint(
        "STAGE0", status="PASS", cases=rows, replayed=sum(r["pool"] for r in rows.values()),
        pins=[pin(directory / f"{name}.json") for directory, records in
              ((best.CANONICAL, old), (best.PAST, legacy)) for name in records],
        fi0_repair=old0["fi0_repair"], null_pool=protocol["null_pool"],
        versions={name: version(name) for name in ("ortools", "python-sat", "numpy")})


if __name__ == "__main__":
    configure()
    try:
        stage0()
    except Exception as error:
        supervisor.checkpoint("STAGE0_ERROR", status="FAIL", error=repr(error))
        raise
