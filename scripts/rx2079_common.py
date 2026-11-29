"""Clock, input pins and frozen tools for the Separator crossover trial."""

from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess

from br2061_build import marked_replace
from dh2050_build import FLAGS
from dr2012_model import LENGTHS, N, SPACE
from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/recombrepair_2079_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
BR = ROOT / "results/basinreach_2061_20261129"
SW = ROOT / "results/siterepair_2075_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PR = ROOT / "results/peelrepair_2058_20261129"
BASELINE = "00432cfdf3fed5486800a62909c9d4bfa9d10fa2"
SITE_FREEZE = "90817952396da8838ab83dda4242725baa4a18bf"
PROGRAM = BUILD / "rx2079-v1"
FROZEN_BR = BUILD / "br2061-v1"
AUDIT = BUILD / "rx2079-audit"
NAMESPACE = "step-2079/2026-11-29/rx2079-v1"
TOP = 24
CAP = 1200
ERRORS = 64
POPULATION = 8
SLICE = 12
EXACT_CYCLES = 10
TAGS = ("en1", "en2", "fi1", "fi2")
SIZES = (10, 14, 12, 13)
DEV_JOBS = {**{f"b24-{tag}": f"K-scrambled-24-{tag}" for tag in TAGS},
            **{f"b48-{tag}": f"K-paired-48-{tag}" for tag in ("en1", "fi1")}}


def setup():
    environment(WORK / "tmp")
    interruptible()


def directory(*parts):
    path = WORK.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2079 reached its measured awake deadline")


def begin(stage, reserve=120):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end)
    return end


def command(argv, end, cwd=ROOT, **kwargs):
    check(end)
    return subprocess.run(argv, cwd=cwd, check=True, timeout=min(120, end - awake()), **kwargs)


def git(end, *args):
    return command(["git", *args], end, capture_output=True, text=True).stdout.strip()


def load(spec):
    return read(ROOT / verify(spec)["path"])


def seed(*parts):
    return int.from_bytes(sha256("/".join(map(str, (NAMESPACE, *parts))).encode()).digest()[:8], "little")


def wrong_count(deck, truth):
    return sum(a != b for a, b in zip(deck, truth, strict=True))


def scramble(truth, label):
    rng = Random(seed(label, "scramble"))
    sites = rng.sample(range(N), ERRORS)
    donor = sites[:]
    while any(a == b for a, b in zip(sites, donor, strict=True)):
        rng.shuffle(donor)
    deck = truth[:]
    for a, b in zip(sites, donor, strict=True):
        deck[a] = truth[b]
    assert wrong_count(deck, truth) == ERRORS
    return deck


def dev_pins():
    jobs = read(BR / "PILOT_INPUTS.json")["jobs"]
    return {tag: verify(jobs[job]["evaluator_input"]) for tag, job in DEV_JOBS.items()}


def tables_from_baseline(frozen):
    tables = [verify(r) for r in frozen["inputs"] if r["path"].endswith(("/en.lm", "/fi.lm"))]
    assert [Path(row["path"]).name for row in tables] == ["en.lm", "fi.lm"]
    return tables


def build(end, record):
    frozen = load(pin(BR / "FREEZE.json"))
    assert git(end, "show", f"{BASELINE}:{BR.relative_to(ROOT)}/FREEZE.json") == (
        BR / "FREEZE.json").read_text().strip()
    assert frozen["arm"] == "K" and frozen["top"] == TOP
    for row in frozen["sources"]:
        verify(row)
    da = read(DA / "FREEZE.json")["build"]
    compiler = command(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == da["compiler"]
    mirror = directory("rebuild")
    archived = mirror / da["binary"]["path"]
    archived.parent.mkdir(parents=True, exist_ok=True)
    (mirror / "scripts").mkdir(exist_ok=True)
    (mirror / "scripts/da2046_v1.cpp").write_bytes((ROOT / "scripts/da2046_v1.cpp").read_bytes())
    command(da["command"], end, cwd=mirror)
    exact = [verify(da["binary"], archived)]
    record("Scorer hash verified", rebuilt=exact)
    directory("build")
    pins = {Path(row["path"]).name: row for row in frozen["inputs"]}
    for name in ("br2061_reader.cpp", "nd2059_fixed_scorer.hpp"):
        src = ROOT / verify(pins[name])["path"]
        dst = BUILD / name
        dst.write_bytes(src.read_bytes())
        exact.append(verify(pins[name], dst))
    flags = [*FLAGS, "-I", str(BUILD)]
    reader = BUILD / "br2061_reader.cpp"
    compile_br = [*flags, str(reader), "-o", str(FROZEN_BR)]
    command(compile_br, end)
    exact.append(verify(frozen["program"], FROZEN_BR))
    record("Reader hash verified", rebuilt=exact)
    helper = BUILD / "rx2079_kick.hpp"
    original_helper = (ROOT / "scripts/cr2074_entry.hpp").read_text()
    helper.write_text(original_helper.split("struct Settings {", 1)[0] + "} // namespace cr2074\n")
    source = marked_replace(reader.read_text(), "#include <limits>", "#include <limits>\n#include <sstream>")
    source = marked_replace(source, '#include "br2061_entry.hpp"',
                            '#include "br2061_entry.hpp"\n#include "rx2079_kick.hpp"\n#include "rx2079_entry.hpp"')
    source = marked_replace(source, "br_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                            "if (arm == 'X' || arm == 'I')\n"
                            "                rx2079::packet_run(packet, key, seed, start, budget, deadline, arm, limit);\n"
                            "            else br_packet(packet, key, seed, start, budget, deadline, arm, limit);")
    rx = BUILD / "rx2079_reader.cpp"
    rx.write_text(source)
    commands = ([*flags, str(rx), "-o", str(PROGRAM)],
                [*flags, str(ROOT / "scripts/rx2079_audit.cpp"), "-o", str(AUDIT)])
    for argv in commands:
        command(argv, end)
    return dict(compiler=compiler, verified=exact, products=list(map(pin, (helper, rx, PROGRAM, AUDIT))),
                commands=[da["command"], compile_br, *commands], tables=tables_from_baseline(frozen))


def wire(packet, arm, reader_seed, cap, end):
    assert list(map(len, packet["glyphs"])) == LENGTHS and sorted(packet["deck"]) == list(range(N))
    parts = [[2, 1, reader_seed, cap, end], packet["deck"],
             *([len(body), *body] for body in packet["glyphs"]), [packet["site"], 0],
             packet["move"], [arm, TOP]]
    return "\n".join(" ".join(map(str, part)) for part in parts) + "\n"
