"""Run qualified partial controls, or freeze a justified replacement handoff."""
from pathlib import Path
import sys

from nm1399_run import read_jsonl
import mb1405_run as task
import sf1397_run

HOURS_48 = 48 * 60 * 60
FLOOR = -2.46


def partial(tag, deadline):
    frozen = task.read(task.RECEIPTS / "FREEZE.json")
    for pin in frozen["tables"].values():
        task.verify(pin)
    packet_pin = frozen["packets"][tag]
    task.verify(packet_pin)
    packet = task.read(packet_pin["path"])
    truth = None
    if tag != "null75":
        truth_pin = frozen["packets"][f"{tag[:2]}_answer"]
        task.verify(truth_pin)
        truth = task.read(truth_pin["path"])
    sf1397_run.BULK = task.WORK.resolve()
    inp = sf1397_run.serialize(packet, tag, 1800, frozen["tables"])
    path, result, timing = task.native(tag, task.BIN, inp, 1800, deadline, "transport")
    witnesses = task.grade(path, result, packet, truth)
    meta = read_jsonl(task.suffix(path, ".certificates.jsonl"))
    for witness, item in zip(witnesses, read_jsonl(task.suffix(path, ".texts.jsonl")), strict=True):
        text = item["witness"]["plaintext"]
        lang = packet["language"]
        assert abs(sf1397_run.score(text, packet, frozen["tables"][f"lm_{lang}.bin"], 4)
                   - witness["frozen_4gram"]) < 1e-10
        assert abs(sf1397_run.score(text, packet, frozen["tables"][f"S_{lang}.bin"], 5)
                   - witness["frozen_5gram"]) < 1e-10
    readable = sum(row["old4"] >= FLOOR for row in meta)
    best = max((row for row in witnesses if row["correct"] is not None),
               key=lambda row: row["correct"], default=None)
    return task.checkpoint(f"GRADE_{tag}", tag=tag, status=result["status"], cap_seconds=1800,
                           known=sum(x is not None for row in packet["crib"] for x in row),
                           certificates=result["certified_completions"], independent=len(witnesses),
                           readable=readable, floor=FLOOR, best=best, nodes=result["nodes"],
                           depth=result["maximum_depth"], beam_pruned=result["beam_pruned"],
                           timing=timing, seal=task.pin(path.with_suffix(".seal")))


def assess_handoff(stage4):
    """Use paired caps to measure late progress in the first zero rung."""
    en = stage4["ladder"]["en"]
    fi = stage4["ladder"]["fi"]
    superseded = any(row["certificates"] and len(row["moves"]) == 9 for row in en)
    comparisons = {}
    for lang, rows in (("en", en), ("fi", fi)):
        for short, long in zip(rows, rows[1:]):
            if short["certificates"] or long["certificates"] or long["cap_seconds"] != 1800:
                continue
            if short["moves"] != long["moves"] or short["names"] != long["names"]:
                continue
            d0, d1 = (row["transport"]["deepest_planted_expansion"] for row in (short, long))
            seconds = long["seconds"] - short["seconds"]
            rate = (long["nodes"] - short["nodes"]) / seconds
            comparisons[lang] = dict(short=short["tag"], long=long["tag"], short_depth=d0,
                                     long_depth=d1, late_nodes_per_second=rate,
                                     expected_nodes=max(0, round(rate * HOURS_48)),
                                     beam_pruned=long["beam_pruned"])
            # A long run can only be supported by continuing progress on the
            # planted path, with a live frontier that retained alternatives.
            better = superseded or (lang == "en" and d1 > 19)
            if d1 > d0 and rate > 0 and long["beam_pruned"] == 0 and better:
                count = len(long["moves"])
                tag = f"{lang}100_{count}moves_48h"
                inp = task.duplicate(long["input"]["path"], tag, HOURS_48, tracker="-")
                binary = task.verify(task.read(task.OUT / "BUILD.json")["binary"])
                task.checkpoint("HANDOFF", status="FROZEN", language=lang,
                                supplied_names=long["names"], supplied_moves=long["moves"],
                                model="L1249", cards=83, known=1027, workers=1,
                                input=task.pin(inp), binary=binary, command=[str(task.BIN), str(inp),
                                f"{task.WORK}/outputs/{tag}.json", "transport"], seconds=HOURS_48,
                                measured=comparisons[lang], old_english_handoff_superseded=superseded,
                                launched=False)
                return superseded, comparisons, tag
    return superseded, comparisons, None


