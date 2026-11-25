"""Run the conditional ciphertext-only copy-window pilot and checkpoint each stage."""

from itertools import combinations, permutations
from math import factorial, prod
from pathlib import Path
from random import Random
import resource
import subprocess
import sys

import ft1578_runtime as rt
from fm1577_common import encrypt, legal
from ls1748_data import readers
from zr1750_data import catalogues, native_input

from cz1759_model import arrows
from cz1759_packets import GEOMETRY, OUT, WORK, cohort, load, replay, seed
from cz1759_sources import select

MEMORY = 5 << 30
BIN = WORK / "bin"
RUNS = WORK / "runs"
CLOSEOUT = 180


def checkpoint(name, **fields):
    start = rt.read(OUT / "START.json")
    elapsed = rt.awake() - start["start_awake"]
    assert elapsed < start["hard_awake_seconds"]
    row = dict(utc=rt.utc(), awake_seconds=round(elapsed, 3), **fields)
    rt.write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), row["awake_seconds"], flush=True)


def deadline():
    start = rt.read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - CLOSEOUT


def remaining():
    seconds = deadline() - rt.awake()
    if seconds <= 0:
        raise TimeoutError("The three-hour task clock has reached its closeout reserve")
    return seconds


def invoke(command, **options):
    return subprocess.run(command, cwd=rt.ROOT, check=True, timeout=remaining(), **options)


def build():
    BIN.mkdir(exist_ok=True)
    for command in (
        ["clang", "-O2", "scripts/sh1723_footprint.c", "-o", BIN / "footprint"],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_footprint.c",
         "-o", BIN / "footprint.dylib"],
        ["clang++", "-O3", "-std=c++17", "-dynamiclib", "scripts/eg1279_detect.cpp",
         "-o", BIN / "detect.dylib"],
        ["clang++", "-O3", "-std=c++17", "scripts/zr1750_brute.cpp", "-o", BIN / "brute"],
    ):
        invoke(command)


def child(label, cpu, command):
    free = rt.free_disk()
    began = rt.awake()
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    log = RUNS / f"{label}.log"
    with log.open("w") as stream:
        result = subprocess.run([BIN / "footprint", str(MEMORY), str(cpu), *command],
                                cwd=rt.ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                timeout=remaining())
    final = resource.getrusage(resource.RUSAGE_CHILDREN)
    timing = dict(cpu_seconds=round(final.ru_utime - usage.ru_utime
                                   + final.ru_stime - usage.ru_stime, 6),
                  awake_seconds=round(rt.awake() - began, 6), free_bytes=free,
                  requested_footprint_bytes=MEMORY, returncode=result.returncode)
    assert result.returncode == 0, (label, timing, log)
    return timing


def worker(label, mode, *paths, cpu=120):
    out = RUNS / f"{label}.json"
    timing = child(label, cpu, [sys.executable, "-B", rt.ROOT / "scripts/cz1759_worker.py",
                               BIN / "footprint.dylib", str(MEMORY), mode, out, *paths])
    assert f"FOOTPRINT_ACTIVE {MEMORY}" in (RUNS / f"{label}.log").read_text()
    return rt.read(out), timing


def tiny_control(n):
    sites = readers(n)
    a = len(sites)
    rng = Random(seed(f"tiny/{n}"))
    banks = catalogues(n, tuple(sites))
    for x, bank in enumerate(banks):
        exact = {row for row in permutations(range(n)) if legal(row, x, sites, "L1249", n)}
        assert set(bank) == exact and len(bank) == len(exact)
    reset = rng.sample(range(n), n)
    rows = [list(rng.choice(bank)) for bank in banks]
    text = [[x] + [rng.randrange(a) for _ in range(11 + x)] for x in range(a)]
    text[1][3:8] = text[0][2:7]
    expected_windows = [(0, 2, 1, 3, 5)]
    cipher = encrypt(text, reset, rows, sites)
    packet = dict(n=n, sites=sites, ciphertext=cipher)
    truth = dict(q=reset, T=rows, plaintext=text)
    replay(packet, truth, "plant")
    label = f"tiny-{n}"
    public, answer, win, bad, native, bank_file, oracle = [
        WORK / "packets" / f"{label}.{suffix}" for suffix in
        ("packet.json", "key.json", "windows.json", "false.json", "input", "banks", "brute.bin")
    ]
    for path, content in ((public, packet), (answer, truth), (win, expected_windows)):
        rt.write(path, content)
    native_input(packet, native)
    with bank_file.open("w") as stream:
        for bank in banks:
            print(len(bank), file=stream)
            for row in bank:
                print(*row, file=stream)
    timing = child(f"{label}-oracle", 120, [BIN / "brute", native, bank_file, oracle])
    total, key_count = map(int, (RUNS / f"{label}-oracle.log").read_text().splitlines()[-1].split())
    assert total == factorial(n) * prod(map(len, banks))
    check, cpu = worker(label, "exactness", public, win, oracle, answer, "true")
    assert check[0]["keys"] == key_count
    row = dict(cards=n, seed=seed(f"tiny/{n}"), candidates=total, oracle=timing,
               exactness=check, worker=cpu, packet=rt.pin(public), key=rt.pin(answer),
               windows=rt.pin(win), oracle_keys=rt.pin(oracle))
    if n == 5:
        for i, j in combinations(range(a), 2):
            for s in range(len(text[i]) - 2):
                for t in range(len(text[j]) - 2):
                    candidate = (i, s, j, t, 3)
                    pairs = arrows(cipher, candidate)
                    if (len(dict(pairs)) == len({h for _, h in pairs}) == len(pairs)
                            and text[i][s:s + 3] != text[j][t:t + 3]):
                        rt.write(bad, [candidate])
                        wrong, elapsed = worker(f"{label}-false", "exactness",
                                                public, bad, oracle, answer, "false")
                        row.update(false_isomorph=dict(windows=rt.pin(bad), exactness=wrong, worker=elapsed))
                        return row
        raise AssertionError("Expected a false ciphertext isomorph for the negative control")
    return row


