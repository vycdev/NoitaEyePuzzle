"""Use the 1502 sampler and seals with the step 1503 frozen puzzle selector."""
from pathlib import Path
import shutil
import sys

import ag1502_fresh as earlier
from ag1502_common import CAP, pool_for
from hy1497_run import publish, published, search_set
from pin1503_common import (
    ENTRY_MIN, OUT, PIN_CAP, WORK, checkpoint, pin, read, remaining, setup, stage, verify,
    verify_freeze, write,
)
from pin1503_run import grade_panel, select_panel
from pf1474_archives import json_hash


def admission():
    frozen = verify_freeze()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    return frozen


def configure_sampler():
    earlier.OUT, earlier.WORK = OUT, WORK
    earlier.PLAN = OUT / "FRESH_PLAN.json"
    earlier.PACKETS = OUT / "FRESH_PACKETS.json"
    earlier.VAULT = WORK / "answers" / "fresh_seeds.json"
    earlier.SOLVER = (WORK / "fresh_solver").resolve()
    earlier.BOOK_INPUT = WORK / "fresh_candidates.json"
    earlier.ENTRY_MIN = ENTRY_MIN
    earlier.admission, earlier.stage, earlier.checkpoint, earlier.remaining = admission, stage, checkpoint, remaining


def solve():
    frozen = admission()
    published(earlier.PACKETS)
    if read(OUT / "FRESH_ENTRY.json")["handoff"]:
        return earlier.handoff("less than 135 awake minutes at fresh-stage entry")
    # Up to five hybrid waves and two pinned waves when the shuffle has
    # empty pools. A fifth pinned input can require one additional wave.
    stage("FRESH_RUN_START", 5 * CAP + 2 * PIN_CAP + 180)
    assert earlier.VAULT.stat().st_mode & 0o777 == 0
    try:
        with earlier.VAULT.open("rb"):
            raise RuntimeError("Evaluator vault is readable")
    except PermissionError:
        pass
    packets = read(earlier.PACKETS)["cases"]
    entries = earlier.root_and_export(frozen, packets)
    source, = (item for item in frozen["scripts"] if Path(item["path"]).name == "pin1503_engine.py")
    pinned_engine = earlier.SOLVER / "scripts" / "pin1503_engine.py"
    shutil.copyfile(source["path"], pinned_engine)
    verify(dict(source, path=str(pinned_engine)))
    settings = [(f"{tag}_{arm}", tag, arm, CAP) for tag in entries for arm in ("H59", "H14")]
    seals = search_set("fresh", entries, settings, solver_dir=earlier.SOLVER)
    paired = {tag: {arm: seals[f"{tag}_{arm}"] for arm in ("H59", "H14")} for tag in entries}
    select_panel(entries, paired, frozen["rule"], "fresh", solver_dir=earlier.SOLVER)
    publish([OUT / f"{name}.json" for name in ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_SEAL", "FRESH_PICKS")],
            "Seal fresh Noita puzzle pools and pinned decisions")


def grade():
    admission()
    for path in (earlier.PACKETS, OUT / "FRESH_SEAL.json", OUT / "FRESH_PICKS.json"):
        published(path)
    stage("FRESH_GRADE_START", 155)
    earlier.VAULT.chmod(0o600)
    seeds = read(earlier.VAULT)
    packets, truth = earlier.generate(read(earlier.PLAN), seeds)
    sealed = read(earlier.PACKETS)
    assert packets == sealed["cases"] and json_hash(truth) == sealed["answer_sha256"]
    entries = read(OUT / "FRESH_ROOTS.json")["cases"]
    seals = read(OUT / "FRESH_SEAL.json")["cases"]
    picks = read(OUT / "FRESH_PICKS.json")
    views = {}
    for label, entry in entries.items():
        template, arms, stats = pool_for(entry["clause"],
                                        {arm: seals[f"{label}_{arm}"] for arm in ("H59", "H14")})
        pins = read(verify(picks["resolves"][label]["pins"])["path"])
        views[label] = template, arms, stats, pins
    labels = truth["labels"]
    answers = {tag: truth["keys"][labels[tag]] for tag in entries if labels[tag] != earlier.NULL}
    null, = (tag for tag, label in labels.items() if label == earlier.NULL)
    write(OUT / "FRESH_REVEAL.json", dict(seeds=seeds, labels=labels, offsets=truth["offsets"],
                                         null_attempts=truth["null_attempts"], seal=pin(earlier.PACKETS)))
    return grade_panel(views, picks["resolves"], picks["cases"], answers, null, "STAGE2")


if __name__ == "__main__":
    setup()
    configure_sampler()
    action, = sys.argv[1:]
    try:
        {"begin": earlier.begin, "prepare": earlier.prepare, "seal": earlier.seal,
         "solve": solve, "grade": grade}[action]()
    except Exception as error:
        checkpoint("FRESH_" + action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
