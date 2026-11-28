"""Rebuild, checkpoint, and profile the Separator16 practice solver."""
from collections import Counter
from datetime import datetime
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

from cl1985_pilot import COHORTS, NativeDeck, deck, full_assignment, proposal_samples
import cl1985_search as learned
from cl1985_run import OUT as OLD, practice
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from sb1982_pilot import grade_branch
from sb1982_run import make_packet
from su1981_run import COMPILE, case_paths, command, grade, move_support, support_packet

OUT = ROOT / "results/fastcheck_1987_20261128"
WORK = OUT / "generated"
LAUNCHER = OLD / "generated/cl1985-limit"
FAST = WORK / "fc1987-v1"
FAST_LIB = WORK / "fc1987-v1.dylib"
REFERENCE = WORK / "cl1985-native.dylib"
GIB = 1 << 30


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    write(OUT / f"{name}.json",
          dict(utc=utc(), awake_seconds=round(elapsed, 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields))
    print(name, fields.get("status"), round(elapsed, 3), flush=True)


def begin(stage, seconds):
    name = f"STAGE{stage}_START"
    previous = read(OUT / f"{name}.json")
    if previous is not None:
        end = previous["deadline_awake"]
    else:
        start = read(OUT / "START.json")["start_awake"]
        end = min(start + 10800, (awake() if stage else start) + seconds)
        checkpoint(name, status="RUNNING", deadline_awake=end)
    remaining(end)
    return end


def remaining(end):
    free_disk()
    if (left := end - awake()) <= 0:
        raise TimeoutError("Awake stage deadline reached")
    return left


def launch(args, end, cap, **kwargs):
    return subprocess.run([LAUNCHER, str(5 * GIB), str(cap), *args], cwd=ROOT,
                          timeout=remaining(end), check=True, **kwargs)


def compile_native(source, binary, end, *flags):
    launch([shutil.which(COMPILE[0]), *COMPILE[1:], *flags, source, "-o", binary],
           end, 120)


def intake(start_utc):
    started = datetime.fromisoformat(start_utc).timestamp()
    free = free_disk()
    write(OUT / "START.json", dict(utc=start_utc, start_awake=awake() - (time.time() - started),
                                  hard_awake_seconds=10800, free_bytes=free,
                                  memory_limit_bytes=5 * GIB, max_workers=2))
    end = begin(0, 900)
    builds, cases, profile = {}, {}, {}
    try:
        archive = read(OLD / "STAGE0.json")
        search = read(OLD / "SEARCH_FREEZE_R2.json")
        verify(archive["launcher"], LAUNCHER)
        compiler = shutil.which(COMPILE[0])
        version = launch([compiler, "--version"], end, 10, capture_output=True, text=True).stdout
        origin = launch([shutil.which("git"), "rev-parse", "origin/main"], end, 20,
                        capture_output=True, text=True).stdout.strip()
        for name in ("sb1982_v1.cpp", "su1981_v1.cpp", "cl1985_native.cpp"):
            source = ROOT / "scripts" / name
            blob = launch([shutil.which("git"), "show", f"{origin}:scripts/{name}"], end, 20,
                          capture_output=True).stdout
            assert source.read_bytes() == blob, name
        for name, row in archive["builds"].items():
            binary = WORK / name
            source = ROOT / verify(row["source"])["path"]
            compile_native(source, binary, end)
            builds[name] = verify(row["pin"], binary)
        native = search["native"]
        compile_native(ROOT / "scripts/cl1985_native.cpp", REFERENCE, end, "-dynamiclib",
                       f"-Wl,-install_name,{ROOT / native['path']}")
        builds[REFERENCE.name] = verify(native, REFERENCE)
        for tag, row in archive["cases"].items():
            paths = case_paths(WORK / "intake" / tag)
            original = ROOT / row["keys"]["path"]
            verify(row["keys"], original)
            shutil.copyfile(original.with_name("input.txt"), paths["wire"])
            shutil.copyfile(original.with_name("input.json"), paths["input"])
            supplied = tag.startswith("su-")
            binary = WORK / ("su1981-v1" if supplied else "sb1982-v1")
            with paths["errors"].open("w") as log:
                launch(command(binary, paths, 120, end, 1), end, 125, stderr=log)
            receipt = read(paths["receipt"])
            assert receipt["status"] == row["status"] and receipt["nodes"] == row["nodes"]
            result = dict(status=receipt["status"], cpu_seconds=receipt["cpu_seconds"],
                          nodes=receipt["nodes"], witness=verify(row["keys"], paths["keys"]))
            if row["grade"] is not None:
                label = tag.split("-")[1 if supplied else 0]
                packet, answer = practice(label)
                args = packet["ciphertext"], answer["plaintext"], packet["n"], packet["a"]
                if supplied:
                    _, truth = support_packet(*args, move_support(answer["separator_row"]),
                                              24, "pattern")
                else:
                    _, truth = make_packet(*args, 16, 24, "pattern")
                best = (grade if supplied else grade_branch)(paths, truth)["best"]
                assert best["correct"] == 1027 and best["reencrypted_messages"] == 9
                result.update(correct=1027, reencrypted_messages=9)
            cases[tag] = result
        pilot = read(OLD / "STAGE1.json")["cohorts"]
        with patch.object(learned, "LIBRARY", REFERENCE):
            native_check = learned.LocalNative(time.process_time() + 120, end)
        for label in COHORTS:
            packet, support, _, _ = deck(label)
            native_deck = NativeDeck(packet, WORK / "profile" / label, end)
            archive_rows = pilot[label]["cases"]
            phases, counts, outcomes = Counter(), Counter(), Counter()
            total = 0
            probes = list(proposal_samples(label, 83, support))
            assert [list(cards) for _, cards in probes] == [r["support"] for r in archive_rows]
            queries = [(full_assignment(83, cards), 10) for _, cards in probes]
            queries += [(row["core"], 3) for row in archive_rows if "core" in row]
            with patch("cl1985_pilot.native_check", native_check):
                for literals, cap in queries:
                    receipt = native_deck.check(literals, cap)
                    phases.update(receipt["phase_cpu_seconds"])
                    counts.update({key: receipt[key] for key in
                                   ("glyph_passes", "rounds", "nodes", "tree_cells")})
                    outcomes[receipt["status"]] += 1
                    total += receipt["cpu_seconds"]
            profile[label] = dict(queries=len(queries), total_cpu=total, phase_cpu=dict(phases),
                                  counts=dict(counts), outcomes=dict(outcomes),
                                  glyph_fraction=phases["glyph_paths"] / total)
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error), builds=builds, cases=cases,
                   profile=profile)
        raise
    checkpoint("STAGE0", status="PASS", origin=origin, compiler=version, builds=builds,
               cases=cases, profile=profile)


if __name__ == "__main__":
    environment(WORK / "cache")
    intake(sys.argv[1])
