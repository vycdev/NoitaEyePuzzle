"""Check and freeze the step 2075 Separator site-sweep inputs."""

from collections import Counter
import json
from pathlib import Path
import shutil
from statistics import median
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/siterepair_2075_20261129"
WORK = OUT / "generated"
environment(WORK / "tmp")

from br2061_build import models
from br2061_grade import literal
from da2046_model import Scorer, native
from dh2050_build import FLAGS
from dr2012_model import CELLS, LENGTHS, N, SPACE, replay, support, trace

BR = ROOT / "results/basinreach_2061_20261129"
HD = ROOT / "results/horizondescent_2069_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PR = ROOT / "results/peelrepair_2058_20261129"
BUILD = WORK / "build"
PROGRAM = BUILD / "br2061-v1"
BASELINE = "00432cfdf"
VERSION = "sw2075-v1"
PILOT = {
    **{f"b24-{tag}": (BR, "PILOT", f"K-scrambled-24-{tag}") for tag in ("en1", "en2", "fi1", "fi2")},
    **{f"b48-{tag}": (BR, "PILOT", f"K-paired-48-{tag}") for tag in ("en1", "fi1")},
    "h24-en1": (HD, "STAGE3", "en1-07"),
    "h24-fi1": (HD, "STAGE3", "fi1-45"),
}


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2075 reached its measured awake deadline")


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage, reserve=180):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def command(argv, end, cwd=ROOT, **kwargs):
    check(end)
    return subprocess.run(argv, cwd=cwd, check=True, timeout=min(120, end - awake()), **kwargs)


def dev_cases():
    for label, (base, stage, job) in PILOT.items():
        inputs = read(base / f"{stage}_INPUTS.json")["jobs"]
        spec = inputs[job]["evaluator_input" if base == BR else "answer"]
        case = read(ROOT / verify(spec)["path"])["case"]
        assert 8 <= support(case["key"]) <= 16
        yield label, case, spec


def site_set(move):
    assert sorted(move) == list(range(N))
    return [s for s in range(N) if move[s] != (s - 1) % N]


def legal_bank_exists(move, site):
    """Exhaust the possible cardinalities of separated letter banks for this site."""
    collision = move.index((site - 1) % N)
    if collision == site:
        return False
    prior, current = {0}, {0}
    for offset in range(2, N - 1):
        following = current.copy()
        if (site + offset) % N != collision:
            following.update(k + 1 for k in prior)
        prior, current = current, following
    return SPACE in current


def stage0(end):
    BUILD.mkdir(parents=True, exist_ok=True)
    frozen = json.loads(command(["git", "show", f"{BASELINE}:{BR.relative_to(ROOT)}/FREEZE.json"],
                                end, capture_output=True).stdout)
    for spec in frozen["sources"]:
        verify(spec)
    da = read(DA / "FREEZE.json")["build"]
    compiler = command(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == da["compiler"]
    mirror = WORK / "rebuild"
    archived = mirror / da["binary"]["path"]
    copied = mirror / "scripts/da2046_v1.cpp"
    copied.parent.mkdir(parents=True, exist_ok=True)
    archived.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "scripts/da2046_v1.cpp", copied)
    command(da["command"], end, cwd=mirror)
    exact = [verify(da["binary"], archived)]
    for name in ("br2061_reader.cpp", "nd2059_fixed_scorer.hpp"):
        spec, = (entry for entry in frozen["inputs"] if Path(entry["path"]).name == name)
        dest = BUILD / name
        shutil.copyfile(ROOT / verify(spec)["path"], dest)
        exact.append(verify(spec, dest))
    compile_br = [*FLAGS, "-I", str(BUILD), str(BUILD / "br2061_reader.cpp"), "-o", str(PROGRAM)]
    command(compile_br, end)
    exact.append(verify(frozen["program"], PROGRAM))
    dll = native(archived)
    audit = {}
    for label, case, _ in dev_cases():
        check(end)
        key = case["key"]
        move, site = key["row"], key["sites"][SPACE]
        allowed = site_set(move)
        assert allowed == [s for s in range(N) if legal_bank_exists(move, s)] and site in allowed
        audit[label] = dict(legal_count=len(allowed), excluded=sorted(set(range(N)) - set(allowed)))
        if label == "b24-en1":
            glyphs, deck = case["glyphs"], key["physical"]
            decoded = trace(key, glyphs)
            assert decoded == case["plain"] and replay(key, decoded, glyphs) == LENGTHS
            value = literal(glyphs, deck, move, site)[0]
            with Scorer(dll, glyphs, move) as scorer:
                coarse_score, _ = scorer.score(deck)
            assert coarse_score == value == 0
            roundtrip = dict(label=label, correct_chars=CELLS, bodies_reencrypted=len(LENGTHS),
                             frozen_2046_score=coarse_score, independent_fixed_site_S=value)
    assert 68 in audit["h24-en1"]["excluded"]
    checkpoint("STAGE0", status="PASS", compiler=compiler, baseline_freeze=BASELINE,
               source_count=len(frozen["sources"]), rebuilt=exact, commands=[da["command"], compile_br],
               pilot_sites=audit, count_distribution=dict(Counter(row["legal_count"] for row in audit.values())),
               median_legal_sites=median(row["legal_count"] for row in audit.values()), roundtrip=roundtrip,
               restriction="Exclude s iff pull[s] == (s-1) mod 83. For remaining s, letter sites exclude "
               "s, its two neighbors and pull.index((s-1) mod 83); 26 nonadjacent sites always fit.",
               tables=list(map(pin, models())))


if __name__ == "__main__":
    try:
        stage0(begin("STAGE0"))
    except Exception as exc:
        checkpoint("STAGE0", status="FAILED", error=repr(exc))
        raise
