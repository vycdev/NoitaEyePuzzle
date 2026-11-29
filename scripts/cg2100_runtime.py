"""Clock, byte checks and the archived P31 practice replay."""
import os
import shutil
import subprocess
from unittest.mock import patch

import sf2097_cases as practice_cases
import sf2097_search as search
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from sf2097_run import OUT as ARCHIVE, PORTFOLIO_CAP, RESERVE, SCREEN_CAP, SIZES

OUT = ROOT / "results/cribgate_2100_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
SCRIPTS = ROOT / "scripts"
START = OUT / "START.json"
PLAN = OUT / "P31_FREEZE.json"
PACKETS = OUT / "P31_PACKETS.json"
OUTPUTS = OUT / "P31_OUTPUTS.json"
SOLVER = WORK / "solver"
VAULT = WORK / "evaluator"


def time_left():
    start = read(START)
    return start["hard_awake_seconds"] + start["start_awake"] - awake()


def check():
    if time_left() <= RESERVE:
        raise TimeoutError("Awake limit reached with the closeout reserve")


def checkpoint(name, **fields):
    left = time_left()
    result = dict(utc=utc(), awake_s=round(14400 - left, 3), remaining_awake_s=round(left, 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", result)
    print(name, result.get("status"), result["awake_s"], flush=True)
    return result


def begin(name):
    check()
    free_disk()
    return checkpoint(f"{name}_START", status="RUNNING")


def git(*args, timeout=30):
    free_disk()
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=timeout)


def sources():
    from pn2020_sheets import source_closure

    roots = ("cg2100_runtime", "cg2100_gate", "sb2005_worker", "sf2097_worker")
    return [pin(path) for path in source_closure(roots)]


def rebuild():
    import pysolvers

    frozen = read(ARCHIVE / "STAGE0_REPLAY.json")
    plan = read(ARCHIVE / "PORTFOLIO_PLAN.json")
    previous = read(ROOT / "results/symbreak_2005_20261128/FREEZE.json")
    for entry in [plan["profile"], *plan["sources"], *previous["source"]]:
        verify(entry)
    backend = verify(frozen["backend"], pysolvers.__file__)
    BUILD.mkdir(exist_ok=True)
    install_name = ROOT / "results/joinlow_1966_20261128/generated/mf1956_vm.dylib"
    commands = [
        ["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(BUILD / "jl1966_limit")],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
         f"-Wl,-install_name,{install_name}", "-o", str(BUILD / "mf1956_vm.dylib")],
    ]
    for command in commands:
        check()
        free_disk()
        subprocess.run(command, check=True, timeout=60)
    (BUILD / "jl1966_limit").replace(BUILD / "js2005-v1")
    binaries = [verify(entry, BUILD / os.path.basename(entry["path"])) for entry in frozen["builds"]]
    return dict(binaries=binaries, backend=backend, commands=commands,
                portfolio=pin(ARCHIVE / "PORTFOLIO_PLAN.json"), fixed_source_pins=len(previous["source"]))


def run_case(directory, packet, use_refutation, scripts=SCRIPTS, *, archive_replay=False):
    initial = search.screen(directory / "screen", packet, scripts, stop_on_key=not archive_replay)
    complete = len(initial) == len(SIZES) or any(row["status"] == "KEY" for row in initial.values())
    if not complete or any(row["status"] not in search.TERMINAL for row in initial.values()):
        return dict(status="AWAKE_LIMIT", cpu_s=sum(row["cpu_s"] for row in initial.values()), key=None)
    return search.portfolio(directory, packet, initial, use_refutation, scripts)


def replay_d2():
    frozen = read(ARCHIVE / "STAGE2.json")["true"]["D2"]
    profile = read(ARCHIVE / "STAGE1.json")
    selection = read(ROOT / verify(profile["inputs"])["path"])
    packet = verify(selection["true"]["D2"])
    prior_answer_path = ARCHIVE / "generated/profile/D2-answer.json"
    retained = {item["path"]: item for item in read(ARCHIVE / "RETAINED.json")["files"]}
    truth = read(ROOT / verify(retained[str(prior_answer_path.relative_to(ROOT))])["path"])
    with patch.multiple(search, BUILD=BUILD, time_left=time_left):
        row = run_case(WORK / "replay/D2", packet, profile["price_pass"], archive_replay=True)
    search.score(row, truth)
    fields = ("status", "correct", "differences", "recovered_size", "read")
    observed = {k: row[k] for k in fields} | {"bodies": (row["key"] or {}).get("reencrypted_bodies")}
    expected = {k: frozen[k] for k in fields} | {"bodies": frozen["key"]["reencrypted_bodies"]}
    result = dict(observed=observed, expected=expected, normalized_match=observed == expected,
                  old_cpu_s=frozen["cpu_s"], new_cpu_s=row["cpu_s"], input=packet, row=row,
                  note="Compare recovery, size, score and legal replay. Warm-search timing can move the winning slice.")
    write(OUT / "D2_REPLAY.json", result)
    if observed != expected:
        raise ValueError("D2 replay disagreed with its normalized 2097 receipt")
    return result


def known_roundtrip():
    from itertools import pairwise
    import cd2089_run as generator
    from cd2089_banks import GEOMETRY, tree_ok
    from dr2012_model import LENGTHS, encrypt, replay, support, trace
    from wl2011_cases import source_parts

    root, label, size = "cg2100-intake-20261129-v1", "known", 13
    geometry = read(GEOMETRY)
    source = read(generator.OUT / "PILOT_PLAN.json")["books"]["intake"]
    with patch.object(generator, "check", check):
        plain, detail = generator.draw_plain(source, root, label, geometry, source_parts(geometry))
        key, glyphs, draws = generator.draw_cipher(plain, root, label, size)
    assert support(key) == size and trace(key, glyphs) == plain
    assert replay(key, plain, glyphs) == LENGTHS and encrypt(key, plain) == glyphs
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    repeats = sum(a == b for body in glyphs for a, b in pairwise(body))
    assert repeats == 0
    path = WORK / "known_roundtrip.json"
    write(path, dict(root=root, label=label, size=size, source=detail, key=key,
                     plaintext=plain, ciphertext=glyphs, move_draws=draws))
    return dict(receipt=pin(path), size=size, bodies=len(LENGTHS), cells=sum(LENGTHS), doubles=repeats)


def intake():
    begin("STAGE0")
    builds = rebuild()
    checkpoint("STAGE0_BUILD", status="PASS", **builds)
    replay = replay_d2()
    known = known_roundtrip()
    checkpoint("STAGE0", status="PASS", builds=pin(OUT / "STAGE0_BUILD.json"),
               replay=pin(OUT / "D2_REPLAY.json"), replay_outcome=replay["observed"], known=known)


def initialize():
    environment(WORK / "tmp")
    interruptible()
