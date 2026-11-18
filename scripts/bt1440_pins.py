"""Stage 0 uses only the named synthetic practice inputs and historical receipts."""
from importlib.metadata import version
import os
from pathlib import Path
import re
import shutil
import sys

import ts1437_pins as old_tools
from cn1420_stages import validate_witness
from lr1434_score import Model, select
from sc1409_replay_io import parse, pin, read, text_hash, write

REPLAY = os.environ.get("BT1440_REPLAY")
if REPLAY and not re.fullmatch(r"[a-zA-Z0-9_-]+", REPLAY):
    raise ValueError("invalid BT1440_REPLAY name")
WORK = Path("generated/bt1440")
CANONICAL = Path("results/besttail_1440_20261119")
if REPLAY:
    WORK = WORK / "replays" / REPLAY
OUT = WORK / "receipts" if REPLAY else CANONICAL
PAST = old_tools.CANONICAL_OUT
HISTORY = "2ccce5f0a"
FREEZE_1437 = "f31350bf1"
TAGS = ("EN_a", "EN_c", "cr_en1", "cr_fi0")
PILOTS = ("EN_a", "cr_fi0")
supervisor = old_tools.supervisor
previous = old_tools.previous
CHECK = supervisor.checked
awake = supervisor.awake
PYTHON = supervisor.PYTHON
TAIL_SOURCE = Path("scripts/ts1437_tail.cpp")
OLD_LIBRARY = WORK / "stock/tail1437.dylib"
OLD_BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-dynamiclib",
             TAIL_SOURCE, "-o", OLD_LIBRARY]


def configure():
    if REPLAY and not (OUT / "START.json").exists():
        OUT.mkdir(parents=True, exist_ok=True)
        write(OUT / "START.json", dict(utc=supervisor.utc(), start_awake=awake(),
                                       free_bytes=shutil.disk_usage(WORK).free,
                                       hard_seconds=10800, worker_limit=2))
    supervisor.WORK, supervisor.OUT = WORK, OUT
    supervisor.HARD = read(OUT / "START.json")["hard_seconds"]
    supervisor.configure()


def past(name):
    revision = FREEZE_1437 if name == "FREEZE" else HISTORY
    return previous.historical(PAST / f"{name}.json", revision)


def paths(tag, protocol):
    spec = protocol["cases"][tag]
    return [CHECK(spec[field]) for field in ("solver_input", "root", "first_incumbent")]


def answer_key(case, tag):
    spec = past("STAGE0")["answer_paths"][tag]
    # These are the two pinned cross-clone evaluator paths; other answers are local.
    from nm1399_run import physical
    data = read(CHECK(spec))
    key = {name: data.get("key", data)[name] for name in ("T", "q")}
    key["plaintext"] = data["plaintext"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return key


def stage0():
    supervisor.begin(0)
    freeze, old0, old1 = (past(name) for name in ("FREEZE", "STAGE0", "STAGE1"))
    historical_prefix, old3 = past("PREFIX"), past("STAGE3")
    diagnostics, prefix_pins = old_tools.old("STAGE0"), old_tools.old("STAGE0_PINS")
    for item in freeze["source"] + freeze["scoring"]["assets"]:
        CHECK(item)
    for name in ("r2", "guard"):
        CHECK(freeze["scoring"][name])
    versions = dict(python=sys.version.split()[0], pysat=version("python-sat"),
                    numpy=version("numpy"))
    assert versions == prefix_pins["versions"] == historical_prefix["versions"]
    engine = WORK / "stock/cg1426_pool.py"
    engine.write_bytes(previous.git_blob(previous.FROZEN, previous.ENGINE_SOURCE))
    CHECK(prefix_pins["engine"], engine)
    compile(engine.read_bytes(), str(engine), "exec")
    saved_prefix = read(CHECK(historical_prefix["prefix_output"]))
    assert saved_prefix["status"] == "TEXT_LIMIT"
    files = {}
    for tag, stats in old1["existence"].items():
        files[tag] = {}
        for name, row in (("existence", stats), ("membership", stats["membership_query"])):
            files[tag][name] = {item: pin(CHECK(row[item])) for item in ("input", "log", "native")}
    build = supervisor.child("build1437", OLD_BUILD, 60)
    packet, root, _ = paths("EN_a", freeze)
    timing = supervisor.child(*supervisor.sat_job("prefix_EN_a", engine, packet, root,
                                                 1800, 8, "adaptive"))
    prefix_path = WORK / "outputs/prefix_EN_a.json"
    replay = read(prefix_path)
    assert replay["status"] == "TEXT_LIMIT"
    case = parse(packet)
    truth = answer_key(case, "EN_a")["plaintext"]
    grades = [validate_witness(case, row, truth) for row in replay["certificates"]]
    assert grades == prefix_pins["prefix"] == historical_prefix["prefix"]
    assert grades == [validate_witness(case, row, truth) for row in saved_prefix["certificates"]]

    cases = {}
    pools = previous.load_pools()
    for tag, spec in freeze["cases"].items():
        packet, _, seed = paths(tag, freeze)
        case = parse(packet)
        truth = answer_key(case, tag)["plaintext"]
        rows = pools[tag]["records"]
        assert pin(pools[tag]["path"]) == spec["pool"]
        replayed = [validate_witness(case, row, truth) for row in rows]
        scores = select(Model(case), rows, freeze["scoring"]["thresholds"])[1]
        leader = min(range(len(scores)), key=lambda i: (-scores[i]["S"], i))
        assert leader == old0["cases"][tag]["leader"]
        assert rows[leader]["witness"] == read(seed)["witness"]
        assert replayed[leader] == diagnostics["cases"][tag]["start"]
        assert scores[leader]["S"] == diagnostics["cases"][tag]["start_R2"]
        cases[tag] = dict(leader=leader, pool=len(rows), start=replayed[leader],
                          start_R2=scores[leader]["S"])
        if tag in PILOTS:
            diff = previous.differences(rows[leader]["witness"]["plaintext"], truth)
            assert diff == diagnostics["cases"][tag]["differences"] == old0["cases"][tag]["differences"]
            cases[tag]["differences"] = diff

    old_run = past("STAGE2")["runs"]["tail_cr_fi0"]
    repair = read(CHECK(old_run["output"]))["witness"]
    case = parse(paths("cr_fi0", freeze)[0])
    grade = validate_witness(case, dict(witness=repair, text_sha256=text_hash(repair["plaintext"])),
                             answer_key(case, "cr_fi0")["plaintext"])
    repair_R2 = Model(case).score(repair["plaintext"])
    assert grade["correct"] == old3["panel"]["cr_fi0"]["final_correct"] == 1012
    assert repair_R2 == old3["panel"]["cr_fi0"]["final_R2"]
    null_pool = read(CHECK(freeze["null"]["pool"]))
    assert null_pool["status"] == "UNSAT" and not null_pool["certificates"]
    supervisor.checkpoint("STAGE0", status="PASS", cases=cases, prefix=grades,
                          replayed=sum(c["pool"] for c in cases.values()),
                          old_engine=pin(engine), old_build=build, old_library=pin(OLD_LIBRARY),
                          prefix_output=pin(prefix_path), prefix_timing=timing,
                          step1437_stage1_artifacts=files, fi0_repair=grade | {"R2": repair_R2},
                          null_pool=freeze["null"]["pool"])


if __name__ == "__main__":
    configure()
    try:
        stage0()
    except Exception as error:
        supervisor.checkpoint("STAGE0_ERROR", status="FAIL", error=repr(error))
        raise