def setup():
    rt.environment(WORK / "cache")
    RUNS.mkdir(exist_ok=True)
    (WORK / "packets").mkdir(exist_ok=True)


def prepare():
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=rt.free_disk(), stage_deadline_awake=deadline())
    build()
    if not (OUT / "SOURCES.json").exists():
        ref = invoke(["git", "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
        rt.write(OUT / "SOURCES.json", select(WORK / "sources", ref))
    if not (OUT / "PROTOCOL.json").exists():
        paths = [GEOMETRY, OUT / "SOURCES.json", *(rt.ROOT / "scripts").glob("cz1759_*.py")]
        paths += [rt.ROOT / "scripts" / name for name in
                  ("eg1279_detect.cpp", "eg1279_generator.py", "cr1413_common.py",
                   "ls1748_data.py", "zr1750_brute.cpp", "zr1750_data.py",
                   "rs1752_solver.py", "jp1746_model.py", "c83_1754_packets.py",
                   "sh1723_footprint.c", "fm1577_common.py")]
        checkpoint("PROTOCOL", files=[rt.pin(p) for p in sorted(paths)],
                   source="Fresh middle-half coded-prose slices; exact opening tree and all 18 literal copies",
                   detection="Core751 maximal matching patterns; an overlap of at least 24 cells on the same alignment matches a nominal parent. Every hit supplies one exact copy constraint.",
                   stage0="Stop on any rejected plant or mismatched replay. No detector resampling or truth-based filtering.",
                   stage1="1752 bit encoding with all prefixes in both arms. Measure selector domains at root unit propagation; five-fold reduction on at least two plants, with all planted rows surviving.",
                   stage2="600 worker CPU seconds per arm/case if admitted; at least 98% correct with exact 9-message L1249 re-encryption. Near/far graded separately.",
                   footprint_limit_bytes=MEMORY, disk_floor_bytes=rt.DISK_FLOOR, workers=1)
    books = rt.read(OUT / "SOURCES.json")["books"]
    records, seven = cohort(9, books)
    checkpoint("PACKETS", status="REPLAYED", cases=records, seven=seven)
    return records, seven


def stage0():
    records, seven = prepare()
    tiny = []
    for cards in (5, 6, 7):
        tiny.append(tiny_control(cards))
        checkpoint("TINY", status="PASS", cases=tiny)
    membership_results = []
    for row in [r for r in records if r["kind"] == "plant"] + [seven]:
        label = row["label"]
        result, timing = worker(f"{label}-membership", "membership", *(
            rt.ROOT / row[f]["path"] for f in ("packet", "detected", "key")))
        assert result["without"]["admitted"]
        conflict = bool(row["detector_key_conflicts"])
        assert result["with_windows"]["admitted"] != conflict
        membership_results.append(dict(label=label, **result, worker=timing))
    seven_planted = RUNS / "7-known.planted.json"
    rt.write(seven_planted, load(seven["windows"])["planted"])
    known, timing = worker("7-known-planted", "membership",
                           rt.ROOT / seven["packet"]["path"], seven_planted,
                           rt.ROOT / seven["key"]["path"])
    assert known["without"]["admitted"] and known["with_windows"]["admitted"]
    rejected = [r["label"] for r in membership_results if not r["with_windows"]["admitted"]]
    checkpoint("STAGE0", status="STOP" if rejected else "PASS", rejected_plants=rejected,
               tiny=[r["cards"] for r in tiny], memberships=membership_results,
               seven_planted_windows=dict(**known, worker=timing))
    return not rejected


def stage1():
    assert rt.read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", free_bytes=rt.free_disk())
    receipts = []
    for row in rt.read(OUT / "PACKETS.json")["cases"]:
        label = row["label"]
        result, timing = worker(f"{label}-root", "root", *(
            rt.ROOT / row[f]["path"] for f in ("packet", "detected")))
        packet = load(row["packet"])
        banks = catalogues(packet["n"], tuple(packet["sites"]))
        dominant = max(range(len(banks)), key=lambda x: len(banks[x]))
        for arm in result.values():
            domains = arm.pop("domains")
            if row["kind"] == "plant":
                key = load(row["key"])
                chosen = [bank.index(tuple(move)) for bank, move in zip(banks, key["T"], strict=True)]
                assert domains is not None and all(i in d for i, d in zip(chosen, domains, strict=True))
                arm["planted_rows_survived"] = True
            arm["bank_sizes"] = [len(x) for x in domains] if domains is not None else [0] * len(banks)
            arm["dominant_rows"] = arm["bank_sizes"][dominant]
        receipts.append(dict(label=label, kind=row["kind"], dominant_letter=dominant,
                             worker=timing, **result))
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=receipts)
    pass_count = sum(row["kind"] == "plant" and row["without"]["dominant_rows"] >=
                     5 * row["with_windows"]["dominant_rows"] for row in receipts)
    checkpoint("STAGE1", status="PASS" if pass_count >= 2 else "STOP",
               fivefold_plants=pass_count, cases=receipts)
    return pass_count >= 2


def main():
    setup()
    if not (OUT / "STAGE0.json").exists():
        stage0()
    if rt.read(OUT / "STAGE0.json")["status"] == "PASS":
        stage1()


if __name__ == "__main__":
    main()