def stage5():
    deadline = task.begin(5)
    pilot = task.read(task.OUT / "STAGE3.json")
    if pilot["status"] != "QUALIFIED":
        task.checkpoint("STAGE5", status="INELIGIBLE", reason="English pilot did not qualify for descent.",
                        old_english_handoff_superseded=False)
        return
    ladder = task.read(task.OUT / "STAGE4.json")
    if ladder["partial_qualified"]:
        results, blocked = {}, {}
        for tag in ("en75", "fi75", "null75"):
            try:
                results[tag] = partial(tag, deadline)
            except TimeoutError as error:
                blocked[tag] = str(error)
        task.checkpoint("STAGE5", status="TIME_LIMIT" if blocked else "COMPLETE",
                        results=results, blocked=blocked, old_english_handoff_superseded=True)
    else:
        superseded, comparisons, handoff = assess_handoff(ladder)
        task.checkpoint("STAGE5", status="FROZEN_HANDOFF" if handoff else "NO_SUPPORTED_HANDOFF",
                        reason="No nothing-supplied full-text certificate.",
                        old_english_handoff_superseded=superseded, failing_rungs=comparisons,
                        replacement_handoff=handoff)


def close():
    sources = task.read(task.OUT / "PINS.json")["files"]
    for item in sources:
        task.verify(item)
    build = task.read(task.OUT / "BUILD.json")
    for item in [build["binary"], *build["sources"]]:
        task.verify(item)
    trace = task.read(task.OUT / "TRACE.json")["languages"]
    forks = {}
    for lang in task.LANGUAGES:
        info = trace[lang]
        _, truth = task.packet_for(lang, 100)
        parent, off = (info[field] for field in ("parent", "first_off_path"))
        letter, cell = parent["letter"], parent["cell"]
        planted = (truth["key"]["T"][letter][cell] + 1) % 83
        assert planted != parent["selected_arc"]
        runs = {}
        for cap in (600, 1800):
            tag = f"{lang}100_{9 if lang == 'en' else 3}moves_{cap}"
            historical = task.seal(tag)
            records = read_jsonl(Path(historical["files"][2]["path"]))
            minimum_after = min(row["depth"] for row in records[off["node"]:])
            assert minimum_after > off["depth"]
            assert historical["native"]["nodes"] - len(records) <= 1
            runs[cap] = dict(minimum_later_completed_depth=minimum_after, completed=len(records),
                             overall=historical["native"]["maximum_depth"],
                             in_flight=historical["native"]["nodes"] - len(records))
        forks[lang] = dict(parent_depth=parent["depth"], first_off_path_depth=off["depth"],
                           letter=letter, cell=cell, tried_before_other_arm=parent["selected_arc"],
                           planted_arc=planted, historical=runs)
    task.checkpoint("TRACE_DEPTH", status="PASS", cases=forks)
    replay = {}
    for lang, count, short, long in (
        ("en", 9, "pilot_en9", "ladder_en_9_600"),
        ("en", 9, "ladder_en_9_600", "ladder_en_9_1800"),
        ("fi", 3, "ladder_fi_3_600", "ladder_fi_3_1800"),
    ):
        source = task.WORK / "outputs" / f"{short}.json.expansions.jsonl"
        target = task.WORK / "outputs" / f"{long}.json.expansions.jsonl"
        if not (source.exists() and target.exists()):
            continue
        a, b = (path.read_bytes().splitlines(keepends=True) for path in (source, target))
        length = min(len(a), len(b))
        assert a[:length] == b[:length]
        replay[long] = dict(language=lang, supplied_moves=count, common_branch_records=length)
    task.checkpoint("REPLAY", status="PASS", common_prefixes=replay)
    events = read_jsonl(task.OUT / "CLOCK.jsonl")
    started = {(row["pid"], row["tag"]): row for row in events if row["event"] == "child_start"}
    reaped = {(row["pid"], row["tag"]): row for row in events if row["event"] == "child_reaped"}
    assert started.keys() == reaped.keys()
    named = [task.WORK / name for name in ("decode", "diagnostic", "mv1401_diagnostic.cpp", "audit")]
    named += sorted(item for folder in ("inputs", "outputs", "tmp")
                    for item in (task.WORK / folder).iterdir()
                    if item.is_file() and (folder != "tmp" or item.suffix == ".log"))
    bulk = [task.pin(path) for path in named]
    task.checkpoint("BULK_MANIFEST", status="PINNED", files=bulk, bytes=sum(row["bytes"] for row in bulk))
    task.checkpoint("CLOSE", status="PASS", verified_1401_pins=len(sources), reaped_children=len(reaped),
                    watchdog_kills=sum(row["killed"] for row in reaped.values()),
                    child_nonzero_exits=sum(bool(row["returncode"]) for row in reaped.values()),
                    minimum_child_start_disk_bytes=min(row["disk_free_bytes"] for row in started.values()),
                    synthetic_only=True, eye_input_access=False, gate_credit=0)


if __name__ == "__main__":
    if "5" in sys.argv[1:]:
        stage5()
    if "close" in sys.argv[1:]:
        close()
