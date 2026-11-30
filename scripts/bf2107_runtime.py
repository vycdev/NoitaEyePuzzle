"""Task-local rebuild, clock, and opened synthetic input pins."""
from pathlib import Path
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
from subprocess import run
from unittest.mock import patch

import cg2100_runtime as portfolio
import cd2089_run as generator
import tg2103_pilot as range_reader
from cd2089_banks import GEOMETRY, tree_ok
from dr2012_model import LENGTHS, encrypt, replay, support, trace
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from wl2011_cases import source_parts

OUT = ROOT / "results/bankfreeopen_2107_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
RESERVE = 180
SIZES = (8, 16)
DEPTH = 30
PILOT_SEED = 210720261130


def initialize():
    environment(WORK / "tmp")
    interruptible()
    BUILD.mkdir(parents=True, exist_ok=True)


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def check():
    if elapsed() >= read(OUT / "START.json")["limit_awake_seconds"] - RESERVE:
        raise TimeoutError("Four-hour awake budget reached the closeout reserve")


def cpu():
    return sum(u.ru_utime + u.ru_stime for u in (getrusage(RUSAGE_SELF), getrusage(RUSAGE_CHILDREN)))


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    used = elapsed()
    receipt = dict(utc=utc(), awake_s=round(used, 3),
                   remaining_awake_s=round(start["limit_awake_seconds"] - used, 3), **fields)
    write(OUT / f"{name}.json", receipt)
    print(name, receipt.get("status"), receipt["awake_s"], flush=True)
    return receipt


def begin(name):
    check()
    checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk())


def pinned_json(spec):
    return read(ROOT / verify(spec)["path"])


def build():
    begin("STAGE0_BUILD")
    start = cpu()
    with patch.multiple(portfolio, BUILD=BUILD, check=check):
        rebuilt = portfolio.rebuild()
    with patch.multiple(range_reader, BUILD=BUILD):
        range_plan = range_reader.verified_plan()
    for spec in range_plan["builds"]:
        verify(spec, BUILD / Path(spec["path"]).name)
    assert range_plan["sizes"] == list(range(SIZES[0], SIZES[1] + 1))
    check()
    free_disk()
    native = BUILD / "bf2107-v1.dylib"
    command = ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
               "scripts/bf2107_refute.cpp", "-o", str(native.relative_to(ROOT))]
    run(command, check=True, timeout=60)
    return checkpoint("STAGE0_BUILD", status="PASS", **rebuilt, range_protocol=pin(range_reader.PLAN),
                      range_freeze=pin(range_reader.FREEZE), range_source_pins=len(range_plan["source"]),
                      prefix_binary=pin(native), prefix_compile=command, cpu_s=round(cpu() - start, 6))


def roundtrip():
    root, label, size = "bf2107-20261130-known-v1", "known", 16
    geometry = read(GEOMETRY)
    source = read(generator.OUT / "PILOT_PLAN.json")["books"]["intake"]
    with patch.object(generator, "check", check):
        text, source_detail = generator.draw_plain(source, root, label, geometry, source_parts(geometry))
        key, glyphs, draws = generator.draw_cipher(text, root, label, size)
    assert tree_ok(text, geometry) and tree_ok(glyphs, geometry)
    assert support(key) == size and encrypt(key, text) == glyphs and trace(key, glyphs) == text
    assert replay(key, text, glyphs) == LENGTHS
    assert all(a != b for line in glyphs for a, b in zip(line, line[1:]))
    path = WORK / "known-roundtrip.json"
    write(path, dict(root=root, source=source_detail, key=key, plaintext=text, ciphertext=glyphs, draws=draws))
    return dict(file=pin(path), source=source["file"], bodies=len(LENGTHS), cells=sum(LENGTHS),
                support=size, doubles=0)


def pairs():
    # The stage 2103 manifest already allowlists these opened synthetic plants.
    plan = pinned_json(read(range_reader.FREEZE)["protocol"])
    return {name: (plan["pilot"]["packets"][name], entry)
            for name, entry in plan["pilot"]["answers"].items()}


def opened(name, pins):
    packet, answer = pins
    case = pinned_json(packet)
    truth = pinned_json(answer["file"])
    if "role" in answer:
        truth = truth["answers"][answer["role"]]
    assert case["n"] == 83 and case["reader_count"] == 27, name
    assert replay(truth["key"], truth["plaintext"], case["ciphertext"]) == LENGTHS, name
    # The caller's search interface has only glyphs and the shared alphabet/geometry.
    return case["ciphertext"], truth["plaintext"], truth["source"]["book"]


def git(*args):
    free_disk()
    check()
    return run(["git", *args], cwd=ROOT, check=True, text=True, capture_output=True, timeout=45).stdout
