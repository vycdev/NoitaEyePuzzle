"""Verify and replay the archived synthetic practice inputs for step 1914."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
from time import process_time, sleep
from unittest.mock import patch

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write
from lw1780_layout import physical

WORK = ROOT / "generated/coreguide_1914"
OUT = ROOT / "results/coreguide_1914_20261127"
WR = ROOT / "results/widenrow_1910_20261127"
JM = ROOT / "results/jointmenu_1896_20261127"
WD = ROOT / "results/wide360_1909_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
START_UTC = "2026-11-27T09:33:53+00:00"
LIMIT = 12600
RESERVE = 300
CPU_LIMIT = 7000
PROCESS_START = process_time()


def receipt(name):
    return OUT / f"cg1914_{name}.json"


def elapsed():
    return awake() - read(receipt("START"))["awake_start"]


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - PROCESS_START + children.ru_utime + children.ru_stime


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_s=round(elapsed(), 3), awake_remaining_s=round(LIMIT - elapsed(), 3),
               invocation_cpu_s=round(cpu(), 6), **fields)
    write(receipt(name), row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(name, **fields):
    if elapsed() >= LIMIT - RESERVE:
        raise TimeoutError(f"Awake closeout reserve before {name}")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def setup():
    environment(WORK / "tmp")
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("inputs", "evaluator", "solve", "logs"):
        (WORK / name).mkdir(exist_ok=True)
    if not receipt("START").exists():
        since_start = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(receipt("START"), dict(utc=START_UTC, awake_start=awake() - since_start,
                                     timer="CLOCK_UPTIME_RAW", awake_limit_s=LIMIT,
                                     cpu_target_s=CPU_LIMIT, workers_max=2))


def matches(a, b):
    assert all(a[k] == b[k] for k in ("sha256", "bytes")), (a, b)


def copy(spec, root, tag, kind, directory="inputs"):
    source = root / spec["path"]
    verify(spec, source)
    destination = WORK / directory / f"cg1914_{tag}.{kind}.json"
    copy2(source, destination)
    return dict(verify(spec, destination), source=str(source))


def load(spec):
    return read(verify(spec)["path"])


def inputs():
    wr = read(WR / "wr1910_INPUTS.json")
    jm = read(JM / "jm1896_FREEZE.json")
    jm_intake = read(JM / "jm1896_INTAKE.json")
    wd = read(WD / "wd1909_STAGE0.json")
    decks = {}
    for tag in ("EN1-600", "FA-480", "FA-360", "FB-360"):
        arm = jm["data"][tag]
        tag_1896 = "FA" if tag == "FA-480" else tag
        menu_1896 = read(JM / f"jm1896_{tag_1896}_MENUS.json")["domains"]["arms"]["A"]["input"]
        if tag in wr["decks"]:
            specs, source = wr["decks"][tag], ROOT
        else:
            source = LANE3
            specs = wd["decks"][tag] | {"menu": wd["decks"][tag]["menus"]["A"]}
        for kind, expected in (("packet", arm["packet"]), ("menu", menu_1896), ("mask", arm["mask"])):
            matches(expected, specs[kind])
            # Verify the 1896 handoff in its original clone as well.
            verify(expected, LANE2 / expected["path"])
        name = tag.split("-")[0]
        expected = jm_intake["decks"][name]["truth"]
        truth = wr["evaluators"][name]["truth"] if source == ROOT else specs["truth"]
        matches(expected, truth)
        decks[tag] = {kind: copy(specs[kind], source, tag, kind) for kind in ("packet", "mask", "menu")}
        decks[tag].update(truth=copy(truth, source, tag, "truth", "evaluator"),
                          supplied=arm["supplied"], effective=arm["effective"])
    shuffle_wr = read(WR / "wr1910_SHUFFLE_EN1_MENUS.json")
    for tag, parent, spec, source in (
        ("shuffle-600", "EN1-600", {"packet": shuffle_wr["packet"],
                                   "menu": shuffle_wr["entry"]["original_arm"],
                                   "mask": wr["decks"]["EN1-600"]["mask"]}, ROOT),
        ("shuffle-360", "FA-360", wd["shuffle"] | {"menu": wd["shuffle"]["menus"]["A"]}, LANE3),
    ):
        decks[tag] = {kind: copy(spec[kind], source, tag, kind) for kind in ("packet", "mask", "menu")}
        decks[tag].update(parent=parent, supplied=decks[parent]["supplied"], effective=decks[parent]["effective"])
    for tag, entry in decks.items():
        packet, mask = load(entry["packet"]), load(entry["mask"])["mask"]
        assert sum(code == 1 for line in mask for code in line) == entry["supplied"]
        assert sum(x is not None for line in packet["crib"] for x in line) == entry["effective"]
        assert all((x is not None) == bool(c) for row, codes in zip(packet["crib"], mask, strict=True)
                   for x, c in zip(row, codes, strict=True))
        if "truth" in entry:
            replay = physical(packet, load(entry["truth"]), frozen_law=False)
            assert replay == dict(messages=9, letters=1027, forward=True, reverse=True, decoded=True)
        else:
            original = load(decks[entry["parent"]]["packet"])
            assert all(original[k] == packet[k] for k in packet if k != "ciphertext")
            changed = 0
            for crib, a, b in zip(packet["crib"], original["ciphertext"], packet["ciphertext"], strict=True):
                assert Counter(a) == Counter(b) and all(left != right for left, right in zip(b, b[1:]))
                assert all(x is None or left == right for x, left, right in zip(crib, a, b, strict=True))
                changed += sum(left != right for left, right in zip(a, b, strict=True))
            assert changed > 0
            replay = dict(matched_unplanted_control=True, changed_glyphs=changed)
        entry["replay"] = replay
    return decks


def child(tag, solver, args, budget):
    output = WORK / "solve" / f"cg1914_{tag}.json"
    log = WORK / "logs" / f"cg1914_{tag}.log"
    deadline = awake() + LIMIT - elapsed() - RESERVE
    job = Child(solver, (*args, output, deadline, budget), log, deadline - awake())
    try:
        while True:
            _, active_cpu, _ = task_info(job.proc.pid)
            timing = job.poll("cpu" if active_cpu is not None and active_cpu >= budget + 1 else None)
            if timing:
                break
            sleep(.5)
    finally:
        if job.result is None:
            job.poll("interrupted")
    raw = read(output)
    if timing["watchdog"]:
        raw = (read(output.with_suffix(".progress.json")) or {}) | {
            "status": "CAPPED", "reason": timing["watchdog"] + " watchdog"}
    elif raw is None or timing["returncode"]:
        raise RuntimeError(f"{tag} failed, see {log.relative_to(ROOT)}")
    return raw, timing


def grade(entry, key):
    from fl1887_intake import certify

    packet = load(entry["packet"])
    if "truth" not in entry:
        return dict(replay=physical(packet, key, frozen_law=False))
    with patch("fl1887_intake.remaining", lambda: LIMIT - elapsed()):
        return certify(packet, load(entry["truth"]), key)


def stage0():
    setup()
    begin("STAGE0")
    freeze = read(WR / "wr1910_FREEZE.json")
    for spec in freeze["code"]:
        verify(spec)
    decks = inputs()
    checkpoint("INPUTS", status="VERIFIED", decks=decks)
    replays = {}
    archived_inputs = {"EN1-600": pin(ROOT / "generated/widenrow_1910/inputs/wr1910_EN1-600.widen.json"),
                       "FA-480": pin(ROOT / "generated/widenrow_1910/inputs/wr1910_FA-480.widen.json")}
    for tag, width in (("EN1-600", 4), ("FA-480", 2)):
        spec = archived_inputs[tag]
        old = read(WR / f"wr1910_{tag}_W{width}.json")
        matches(spec, freeze["ranking"][tag]["input"])
        raw, timing = child(f"{tag}-wr1910-W{width}", "wr1910_solver.py",
                            (decks[tag]["packet"]["path"], spec["path"], width), 1500)
        key = raw.pop("key", None)
        for field in ("status", "conflicts", "widened", "propagation", "rank_width"):
            assert raw[field] == old["search"][field], (tag, field)
        if tag == "FA-480":
            assert key == load(old["witness"])
            result = grade(decks[tag], key)
            assert result["read"] and result["correct"] == 1025
        else:
            assert key is None and raw["status"] == "PROVED_KEYLESS"
            result = None
        replays[tag] = dict(search=raw, grade=result, timing=timing)
        checkpoint(f"REPLAY_{tag}", status=raw["status"], **replays[tag])
    checkpoint("STAGE0", status="PASS", replays=replays)


if __name__ == "__main__":
    stage0()
