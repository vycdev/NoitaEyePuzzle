"""Task-local clock, frozen reader execution, and replay for synthetic sheets."""

from datetime import datetime
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/panel30_2020_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
SB = ROOT / "results/symbreak_2005_20261128"
DR = ROOT / "results/deckready_2012_20261128"
SJ = ROOT / "results/seedjoin_1999_20261128"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
START = OUT / "START.json"
HARD = 12600
RESERVE = 150
EXE = BUILD / "co2012-v1"
MODELS = [BUILD / f"{language}.lm" for language in ("en", "fi")]

environment(WORK / "tmp")

# The archived runner configures its temp directory at import. Redirect that
# initialization as well as its reader assets to the task's own generated area.
with patch.object(runtime, "environment", lambda _: None):
    import dr2012_run as co
import sb2005_run as js
from dr2012_model import SPACE, encrypt, make_key, replay, support
from jc1962_cases import replay as replay_join
from jl1966_cases import at_zero, score
from sj1999_run import copied_packet
from sz1996_practice import digest
from ws1993_cases import separator_key


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=45)


def init(start_utc):
    if START.exists():
        return
    elapsed = time.time() - datetime.fromisoformat(start_utc).timestamp()
    write(START, dict(utc=start_utc, start_awake=awake() - elapsed, hard_awake_seconds=HARD,
                      clock="macOS CLOCK_UPTIME_RAW", head=git("rev-parse", "HEAD").decode().strip()))


def hard_deadline():
    return read(START)["start_awake"] + HARD


def deadline():
    return hard_deadline() - RESERVE


def checkpoint(name, status, **details):
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - read(START)["start_awake"], 3),
               hard_remaining_seconds=round(hard_deadline() - awake(), 3), **details)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def check():
    if awake() >= deadline():
        raise TimeoutError("Measured awake deadline less the closeout reserve")


def begin(name):
    check()
    free_disk()
    checkpoint(f"{name}_START", "RUNNING", work_deadline_awake=deadline())


def configure_readers():
    js.BUILD = BUILD
    co.EXE = EXE
    co.lm = dict(zip(("en", "fi"), MODELS, strict=True)).__getitem__
    co.deadline = deadline


def archive_a():
    row = read(SB / "STAGE3_K30.json")["cases"]["js2005-v1/FI2"]
    for field in ("input", "witnesses"):
        verify(row[field], LANE1 / row[field]["path"])
    answer = read(SB / "FREEZE.json")["answers"]["FI2"]
    verify(answer, LANE1 / answer["path"])
    return row, answer


def archive_b(tag):
    seal = read(DR / "STAGE3_SEAL.json")["cases"][tag]
    answer = DR / "generated/stage3/evaluator" / f"{tag}.json"
    assert digest(read(answer)) == seal["answer_sha256"]
    return seal, answer


def rebuild():
    old_a, old_b = read(SB / "FREEZE.json"), read(DR / "FREEZE.json")
    source = {item["path"]: item for item in old_a["source"] + old_b["source_pins"]}
    for item in source.values():
        verify(item)
    verify(old_a["backend_binary"])
    BUILD.mkdir(parents=True, exist_ok=True)
    launcher = BUILD / "js2005-v1"
    library = BUILD / "mf1956_vm.dylib"
    original_launch = BUILD / "jl1966_limit"
    install_name = LANE1 / "results/joinlow_1966_20261128/generated/mf1956_vm.dylib"
    commands = [
        ["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(original_launch)],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
         f"-Wl,-install_name,{install_name}", "-o", str(library)],
        [*old_b["build"], str(ROOT / "scripts/dr2012_v1.cpp"), "-o", str(EXE)],
    ]
    for command in commands:
        check()
        subprocess.run(command, check=True, timeout=60)
    original_launch.replace(launcher)
    binaries = {}
    for name, path in (("launcher", launcher), ("guard", library)):
        archived = old_a["build"][name]
        verify(archived, LANE1 / archived["path"])
        binaries[name] = verify(archived, path)
    verify(old_b["executable"])
    binaries["co2012"] = verify(old_b["executable"], EXE)
    models = []
    for item, path in zip((old_b["models"]["en"], old_b["models"]["fi"]), MODELS, strict=True):
        shutil.copyfile(ROOT / verify(item)["path"], path)
        models.append(verify(item, path))
    return dict(commands=commands, source_pins=list(source.values()), backend=old_a["backend_binary"],
                binaries=binaries, models=models,
                byte_matches=dict(launcher=binaries["launcher"]["sha256"] == old_a["build"]["launcher"]["sha256"],
                                  guard=binaries["guard"]["sha256"] == old_a["build"]["guard"]["sha256"],
                                  co2012=binaries["co2012"]["sha256"] == old_b["executable"]["sha256"]))


