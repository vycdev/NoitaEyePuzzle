"""Run the published 1458 root refuter without the supplied reader coordinates."""
from pathlib import Path

import lf1458_refute as refuter
from lf1458_build import prop_adapter
from lb1394_common import PREFIXES
from sc1409_replay_io import Case
from sg1470_common import (
    INPUTS, LF, OUT, PLANTS, ROOT, WORK, awake, checked, checkpoint, committed,
    ensure, load, pin, remaining, setup,
)
from sg1470_gate import REPORT, child, compile_cpp
from sg1470_packets import SEAL


def build():
    published = load(LF / "STAGE0.json")["adapters"]["builds"][0]["source"]
    vote = load(ROOT / "results/readvote_1454_20261119/PROTOCOL.json")
    source_spec = next(row for row in vote["pins"] if row["path"] == "generated/rv1454/readvote.cpp")
    source = checked(source_spec)
    target = WORK / "build" / "prop1458.cpp"
    target.write_text(prop_adapter(source.read_text()))
    checked({**published, "path": str(target)})
    binary = target.with_suffix("")
    built = compile_cpp(target, binary, "prop1458")
    refuter.PROP = binary
    return built


def known_only(label):
    raw = load(INPUTS / f"{label}.json")
    known = [row[:n] for row, n in zip(raw["crib"], PREFIXES, strict=True)]
    cipher = [row[:n] for row, n in zip(raw["ciphertext"], PREFIXES, strict=True)]
    ensure(sum(map(len, known)) == 449 and all(x is not None for row in known for x in row),
           "Incorrect known-only framing")
    # Reader coordinates are assigned only while enumerating the published menu.
    return Case(29, 27, {}, {0: list(range(29))}, cipher, known, raw["lm"], raw["source_model"])


def run():
    ensure(REPORT.is_file(), "Grade the gate before refuting")
    ensure(remaining() >= 1800, "Less than 30 minutes remain for the refuter")
    ensure(not (OUT / "STAGE3_START.json").exists(), "Preserve existing Stage 3")
    committed(REPORT, "origin/main")
    checkpoint("STAGE3_START", status="LAYOUTS_WITHHELD")
    builds = build()
    original_finish = refuter.finish
    refuter.guard.child = child
    refuter.finish = lambda timing, path: (
        {"status": "CAPPED"} if timing["watchdog"] == "RSS_4_GiB" else original_finish(timing, path))
    layouts = load(LF / "FAMILY.json")["29"]
    evidence, selections = {}, {}
    for label in PLANTS:
        started = awake()
        directory = WORK / "refuter" / label
        directory.mkdir(parents=True)
        case = known_only(label)
        prefix = directory / "prefix.txt"
        refuter.prop_packet(case, prefix)
        rows = [refuter.one_layout(case, prefix, layout, directory / layout["id"]) for layout in layouts]
        survivors = [row["id"] for row in rows if refuter.retain(row["status"])]
        evidence[label] = dict(prefix=pin(prefix), rows=rows, survivors=survivors, awake_seconds=awake()-started)
        selections[label] = survivors
        checkpoint(f"REFUTE_{label.upper()}", **evidence[label])
    truth = load(SEAL)["cases"]
    results = {}
    for label, survivors in selections.items():
        actual = truth[label]["layout"]
        results[label] = dict(survivors=survivors, true_layout=actual, true_retained=actual in survivors,
                              unique_true_layout=survivors == [actual])
    ensure(all(row["true_retained"] for row in results.values()), "Refuter rejected a legal planted layout")
    checkpoint("STAGE3", status="COMPLETE", candidates=len(layouts), build=builds, cases=results,
               all_true_unique=all(row["unique_true_layout"] for row in results.values()))


if __name__ == "__main__":
    setup()
    run()
