"""Verify only the pinned synthetic puzzle inputs for the compact tail experiment."""
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import shutil

from sc1409_replay_io import parse, pin, read, text_hash, write
from to1442_model import weights
from to1442_pins import (
    CANONICAL as OLD, CHECK, PILOTS, PYTHON, TAGS, awake, best, historical, supervisor,
)
from to1442_search import anchor, collect_span, record
from lr1434_score import Model, select
from cn1420_stages import validate_witness

CANONICAL = Path("results/tailenc_1444_20261119")
WORK = Path("generated/te1444")
REPLAY = os.environ.get("TE1444_REPLAY")
if REPLAY:
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", REPLAY):
        raise ValueError("invalid replay name")
    WORK = WORK / "replays" / REPLAY
OUT = WORK / "receipts" if REPLAY else CANONICAL
FREEZE = "7594d3e20b39e8b293103c2c0babab98fcdd44cc"
REPORT = "044ab8035a9dde67b518b76f36d97c787da754c3"
PILOT_OBJECTIVES = {"EN_a": (-200533, None), "cr_fi0": (-180779, -70561)}
PILOT_R2 = {"EN_a": -2.0685361940111746, "cr_fi0": -2.3722010329026055}
WIDTHS = ("whole", "32")


def configure():
    supervisor.WORK, supervisor.OUT, supervisor.HARD = WORK, OUT, 10800
    start = OUT / "START.json"
    if REPLAY and not start.is_file():
        OUT.mkdir(parents=True, exist_ok=True)
        write(start, dict(utc=supervisor.utc(), start_awake=awake(), hard_seconds=10800,
                          free_bytes=shutil.disk_usage(WORK).free, worker_limit=2,
                          disk_floor_bytes=6 << 30, watchdog_rss_bytes=4 << 30))
    assert start.is_file()
    supervisor.configure()


def item(tag, protocol):
    packet, _, seed = best.paths(tag, protocol)
    return packet, seed


def score_tail(scores, line, start):
    return sum(scores[x][y] for x, y in zip(line[start-1:-1], line[start:], strict=True))


def exterior(text, message, start):
    return [line if i != message else line[:start] for i, line in enumerate(text)]


