"""Verify the historical Separator builds and run the known-key control."""

from pathlib import Path
import shutil
import subprocess
from time import process_time
import resource

from da2046_model import Scorer as ArchivedScore, native as load_archived
from dr2012_model import CELLS, LENGTHS, N, SPACE, make_key, replay, split, trace
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from md2062_model import Native, literal
from sd2065_descent import load_scorer
from sd2065_probe import wire

OUT = ROOT / "results/spaceboot_2080_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
MODELS = [BUILD / f"{lang}.lm" for lang in ("en", "fi")]
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE1_RESULTS = LANE1 / "results"
HISTORY = ROOT / "results/scoutrepair_2070_20261129"
RESTART = ROOT / "results/restartrepair_2076_20261129"
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]


def deadline():
    start = read(OUT / "START.json")
    return start["uptime_s"] + start["hard_awake_s"]


def check():
    remaining = deadline() - awake() - 180
    if remaining <= 0:
        raise TimeoutError("Reached the closeout reserve of the measured awake limit")
    free_disk()
    return remaining


def checkpoint(name, **details):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["uptime_s"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **details)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_s"], row["status"], flush=True)
    return row


def begin(name):
    check()
    return checkpoint(f"{name}_START", status="RUNNING", hard_awake_deadline=deadline())


def command(args, timeout=120, **kwargs):
    return subprocess.run(args, cwd=ROOT, check=True, timeout=min(timeout, check()), **kwargs)


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + usage.ru_utime + usage.ru_stime


def load(spec):
    return read(ROOT / verify(spec)["path"])


def intake():
    """Use exact paths from the archived receipts and store copies here."""
    clocks = LANE1_RESULTS / "spaceclock_2071_20261129"
    support = LANE1_RESULTS / "supportclock_2072_20261129"
    window = LANE1_RESULTS / "windowmove_2068_20261129"
    exact = read(ROOT / "results/exactmove_2064_20261129/STAGE0.json")["builds"]
    repair = read(ROOT / "results/basinreach_2061_20261129/STAGE0.json")["build"]["escape_builds"]
    reader = read(ROOT / "results/deckready_2012_20261128/FREEZE.json")
    archived = read(ROOT / "results/deckanneal_2046_20261128/STAGE0.json")["build"]
    retained = read(RESTART / "STAGE0.json")["builds"]
    instructions = {}

    for folder, receipt, field in ((clocks, "TOLERANCE_PLAN", "build"), (support, "DESIGN", "native")):
        spec = read(folder / f"{receipt}.json")[field]
        binary = spec["binary"]
        source = ROOT / verify(spec["source"])["path"]
        name = Path(binary["path"]).name
        instructions[name] = binary, [LANE1 / binary["path"]], [*FLAGS, source, "-o", BUILD / name]

    repair_pin = next(item for item in repair if item["path"].endswith("/br2061-v1"))
    for spec in (repair_pin, reader["executable"], *reader["models"].values(), *exact["binaries"]):
        name = Path(spec["path"]).name
        candidates = [ROOT / spec["path"], window / "generated/build" / name,
                      support / "generated/build" / name]
        if name in retained:
            candidates.insert(0, ROOT / retained[name]["result"]["path"])
        instructions[name] = spec, candidates, None

    spec = archived["binary"]
    name = Path(spec["path"]).name
    instructions[name] = (spec, [ROOT / spec["path"], LANE1 / spec["path"]],
                          [*archived["command"][:-2], "-install_name", spec["path"], "-o", BUILD / name])

    rows = {}
    for name, (spec, candidates, fallback) in instructions.items():
        for candidate in candidates:
            try:
                source = verify(spec, candidate)
            except (OSError, ValueError):
                continue
            shutil.copy2(candidate, BUILD / name)
            break
        else:
            if fallback is None:
                raise FileNotFoundError(f"No retained build matches the recorded pin for {name}")
            command(fallback)
            source = dict(command=list(map(str, fallback)))
        rows[name] = dict(historical=spec, source=source, local=verify(spec, BUILD / name))
    return rows


def co_decode(packet, key, directory):
    source, output = (directory / f"co2012.{suffix}" for suffix in ("in", "out"))
    source.write_text(wire([
        [-1, 1, packet["naming_seed"], 0, deadline() - 180], key["physical"],
        *([len(row), *row] for row in packet["glyphs"]), key["sites"], key["row"],
    ]))
    with source.open() as stdin, output.open("w") as stdout:
        command([BUILD / "co2012-v1", *MODELS], timeout=30, stdin=stdin, stdout=stdout)
    header, tokens = output.read_text().splitlines()
    assert header.split()[:2] == ["decode", str(CELLS)]
    plain = split(list(map(int, tokens.split())), packet["glyphs"])
    assert trace(key, packet["glyphs"]) == plain
    assert replay(key, plain, packet["glyphs"]) == LENGTHS
    return plain, dict(input=pin(source), output=pin(output))


def stage0():
    begin("STAGE0")
    started = cpu()
    builds = intake()
    test = command([BUILD / "sp2072-est", "--self-test"], capture_output=True, text=True).stdout.strip()
    assert test == "PASS 9 derangements, 13944 marginal checks"

    entry = read(HISTORY / "STAGE1_INPUTS.json")["jobs"]["archived-en1-e8"]
    packet, answer = load(entry["solver"]), load(entry["evaluator"])["case"]
    original = answer["key"]
    deck = [original["physical"][i * original["advance"] % N] for i in range(N)]
    key = make_key(deck, 1, original["sites"], original["row"])
    assert packet["space"] == key["sites"][SPACE] and packet["glyphs"] == answer["glyphs"]
    assert sum(p != q for p, q in zip(packet["deck"], deck, strict=True)) == 8
    with Native(load_scorer(BUILD / "em2064-v1.dylib"), packet["glyphs"], N, packet["space"]) as score:
        exact = score.score(deck, key["row"])
    with ArchivedScore(load_archived(BUILD / "da2046-v1.dylib"), packet["glyphs"], key["row"]) as score:
        archived = score.score(deck)
    assert exact == archived[0] == literal(packet["glyphs"], deck, key["row"], packet["space"])[0] == 0
    plain, stamps = co_decode(packet, key, WORK / "known")
    assert plain == answer["plain"]
    checkpoint("STAGE0", status="PASS", builds=builds, estimator_self_test=test,
               known=dict(sheet="archived-en1-e8", exact_chars=CELLS, exact_bodies=len(LENGTHS),
                          edits=0, em2064_score=exact, da2046_score=archived[0], **stamps),
               cpu_s=round(cpu() - started, 6))


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage0()
