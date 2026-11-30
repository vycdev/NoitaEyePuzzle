"""Rebuild the frozen engine and replay a certified synthetic P37 key."""

import os
import shutil
import subprocess
from unittest.mock import patch

import pysolvers
import wp2110_engine as proof
from dr2012_model import LENGTHS, encrypt, replay, trace
from ec2122_common import BUILD, FROZEN, LANE1, OUT, ROOT, WORK, awake, begin, check, checkpoint, input_p37, p37, setup, toy
from ft1578_runtime import pin, read, verify
from pr2113_p37 import check_pin, file_pins
from wp2110_base import macho_payload


def command(args, deadline, cwd=ROOT):
    check(deadline)
    with (WORK / "build.log").open("ab") as log:
        subprocess.run(args, cwd=cwd, check=True, stdout=log, stderr=subprocess.STDOUT,
                       timeout=deadline - awake())


def rebuild(plan, prereg, deadline):
    BUILD.mkdir(exist_ok=True)
    sat_spec, checker_spec, archive, checker_source = prereg["builds"]
    source = BUILD / "lrat-trim.c"
    shutil.copyfile(ROOT / checker_source["path"], source)
    package = BUILD / "cadical-rel-2.1.3"
    checker = BUILD / "lrat-trim"
    if not (package / "build/cadical").is_file():
        command(["tar", "-xf", str(ROOT / archive["path"]), "-C", str(BUILD)], deadline)
        command(["./configure"], deadline, package)
        command(["make", "-j1"], deadline, package)
    command(["clang", "-O3", str(source), "-o", str(checker)], deadline)
    sat = package / "build/cadical"
    assert subprocess.check_output([sat, "--version"], timeout=10) == b"2.1.3\n"
    checker_same = macho_payload(checker) == macho_payload(ROOT / checker_spec["path"])
    assert checker_same
    install_name = LANE1 / "results/joinlow_1966_20261128/generated/mf1956_vm.dylib"
    command(["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(BUILD / "jl1966_limit")], deadline)
    (BUILD / "jl1966_limit").replace(BUILD / "js2005-v1")
    command(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
             f"-Wl,-install_name,{install_name}", "-o", str(BUILD / "mf1956_vm.dylib")], deadline)
    for record in plan["portable_reader_builds"]:
        assert macho_payload(BUILD / os.path.basename(record["path"])) == macho_payload(
            ROOT / check_pin(record)["path"])
    return dict(solver=pin(sat), checker=pin(checker), reader=[
        pin(BUILD / name) for name in ("js2005-v1", "mf1956_vm.dylib")],
        checker_payload_match=checker_same,
        solver_payload_match=macho_payload(sat) == macho_payload(ROOT / sat_spec["path"]))


def intake():
    deadline = begin(0)
    try:
        plan = read(FROZEN / "P37_FREEZE.json")
        seal = read(FROZEN / "P37_PACKETS.json")
        prereg = read(FROZEN / "PREREG.json")
        # Check source, binary, and synthetic packet pins. The archived Eye
        # pricing bank and the evaluator are outside this verification scope.
        candidates = (plan["sources"], plan["portable_reader_builds"], plan["reader"],
                      plan["books"], seal["packets"], seal["protocol"], prereg["builds"])
        checked = {}
        for spec in file_pins(list(candidates)):
            check(deadline)
            checked[spec["path"]] = check_pin(spec)
        verify(plan["rule"]["portfolio_backend"], pysolvers.__file__)
        built = rebuild(plan, prereg, deadline)
        case, key = toy(212200)
        with patch.multiple(proof, SAT=ROOT / built["solver"]["path"],
                            CHECKER=ROOT / built["checker"]["path"],
                            remaining=lambda: deadline - awake() + 180):
            test = proof.solve(case, WORK / "stage0-toy", 30, deadline, keep=False, known_key=key)
        assert test["status"] == "WITNESS"
        recovered = read(ROOT / verify(test["witness"])["path"])
        assert recovered["plaintext"] == key["plaintext"]
        packet = read(ROOT / verify(input_p37("FI2"))["path"])
        fi2 = p37()["FI2"]
        witness = read(ROOT / verify(fi2["recovery_certificate"])["path"])
        assert fi2["correct"] == sum(LENGTHS) and fi2["true_size"] == fi2["chosen_size"]
        assert replay(witness["key"], witness["plaintext"], packet["ciphertext"]) == LENGTHS
        assert encrypt(witness["key"], witness["plaintext"]) == packet["ciphertext"]
        assert trace(witness["key"], packet["ciphertext"]) == witness["plaintext"]
        check(deadline)
        checkpoint("STAGE0", status="PASS", pinned_sources=len(plan["sources"]),
                   pins=list(checked.values()), build=built, toy=dict(seed=212200, width=3,
                   cells=sum(map(len, recovered["plaintext"])), cpu_s=test["cpu_s"]),
                   fi2=dict(cells=sum(LENGTHS), bodies=len(LENGTHS), key=fi2["recovery_certificate"]))
    except Exception as error:
        checkpoint("STAGE0", status="STOPPED", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    setup()
    intake()