def stage0():
    supervisor.begin(0)
    original = {name: historical(OLD, name, FREEZE)
                for name in ("FREEZE", "STAGE0", "STAGE1", "MODEL_SIZES")}
    reported = {name: historical(OLD, name, REPORT)
                for name in ("PILOT", "PILOT_SEAL", "STAGE2", "STAGE3")}
    report = Path("notes/TAILOPT_20261119.md")
    assert best.previous.git_blob(REPORT, report) == report.read_bytes()
    protocol = original["FREEZE"]
    legacy = best.past("FREEZE")
    assert protocol["cases"] == legacy["cases"] and protocol["scoring"] == legacy["scoring"]
    for spec in protocol["sources"] + protocol["receipts"] + protocol["dependencies"]:
        CHECK(spec)
    for spec in [protocol["root"], protocol["root_source"], *protocol["scoring"]["assets"],
                 protocol["scoring"]["guard"], protocol["scoring"]["r2"], protocol["null_pool"]]:
        CHECK(spec)
    assert protocol["scoring"]["floor"] == -2.46 and protocol["scoring"]["required"] == 1007
    assert reported["STAGE2"]["null"] == protocol["null_pool"] == legacy["null"]["pool"]

    starts = {}
    for tag in TAGS:
        packet, seed = item(tag, protocol)
        case, leader = parse(packet), read(seed)["witness"]
        truth = best.answer_key(case, tag)["plaintext"]
        assert (case.n, case.a, len(case.crib), sum(map(len, case.crib))) == (29, 27, 9, 1027)
        assert sum(x is not None for line in case.crib for x in line) == 385
        pool = read(CHECK(protocol["cases"][tag]["pool"]))["certificates"]
        graded = [validate_witness(case, cert, truth) for cert in pool]
        model = Model(case)
        choices, scores = select(model, pool, protocol["scoring"]["thresholds"])
        index = min(range(len(pool)), key=lambda i: (-scores[i]["S"], i))
        ref = original["STAGE0"]["cases"][tag]
        assert (index, graded[index], scores[index]["S"]) == (ref["leader"], ref["start"], ref["start_R2"])
        assert pool[index]["witness"] == leader
        c1 = choices["C1"]
        starts[tag] = dict(leader=index, start=graded[index], start_R2=scores[index]["S"],
                           C1=None if c1 is None else graded[c1]["correct"], pool=len(pool))
        if tag in PILOTS:
            assert model.score(truth) == PILOT_R2[tag] == ref["planted_R2"]
            starts[tag]["planted_R2"] = model.score(truth)
            for i, width in enumerate(WIDTHS):
                start = anchor(case, leader, 7, width)
                compatible = exterior(truth, 7, start) == exterior(leader["plaintext"], 7, start)
                actual = score_tail(weights(case, "TAILOPT"), truth[7], start) if compatible else None
                name = f"pilot_{tag}_{width}"
                prior = reported["PILOT"]["runs"][name]
                assert actual == PILOT_OBJECTIVES[tag][i] == prior["planted_objective"]
                assert prior["planted"]["compatible"] == compatible
                starts[tag].setdefault("planted_objectives", {})[width] = actual

    tag = "cr_fi0"
    packet, seed = item(tag, protocol)
    case, leader = parse(packet), read(seed)["witness"]
    fi_truth = best.answer_key(case, tag)["plaintext"]
    saved = best.past("STAGE2")["runs"]["tail_cr_fi0"]
    repair = read(CHECK(saved["output"]))["witness"]
    grade = validate_witness(case, record(case, repair), fi_truth)
    assert grade["correct"] == 1012 and grade["reencrypted"] == 9
    assert grade | {"R2": Model(case).score(repair["plaintext"])} == original["STAGE0"]["fi0_repair"]
    audit = []
    groups = []

    def returns(entry, expected_leader, mode, name):
        timed = entry["timing"]
        path = CHECK(entry["output"])
        span = collect_span(path, timed["cap_seconds"], timed["watchdog"])
        message, start = span["message"] - 1, span["start"]
        outside = exterior(expected_leader["plaintext"], message, start)
        assert span["outside_SHA256"] == text_hash(outside)
        scores = weights(case, mode)
        for cert in span["candidates"]:
            validate_witness(case, cert)
            text = cert["witness"]["plaintext"]
            assert exterior(text, message, start) == outside and text[message][start:] == cert["tail"]
            assert score_tail(scores, text[message], start) == cert["objective"]
        if span["candidates"]:
            groups.append(dict(leader=expected_leader, message=message, start=start, mode=mode,
                               candidates=span["candidates"], name=name))
        audit.append(dict(name=name, output=entry["output"], candidates=len(span["candidates"]),
                          best_objective=max((c["objective"] for c in span["candidates"]), default=None)))

    for width, objective in zip(WIDTHS, (-283955, -195259), strict=True):
        name = f"pilot_{tag}_{width}"
        returns(reported["PILOT_SEAL"]["runs"][name], leader, "TAILOPT", name)
        assert audit[-1]["best_objective"] == objective
    for mode in ("TAILOPT", "SHUFFLED"):
        run = reported["STAGE2"]["runs"][f"{mode.lower()}_{tag}"]
        for entry in run["spans"]:
            name = entry["timing"]["tag"]
            old_seed = Path("generated/to1442/inputs") / f"{name}.json"
            returns(entry, read(old_seed)["witness"], mode, name)
    group_file = WORK / "inputs" / "fi0_members.json"
    write(group_file, groups)
    null = read(CHECK(protocol["null_pool"]))
    assert null["status"] == "UNSAT" and not null["certificates"]
    null_choices, _ = select(Model(case), null["certificates"], protocol["scoring"]["thresholds"])
    assert null_choices["C1"] is None
    return supervisor.checkpoint(
        "STAGE0", status="PASS", historical=dict(freeze=FREEZE, report=REPORT, report_file=pin(report),
                                                 receipts=[pin(OLD / f"{name}.json")
                                                           for name in (*original, *reported)]),
        cases=starts, replayed=sum(c["pool"] for c in starts.values()), fi0_repair=grade,
        fi0_returns=audit, fi0_members=pin(group_file), null_pool=protocol["null_pool"],
        weights_sha256={tag: {mode: sha256(json.dumps(weights(parse(item(tag, protocol)[0]), mode))
                                                     .encode()).hexdigest()
                              for mode in ("TAILOPT", "SHUFFLED")} for tag in PILOTS})


if __name__ == "__main__":
    configure()
    try:
        stage0()
    except Exception as error:
        supervisor.checkpoint("STAGE0_ERROR", status="FAIL", error=repr(error))
        raise
