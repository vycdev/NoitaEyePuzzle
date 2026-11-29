"""Measured clocks and explicitly allowlisted synthetic practice packets."""

from pathlib import Path
import subprocess
from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/spaceclock_2071_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/windowmove_2068_20261129"
GUESSED_SITE_FIELDS = ("glyphs", "deck", "space")
FLAGS = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")


def start():
    return read(OUT / "START.json")


def deadline():
    info = start()
    return info["uptime_s"] + info["hard_awake_s"]


def check():
    if awake() >= deadline() - 150:
        raise TimeoutError("Reached the 150-second closeout reserve of the measured awake limit")


def checkpoint(name, **details):
    fields = dict(utc=utc(), awake_s=round(awake() - start()["uptime_s"], 3), **details)
    write(OUT / f"{name}.json", fields)
    print(name, fields["awake_s"], details.get("status", ""), flush=True)
    return fields


def enter(name):
    check()
    environment(WORK / "tmp")
    return checkpoint(name, status="RUNNING", free_bytes=free_disk(), deadline_awake=deadline())


def run(command, timeout=120, **kwargs):
    check()
    free_disk()
    return subprocess.run(command, cwd=ROOT, timeout=min(timeout, deadline() - 150 - awake()),
                          check=True, **kwargs)


def opened(tag):
    index = read(ARCHIVE / "STAGE0.json")["dev_inputs"][tag]
    packet = read(ROOT / verify(index["input"])["path"])
    answer = read(ROOT / verify(index["answer"])["path"])
    return {name: packet[name] for name in GUESSED_SITE_FIELDS}, answer


def sheet_tags():
    from wm2068_sheets import DEV_LABELS
    return [f"B-{label}" for label in DEV_LABELS]


def source_pin(filename):
    return pin(ROOT / "scripts" / filename)
