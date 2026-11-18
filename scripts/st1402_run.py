"""Timed synthetic Noita puzzle search-order comparisons for step 1402."""
import hashlib
from itertools import islice
import os
from pathlib import Path
import subprocess
import sys

import fg1386_run as puzzle

ROOT = puzzle.ROOT
WORK = ROOT / "generated/st1402"
RESULTS = ROOT / "results/subtree716_1402_20261118"
FRESH = ROOT / "results/freshgate716b_1398_20261118"
HIST = ROOT / "results/nodecost2_1393_20261117"
BUILD = HIST / "BUILD_fast.json"
PREFIX = 8192
read, write, pin = puzzle.read, puzzle.write, puzzle.pin
os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"),
                  TEMP=str(WORK / "tmp"), XDG_CACHE_HOME=str(WORK / "cache"),
                  CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))


def checkpoint(name, **data):
    start = read(RESULTS / "START.json")
    return write(RESULTS / f"{name}.json", dict(
        utc=puzzle.utc(), awake_seconds=puzzle.awake() - start["start_awake"], **data))


def verify_pin(expected):
    actual = pin(ROOT / expected["path"])
    assert actual == expected, (expected, actual)
    return actual


def input_pair(receipts, case):
    rows = read(receipts / "SEALED_INPUTS.json")["rows"]
    row = next(row for row in rows if row["case"] == case)
    return tuple(ROOT / verify_pin(row[k])["path"] if row.get(k) else None
                 for k in ("input", "answer"))


def packet(tag, source, seconds, key=None, tracker=None, first=False, limit=None):
    lines = source.read_text().splitlines()
    header = lines[0].split()
    header[3] = str(seconds)
    if first:
        header[4] = "1"
    lines[0] = " ".join(header)
    if key is not None:
        lines[1:2 + len(key["T"])] = [
            " ".join(map(str, row)) for row in [key["q"], *key["T"]]]
        lines[-2] = "0"
    if tracker is not None or limit is not None:
        fields = lines[-1].split()
        if tracker is not None:
            track = WORK / "inputs" / f"{tag}.key"
            track.write_text(" ".join(map(str, tracker["q"] + sum(tracker["T"], []))) + "\n")
            fields[0] = str(track)
        if limit is not None:
            fields[1] = str(limit)
        lines[-1] = " ".join(fields)
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def output(tag):
    return WORK / "outputs" / f"{tag}.json"


def run(tag, args, timeout):
    began = puzzle.awake()
    with (WORK / "tmp" / f"{tag}.log").open("w") as log:
        child = subprocess.Popen(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        try:
            child.wait(timeout=timeout)
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()
    assert child.returncode == 0, (tag, child.returncode)
    return dict(pid=child.pid, awake_seconds=puzzle.awake() - began, returncode=0)


def suffix(tag, kind):
    return Path(f"{output(tag)}.{kind}")


def stage0():
    checkpoint("STAGE0_START", prefix_records=PREFIX, stage_limit_seconds=1200)
    build = read(BUILD)
    freeze = read(FRESH / "FREEZE.json")
    pins = [verify_pin(p) for p in (
        build["source"], build["patch"], *build["headers"], build["binary"],
        *freeze["tables"], freeze["rule"])]
    for row in read(FRESH / "SEALED_INPUTS.json")["rows"]:
        pins.extend(verify_pin(row[k]) for k in ("input", "answer") if row.get(k))
    binary = ROOT / build["binary"]["path"]
    assert build["binary"] == freeze["binary"]
    source, answer = input_pair(FRESH, "en0")
    model, truth = puzzle.parse(source), read(answer)
    puzzle.verify(truth, model)
    tag = "roundtrip_1398_en0"
    child = run(tag, [binary, packet(tag, source, 15, key=truth), output(tag)], 25)
    witness, = puzzle.records(suffix(tag, "texts.jsonl"))
    puzzle.verify(witness["witness"], model)
    assert witness["witness"]["plaintext"] == truth["plaintext"]
    messages = len(truth["plaintext"])
    characters = sum(map(len, truth["plaintext"]))
    assert (messages, characters) == (9, 1027)
    archive, = [p for p in read(FRESH / "SEAL_en1.json")["files"]
                if p["path"].endswith(".expansions.jsonl")]
    verify_pin(archive)
    source, _ = input_pair(FRESH, "en1")
    tag = "replay_1398_en1"
    replay = run(tag, [binary, packet(tag, source, 300), output(tag)], 312)
    assert read(output(tag))["status"] == "CAPPED"
    digest = hashlib.sha256()
    with suffix(tag, "expansions.jsonl").open("rb") as got, (ROOT / archive["path"]).open("rb") as expected:
        pairs = zip(islice(got, PREFIX), islice(expected, PREFIX), strict=True)
        for index, (left, right) in enumerate(pairs, 1):
            assert left.endswith(b"\n") and left == right, index
            digest.update(left)
    assert index == PREFIX
    checkpoint("STAGE0", status="PASS", pins=pins, archive=archive, replay=replay,
               prefix=dict(records=PREFIX, sha256=digest.hexdigest()),
               roundtrip=dict(messages=messages, characters=characters, child=child))


if __name__ == "__main__":
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", error=repr(exc))
        raise