def replay_b_path(case, output, budget, selected):
    stats, exact, best = co.unpack(output, case["key"]["advance"])
    stats["max_coverage"] = best["coverage"] if best else 0
    stats["coverage_size"] = support(best["key"]) if best else None
    stats["legal_keys"] = len(exact)
    is_plant = case["role"] == "plant"
    if is_plant:
        replay(case["key"], case["plain"], case["glyphs"])
        stats["planted_size"] = support(case["key"])
    last_time, last_score = 0, -float("inf")
    for witness in exact:
        assert witness["coverage"] == 1027 and witness["size"] == support(witness["key"])
        assert last_time <= witness["cpu_s"] <= budget and last_score < witness["model_bits"]
        last_time, last_score = witness["cpu_s"], witness["model_bits"]
        plain = co.verify_witness(witness["key"], case)
        stats.setdefault("first_legal_cpu_seconds", last_time)
        if is_plant:
            correct, differences = co.agreement(plain, case["plain"])
            qualifies = correct >= 1007 and witness["size"] == stats["planted_size"]
            if qualifies:
                stats.setdefault("first_read_cpu_seconds", last_time)
            stats.update(read=qualifies, correct_characters=correct, certified_differences=differences)
    if exact:
        last = exact[-1]
        write(selected, dict(key=last["key"], plaintext=plain))
        stats.update(recovered_size=last["size"], selected=pin(selected), selected_cpu_seconds=last_time,
                     replayed_bodies=9)
    return stats


def intake():
    begin("STAGE0")
    try:
        builds = rebuild()
        checkpoint("STAGE0_BUILD", "REBUILT", **builds)
        configure_readers()
        toys = {}
        for size in (22, 35):
            check()
            rng = Random(202000 + size)
            for _ in range(1000):
                reset, moves, sites = separator_key(rng.getrandbits(64), rng.getrandbits(64), size)
                key = make_key(reset, rng.randrange(1, 83), sites, moves[SPACE])
                if co.toy_expected_legal(key):
                    break
            else:
                raise RuntimeError(f"No legal toy of size {size}")
            plain = [[rng.randrange(SPACE), SPACE, rng.randrange(SPACE), SPACE, rng.randrange(SPACE)]
                     for _ in range(9)]
            glyphs = encrypt(key, plain)
            assert co.native_known(key, glyphs) == co.brute_decode(key, glyphs) == plain
            replay(key, plain, glyphs)
            toys[size] = dict(bodies=9, cells=45, support=support(key), cipher_sha256=digest(glyphs))

        archive, answer = archive_a()
        a = WORK / "intake/A"
        path = copied_packet(a, read(LANE1 / archive["input"]["path"]))
        assert replay_join(at_zero(read(path)), read(LANE1 / archive["witnesses"]["path"])[0]) == 9
        answer_dir = WORK / "intake/evaluator"
        answer_dir.mkdir(exist_ok=True)
        shutil.copyfile(LANE1 / answer["path"], answer_dir / "FI2-answer.json")
        a_result = js.run_jobs({"FI2": (js.NEW, path)}, deadline(), 1800)["FI2"]
        score(a_result, "FI2", answer_dir, threshold=98)
        assert a_result["status"] == "KEY" and a_result["correct_characters"] == 1027
        assert a_result["reencrypted_messages"] == 9
        assert a_result["witnesses"]["sha256"] == archive["witnesses"]["sha256"]
        checkpoint("STAGE0_A", "PASS", archived_witness=archive["witnesses"], replay=a_result)

        check()
        seal, answer_path = archive_b("en1")
        case = read(answer_path)
        b = WORK / "intake/B"
        b.mkdir(parents=True, exist_ok=True)
        incoming, output, log = (b / f"replay.{suffix}" for suffix in ("in", "out", "log"))
        original = ROOT / verify(seal["input"])["path"]
        incoming.write_text(co.wire(case["glyphs"], case["key"], 1200, seal["search_seed"]))
        assert incoming.read_text().splitlines()[1:] == original.read_text().splitlines()[1:]
        original_out = ROOT / verify(seal["output"])["path"]
        expected = replay_b_path(case, original_out, 1200, b / "archived-selected.json")
        co.run_workers([("archive-en1", incoming, output, log)])
        replayed = replay_b_path(case, output, 1200, b / "replay-selected.json")
        assert expected["read"] and replayed["read"] and replayed["replayed_bodies"] == 9
        identical = expected["selected"]["sha256"] == replayed["selected"]["sha256"]
        assert builds["byte_matches"]["co2012"] or identical
        checkpoint("STAGE0", "PASS", builds=builds["byte_matches"], toys=toys,
                   archived_a_witness_identical=True, archived_b_selected_identical=identical,
                   archived_b=expected, rebuilt_b=replayed, a=pin(OUT / "STAGE0_A.json"))
    except Exception as error:
        checkpoint("STAGE0", "FAIL", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    runtime.interruptible()
    init(sys.argv[1])
    intake()
