"""Timed, single-worker synthetic MOVE83B puzzle workflow."""
from contextlib import closing
from datetime import datetime, timezone
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import sys
import time

from nm1399_run import packet_for, physical, read_jsonl

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
                  MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")

WORK = Path("generated/mb1405")
OUT = Path("results/move83b_1405_20261118")
REPLAY = os.environ.get("MB1405_REPLAY")
if REPLAY:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", REPLAY):
        raise ValueError("invalid MB1405_REPLAY tag")
    WORK = WORK / "replays" / REPLAY
    OUT = WORK / "receipts"
OLD = Path("generated/mv1401")
RECEIPTS = Path("results/move83_1401_20261118")
BASE = OLD / "decode"
BIN = WORK / "decode"
GIB = 1 << 30
HARD = 12600
CAPS = (900, 1500, 3000, 900, 4200)
LANGUAGES = ("en", "fi")
FLAGS = ["-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts"]
PREFIX_CASE = "prefix83"
TRACE_CASES = ("en100_9moves_1800", "fi100_3moves_1800")
ROOTS = ("root_en_all", "root_en_unknown", "root_fi_all", "root_fi_unknown")


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    temp = WORK / "tmp" / (path.name + ".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def start():
    path = OUT / "START.json"
    if not path.exists():
        for directory in (OUT, *(WORK / name for name in ("inputs", "outputs", "tmp", "cache"))):
            directory.mkdir(parents=True, exist_ok=True)
        if REPLAY:
            write(path, dict(utc=utc(), awake_start=awake(), hard_seconds=HARD, workers=1,
                             disk_free_bytes=shutil.disk_usage(WORK).free, awake_origin="CLOCK_UPTIME_RAW"))
            return read(path)["awake_start"]
        # The turn's first shell check is the conservative part of the awake budget.
        initial = datetime.fromisoformat("2026-11-18T06:17:26+00:00")
        offset = max(0, (datetime.now(timezone.utc) - initial).total_seconds())
        write(path, dict(utc=initial.isoformat(), awake_start=awake() - offset, hard_seconds=HARD,
                         workers=1, disk_free_bytes=80_000_000 * 1024,
                         awake_origin="CLOCK_UPTIME_RAW, estimated back to first UTC shell check"))
    return read(path)["awake_start"]


def event(name, **data):
    item = dict(event=name, utc=utc(), awake_seconds=awake() - start(), **data)
    with (OUT / "CLOCK.jsonl").open("a") as log:
        log.write(json.dumps(item) + "\n")
    return item


def checkpoint(name, **data):
    item = event(name, status=data.get("status"))
    item.update(data)
    write(OUT / f"{name}.json", item)
    print(f"{name} {item.get('status', '')} ({item['awake_seconds']:.1f} awake s)", flush=True)
    return item


def begin(stage):
    started = start()
    name = f"STAGE{stage}_START"
    path = OUT / f"{name}.json"
    disk = shutil.disk_usage(WORK).free
    if not path.exists():
        item = checkpoint(name, disk_free_bytes=disk, cap_seconds=CAPS[stage] if stage < 5 else None)
    else:
        item = read(path)
        event(f"{name}_resume", disk_free_bytes=disk)
    stage_end = item["awake_seconds"] + CAPS[stage] if stage < 5 else HARD
    deadline = started + min(stage_end, HARD - 120)
    if awake() >= deadline:
        raise TimeoutError(name)
    return deadline


def pin(path):
    path = Path(path)
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(path=str(path), bytes=path.stat().st_size, sha256=digest)


def verify(receipt):
    actual = pin(receipt["path"])
    if actual != receipt:
        raise ValueError(f"pin mismatch for {receipt['path']}")
    return actual


def seal(tag):
    return read(RECEIPTS / f"SEAL_{tag}.json")


def old_input(tag):
    return Path(seal(tag)["files"][0]["path"])


def suffix(path, extension):
    return Path(str(path) + extension)


def run(tag, argv, cap, deadline):
    disk = shutil.disk_usage(WORK).free
    if disk < 6 * GIB:
        raise RuntimeError(f"{tag}: {disk / GIB:.3f} GiB free, below 6 GiB")
    remaining = min(deadline, start() + HARD) - awake()
    if remaining < cap + 6:
        raise TimeoutError(f"{tag}: {remaining:.1f}s remaining for a {cap}s child")
    env = os.environ.copy()
    env.update({key: str((WORK / "tmp").resolve()) for key in ("TMPDIR", "TMP", "TEMP")})
    env.update({key: str((WORK / "cache").resolve()) for key in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH")})
    logpath = WORK / "tmp" / (tag + ".log")
    launched = awake()
    with logpath.open("w") as log, subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT,
                                                    env=env) as child:
        event("child_start", tag=tag, pid=child.pid, cap_seconds=cap, disk_free_bytes=disk)
        killed = False
        try:
            with closing(select.kqueue()) as queue:
                request = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                        flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                        fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([request], 1, 0)
                    while not events:
                        wait = cap + 4 - (awake() - launched)
                        if wait <= 0:
                            child.kill()
                            killed = True
                            break
                        events = queue.control([], 1, min(5, wait))
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
            event("child_reaped", tag=tag, pid=child.pid, killed=killed, returncode=child.returncode)
    if child.returncode:
        raise RuntimeError(f"{tag} exit {child.returncode}: {logpath.read_text()[-1500:]}")
    return dict(awake_seconds=awake() - launched, cpu_seconds=usage.ru_utime + usage.ru_stime,
                peak_rss_bytes=usage.ru_maxrss, disk_free_bytes=disk)


def duplicate(source, tag, cap, limit=None, tracker=None):
    lines = Path(source).read_text().splitlines()
    header = lines[0].split()
    header[3] = str(cap)
    lines[0] = " ".join(header)
    if limit is not None or tracker is not None:
        for index, line in enumerate(lines):
            if line == "frequent" and lines[index - 1].isdigit():
                if limit is not None:
                    lines[index - 1] = str(limit)
                if tracker is not None:
                    lines[index - 2] = str(tracker)
                break
        else:
            raise ValueError(f"no frequency options in {source}")
    target = WORK / "inputs" / f"{tag}.txt"
    target.write_text("\n".join(lines) + "\n")
    return target


def native(tag, binary, inp, cap, deadline, mode=None):
    path = WORK / "outputs" / f"{tag}.json"
    if path.exists():
        raise FileExistsError(path)
    options = [] if mode is None else [mode]
    timing = run(tag, [binary, inp, path, *options], cap, deadline)
    result = read(path)
    files = [pin(inp), *(pin(item) for item in sorted(path.parent.glob(path.name + "*")))]
    stats = {k: v for k, v in result.items() if not isinstance(v, (list, dict))}
    write(WORK / "outputs" / f"{tag}.seal", dict(binary=pin(binary), mode=mode, timing=timing,
                                                 metrics=stats, files=files))
    print(f"{tag}: {stats['status']}, {stats['nodes']} nodes, "
          f"{stats['certified_completions']} certificates, {stats['elapsed_seconds']:.3f}s", flush=True)
    return path, result, timing


def grade(path, result, packet, truth=None, names=None, moves=None):
    for file in read(path.with_suffix(".seal"))["files"]:
        verify(file)
    metadata = read_jsonl(suffix(path, ".certificates.jsonl"))
    by_rank = {row["rank"]: row for row in metadata}
    witnesses = read_jsonl(suffix(path, ".texts.jsonl"))
    assert len(metadata) == len(by_rank) == result["distinct_texts"]
    assert len(witnesses) == min(1000, len(metadata))
    graded = []
    for row in witnesses:
        key = row["witness"]
        text = key["plaintext"]
        physical(packet, key, text, names, moves)
        flat = bytes(x for body in text for x in body)
        digest = hashlib.sha256(flat).hexdigest()
        score = by_rank[row["rank"]]
        assert digest == score["text_sha256"]
        correct = None if truth is None else sum(
            x == y for body, reference in zip(text, truth["plaintext"], strict=True)
            for x, y in zip(body, reference, strict=True))
        graded.append(dict(correct=correct, total=len(flat), reencrypted=len(text), text_sha256=digest,
                           frozen_4gram=score["old4"], frozen_5gram=score["S"]))
    return graded


def check_prefix(path):
    historical = suffix(Path(seal(PREFIX_CASE)["files"][1]["path"]), ".expansions.jsonl")
    with suffix(path, ".expansions.jsonl").open("rb") as actual, historical.open("rb") as reference:
        matched = list(islice(actual, 300))
        expected = list(islice(reference, 300))
        assert len(matched) == len(expected) == 300 and matched == expected and actual.read(1) == b""
    digest = hashlib.sha256(b"".join(matched)).hexdigest()
    assert digest == read(RECEIPTS / "PREFIX.json")["card83"]["sha256"]
    return dict(records=len(matched), sha256=digest)


def stage0():
    deadline = begin(0)
    cases = (*TRACE_CASES, *ROOTS, PREFIX_CASE, "en100_9moves_600", "fi100_3moves_600",
             "fi100_9moves_600", "en100_deranged", "toy_root", "toy_cert")
    frozen = read(RECEIPTS / "FREEZE.json")
    tracked = [RECEIPTS / f"SEAL_{tag}.json" for tag in cases]
    tracked += [RECEIPTS / f"{tag}.json" for tag in ("BUILD", "FREEZE", "STAGE1", "PREFIX", "HANDOFF",
                                                    "GRADE_fi100_9moves_600")]
    pinned = [verify(read(RECEIPTS / "BUILD.json")["binary"])]
    pinned += [verify(item) for tag in cases for item in seal(tag)["files"]]
    pinned += [verify(item) for item in (*frozen["packets"].values(), *frozen["tables"].values(),
                                        frozen["selection_rule"])]
    pinned += [pin(path) for path in tracked]
    for lang in LANGUAGES:
        pinned.append(pin(Path("generated/nm1399/inputs") / f"{lang}_round.txt"))
    unique = {row["path"]: row for row in pinned}
    checkpoint("PINS", status="PASS", files=list(unique.values()))
    rounds = {}
    for lang in LANGUAGES:
        tag = f"round_{lang}"
        packet, truth = packet_for(lang, 0)
        names = dict(enumerate(truth["key"]["q"]))
        moves = dict(enumerate(truth["key"]["T"]))
        inp = duplicate(Path("generated/nm1399/inputs") / f"{lang}_round.txt", tag, 30)
        path, result, usage = native(tag, BASE, inp, 30, deadline)
        witnesses = grade(path, result, packet, truth, names, moves)
        assert len(witnesses) == 1 and witnesses[0]["correct"] == 1027 and witnesses[0]["reencrypted"] == 9
        rounds[lang] = dict(witness=witnesses[0], timing=usage)
    inp = duplicate(old_input(PREFIX_CASE), "prefix_base", 120, limit=300)
    path, _, elapsed = native("prefix_base", BASE, inp, 120, deadline)
    checkpoint("STAGE0", status="PASS", known_keys=rounds, prefix=check_prefix(path), timing=elapsed)


if __name__ == "__main__":
    globals()[f"stage{int(sys.argv[1])}"]()
