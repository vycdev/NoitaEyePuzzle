"""Rebuild and audit the native Separator16 explanation experiment."""
from collections import Counter
from datetime import datetime
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

from cc1976_run import check_witness
from cl1985_pilot import BINARY, NativeDeck, deck, full_assignment
import fc1987_build as archived
from fc1987_oracle import RootCheck, local, write_query
from fc1987_run import LAUNCHER, OUT as HISTORY, remaining
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from su1981_run import COMPILE, case_paths

OUT = ROOT / "results/explainrefute_1990_20261128"
WORK = OUT / "generated"
SCRIPTS = ROOT / "scripts"
FAST = WORK / "fc1987-v1.dylib"
REFERENCE_ROOT = WORK / "fc1987-reference-probe.dylib"
EXPLAIN = WORK / "ex1990-v1.dylib"
DECKS = ("EN1", "FI1")
START = OUT / "START.json"


def checkpoint(name, **fields):
    record = dict(utc=utc(), awake_seconds=round(awake() - read(START)["start_awake"], 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", record)
    print(name, fields.get("status"), record["awake_seconds"], flush=True)
    return record


def begin(stage, allowance):
    path = OUT / f"STAGE{stage}_START.json"
    start = read(START)["start_awake"]
    if not path.exists():
        deadline = min(start + 10800, (start if stage == 0 else awake()) + allowance)
        checkpoint(path.stem, status="RUNNING", deadline_awake=deadline)
    end = read(path)["deadline_awake"]
    remaining(end)
    return end


def launch(args, end, cap=120, **kwargs):
    free_disk()
    return subprocess.run([LAUNCHER, str(5 << 30), str(cap), *args], cwd=ROOT,
                          timeout=remaining(end), check=True, **kwargs)


def compile_native(source, binary, end, *flags):
    launch([shutil.which(COMPILE[0]), *COMPILE[1:], *flags, source, "-o", binary], end)


def git(end, *args):
    return launch([shutil.which("git"), *args], end, capture_output=True).stdout


def with_install_name(spec):
    return f"-Wl,-install_name,{ROOT / spec['path']}"


def intake(start_utc):
    started = datetime.fromisoformat(start_utc).timestamp()
    if not START.exists():
        write(START, dict(utc=start_utc, start_awake=awake() - (time.time() - started),
                          hard_awake_seconds=10800, memory_limit_bytes=5 << 30,
                          disk_floor_bytes=6 << 30, max_workers=2, free_bytes=free_disk()))
    end = begin(0, 900)
    builds, cases, queries, mismatches = {}, {}, {}, 0
    try:
        origin = git(end, "rev-parse", "origin/main").decode().strip()
        for name in ("sb1982_v1.cpp", "cl1985_native.cpp", "fc1987_build.py",
                     "fc1987_api.hpp", "fc1987_paths.hpp", "fc1987_probe.hpp", "fc1987_reuse.hpp"):
            assert (SCRIPTS / name).read_bytes() == git(end, "show", f"{origin}:scripts/{name}"), name
        old = read(HISTORY / "ORACLE.json")
        retained = read(HISTORY / "RETAINED.json")
        pins = {Path(file["path"]).name: file for file in old["builds"]}
        for name in ("fc1987-v1", "fc1987-v1.dylib"):
            assert pins[name] in retained["files"]
        native = read(ROOT / "results/corelearn_1985_20261128/SEARCH_FREEZE_R2.json")["native"]
        assert native["sha256"] == read(HISTORY / "STAGE0.json")["builds"]["cl1985-native.dylib"]["sha256"]
        pins["cl1985-native.dylib"] = native
        with patch.object(archived, "WORK", WORK):
            fast = archived.materialize(True, True)
            ref = archived.materialize(False, True)
        for name, source, flags in (
            ("fc1987-v1", fast, ()),
            (FAST.name, fast, ("-dynamiclib", "-DFC_PROBE", "-DFC_FAST")),
            (REFERENCE_ROOT.name, ref, ("-dynamiclib", "-DFC_PROBE")),
            ("cl1985-native.dylib", SCRIPTS / "cl1985_native.cpp", ("-dynamiclib",)),
        ):
            if "-dynamiclib" in flags:
                flags += (with_install_name(pins[name]),)
            compile_native(source, WORK / name, end, "-I", SCRIPTS, *flags)
            builds[name] = verify(pins[name], WORK / name)
        checker = local(FAST, end)
        for label in DECKS:
            packet, support, truth, _ = deck(label)
            base = NativeDeck(packet, WORK / "intake" / label, end)
            paths = write_query(base, full_assignment(83, support), case_paths(base.folder / "true"))
            write(paths["input"], packet)
            run = checker(BINARY, paths, 10, end, 1)
            witness = read(paths["keys"])
            check_witness(packet, witness, set())
            from sb1982_pilot import grade_branch
            best = grade_branch(paths, truth)["best"]
            assert best["correct"] == 1027 and best["reencrypted_messages"] == 9
            assert hashlib.sha256(paths["keys"].read_bytes()).hexdigest() == old["panels"][label]["reads"][0]["key_sha256"]
            cases[label] = dict(status=run["status"], correct=1027, reencrypted_messages=9,
                                cpu_seconds=run["cpu_seconds"], witness=pin(paths["keys"]))
        roots = RootCheck(REFERENCE_ROOT), RootCheck(FAST)
        for label, panel in old["panels"].items():
            query_spec = verify(panel["query_set"])
            packet_spec = verify(panel["packet"])
            frozen_queries = read(ROOT / query_spec["path"])
            wire = (ROOT / packet_spec["path"]).read_text().splitlines(keepends=True)
            path = WORK / "intake" / f"{label}-query.txt"
            from sb1982_opening import coordinates
            series = hashlib.sha256()
            for kind, literals in frozen_queries[:125]:
                path.write_text("".join(wire[:4]) +
                                coordinates(sorted(x - 1 for x in literals if x > 0)) +
                                coordinates(sorted(-x - 1 for x in literals if x < 0)) +
                                "".join(wire[6:]))
                original, fast = [root(path, end, True) for root in roots]
                mismatches += original[:2] != fast[:2]
                assert original[:2] == fast[:2], (label, kind)
                series.update(bytes((fast[0],)) + fast[1])
            queries[label] = dict(count=125, prefix_sha256=series.hexdigest())
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error), builds=builds, cases=cases,
                   panels=queries, mismatches=mismatches)
        raise
    checkpoint("STAGE0", status="PASS", origin=origin, builds=builds, cases=cases,
               panels=queries, queries=500, mismatches=mismatches)


if __name__ == "__main__":
    environment(WORK / "cache")
    if sys.argv[1] == "intake":
        intake(sys.argv[2])
