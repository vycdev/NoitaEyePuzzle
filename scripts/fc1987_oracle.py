"""Check exact root state and physical keys before measuring either solver."""
from collections import Counter
import ctypes
import hashlib
from itertools import combinations
import json
import os
from random import Random
from statistics import median
import sys
import time
from unittest.mock import patch

from cc1976_run import check_witness
from cl1985_pilot import (COHORTS, FULL_CAP, NativeDeck, deck, full_assignment,
                          proposal_samples, refuted, require_freeze, shrink)
import cl1985_search as learned
from fc1987_build import REF_PROBE, build
from fc1987_run import (FAST, FAST_LIB, OLD, OUT, REFERENCE, ROOT, WORK, begin, checkpoint,
                        launch, remaining)
from ft1578_runtime import environment, pin, read, verify, write
from sb1982_opening import coordinates
from sb1982_run import make_packet
from sb1982_toys import make_toy, oracle
from su1981_run import case_paths, command

FREEZE = OUT / "SPEED_FREEZE.json"
QUERIES_PER_DECK = 2000
READ_REPEATS = 9
DECKS = ("EN1", "FI1")


class RootMismatch(Exception):
    pass


class RootCheck:
    def __init__(self, library):
        self.check = ctypes.CDLL(str(library)).fc1987_root
        self.check.argtypes = [ctypes.c_char_p, ctypes.c_double, ctypes.c_double,
                               ctypes.c_void_p, ctypes.POINTER(ctypes.c_double)]
        self.check.restype = ctypes.c_int

    def __call__(self, path, deadline, digest):
        sha = (ctypes.c_ubyte * 32)() if digest else None
        cpu = ctypes.c_double()
        verdict = self.check(os.fsencode(path), 10.0, deadline, sha, ctypes.byref(cpu))
        if verdict < 0:
            raise RuntimeError(f"Root check did not finish, return {verdict}")
        return verdict, bytes(sha) if digest else b"", cpu.value


def support_masks(rows):
    return [tuple(row["core"]) for row in rows if "core" in row]


def root_queries(label, support, seed):
    rng = Random(f"fc1987-v1/{seed}/{label}")
    inside = set(support)
    outside = sorted(set(range(83)) - inside)
    rows = [("reference", sorted(full_assignment(83, support)))]
    history = read(OLD / "STAGE1.json")["cohorts"][label]["cases"]
    cores = support_masks(history)
    if label in DECKS:
        for size in (0, 4, 8):
            archive = OLD / f"generated/ladder/{label}-s{size}/learned.jsonl"
            manifest = read(OLD / "RETAINED.json")["files"]
            archived = next(spec for spec in manifest if ROOT / spec["path"] == archive)
            verify(archived)
            cores += support_masks(map(json.loads, archive.read_text().splitlines()))
    for core in sorted(set(cores)):
        rows.append(("verify", list(core)))

    def draw(kind, count, generate):
        seen = {tuple(row) for _, row in rows}
        for _ in range(count):
            while True:
                choice = tuple(sorted(generate()))
                if choice not in seen:
                    break
            rows.append((kind, list(choice)))
            seen.add(choice)

    for distance in (1, 2):
        draw(f"bad{distance}", 350, lambda: full_assignment(
            83, inside - set(rng.sample(support, distance)) |
            set(rng.sample(outside, distance))))
    for size in (8, 12):
        draw(f"partial{size}", 300, lambda: [
            (p + 1) * (1 if (p in inside) ^ (rng.random() < 0.20) else -1)
            for p in rng.sample(range(83), size)])
    draw("uniform", QUERIES_PER_DECK - len(rows),
         lambda: full_assignment(83, rng.sample(range(83), 16)))
    assert len(rows) == QUERIES_PER_DECK
    rng.shuffle(rows)
    return rows


def write_query(check, literals, paths=None):
    paths = paths or check.scratch
    inside = sorted(lit - 1 for lit in literals if lit > 0)
    outside = sorted(-lit - 1 for lit in literals if lit < 0)
    paths["wire"].write_text(
        check.header + coordinates(inside) + coordinates(outside) + check.suffix)
    return paths


def local(library, end):
    with patch.object(learned, "LIBRARY", library):
        return learned.LocalNative(time.process_time() + remaining(end), end)


def compare_read(base, literals, native, end, folder, limit=1, cap=10):
    paths = case_paths(folder)
    write_query(base, literals, paths)
    rows = []
    for check in native:
        wall_cpu = time.process_time()
        receipt = check(learned.BINARY, paths, cap, end, limit)
        spent = time.process_time() - wall_cpu
        keys = paths["keys"].read_bytes()
        rows.append((receipt["status"], receipt["nodes"], keys, spent))
    old, new = rows
    if old[:3] != new[:3]:
        raise RootMismatch(f"Full check differs: {folder.name}, {old[:2]}, {new[:2]}")
    return rows


def verify_toys(end, seed):
    checked = Counter()
    native = local(REFERENCE, end), local(FAST_LIB, end)
    roots = RootCheck(REF_PROBE), RootCheck(FAST_LIB)
    for i in range(12):
        width = 2 + i % 3
        cipher, words, _, _, _ = make_toy(seed + i, width)
        packet, _ = make_packet(cipher, words, 6, 3, width, 2 + i % 6, "pattern")
        packet["sites"][-1] = 0
        keys = oracle(cipher, width, packet["crib"], {"all": (set(), set())}, end)["all"]
        expected = {key for key in keys if key[2][-1] == 0}
        base = NativeDeck(packet, WORK / "toy" / str(i), end)
        for j, support in enumerate([None, *combinations(range(6), width)]):
            literals = [] if support is None else sorted(full_assignment(6, support))
            wire = write_query(base, literals)["wire"]
            old, fast = [check(wire, end, True) for check in roots]
            if old[:2] != fast[:2]:
                raise RootMismatch(f"Toy root {i}/{support}")
            (_, _, found, _), _ = compare_read(base, literals, native, end,
                                              base.folder / f"read-{j}", limit=0, cap=5)
            actual = set()
            for line in found.splitlines():
                key = json.loads(line)
                check_witness(packet, key, set())
                actual.add(tuple(tuple(key[field]) for field in ("q", "separator_row", "sites")))
            target = expected if support is None else {
                key for key in expected if tuple(p for p, v in enumerate(key[1]) if p != v) == support}
            if actual != target or (target and not old[0]):
                raise RootMismatch(f"Toy exhaustive set {i}/{support}")
            checked.update(checks=1, physical_keys=len(actual))
        checked["toys"] += 1
    return dict(checked)


def verify_queries(attempt, end):
    builds = build(end)
    seed = 19870100 + 100 * attempt
    results = {}
    try:
        toys = verify_toys(end, seed)
        checkpoint("TOYS", status="PASS", seed=seed, **toys)
        root = RootCheck(REF_PROBE), RootCheck(FAST_LIB)
        native = local(REFERENCE, end), local(FAST_LIB, end)
        for label in COHORTS:
            packet, support, _, _ = deck(label)
            base = NativeDeck(packet, WORK / "oracle" / label, end)
            query_path = base.folder / "queries.json"
            queries = root_queries(label, support, seed)
            write(query_path, queries)
            series = hashlib.sha256()
            verdicts, kinds = Counter(), Counter()
            reads, full_checks = [], 0
            for i, (kind, literals) in enumerate(queries):
                wire = write_query(base, literals)["wire"]
                old, fast = [check(wire, end, True) for check in root]
                if old[:2] != fast[:2]:
                    raise RootMismatch(
                        f"{label}/{i} {kind}: {old[0]}:{old[1].hex()} != {fast[0]}:{fast[1].hex()}")
                series.update(bytes((old[0],)) + old[1])
                kinds[kind] += 1
                verdicts["survived" if old[0] else "refuted"] += 1
                if old[0] and len(literals) == 83:
                    full_checks += 1
                    comparisons = compare_read(base, literals, native, end, base.folder / f"key-{i}")
                    status, nodes, key, _ = comparisons[0]
                    if status == "KEY_LIMIT":
                        check_witness(packet, json.loads(key), set())
                        reads.append(dict(query=i, kind=kind, nodes=nodes,
                                          key_sha256=hashlib.sha256(key).hexdigest()))
                    elif status != "KEYLESS":
                        raise RootMismatch(f"Inconclusive full support {label}/{i}, {status}")
            if label in DECKS:
                assert any(row["kind"] == "reference" for row in reads)
            results[label] = dict(kinds=dict(kinds), verdicts=dict(verdicts),
                                  full_checks=full_checks, reads=reads,
                                  fixpoint_stream_sha256=series.hexdigest(),
                                  query_set=pin(query_path), packet=pin(base.base["wire"]))
            checkpoint("ORACLE_PROGRESS", status="RUNNING", completed=results, attempt=attempt)
    except Exception as error:
        checkpoint(f"ORACLE_ATTEMPT_{attempt}", status="FAIL", attempt=attempt, seed=seed,
                   completed=results, error=str(error))
        raise
    checkpoint("ORACLE", status="PASS", attempt=attempt, seed=seed, builds=builds,
               mismatches=0, queries=QUERIES_PER_DECK * len(COHORTS), panels=results)


def freeze():
    oracle_result = read(OUT / "ORACLE.json")
    assert oracle_result["status"] == "PASS"
    scripts = ROOT / "scripts"
    paths = sorted(scripts.glob("fc1987_*"))
    paths += [scripts / name for name in ("cl1985_search.py", "cl1985_pilot.py",
                                          "cl1985_native.cpp", "sb1982_v1.cpp")]
    write(FREEZE, dict(
        solver="fc1987-v1", workers=1, oracle=pin(OUT / "ORACLE.json"),
        source=[pin(path) for path in paths], builds=oracle_result["builds"],
        reference=pin(REFERENCE), query_seed=oracle_result["seed"],
        decks=oracle_result["panels"],
        root_gate="Median paired reference/fast native CPU ratio >=5 on EN1 and FI1. "
                  "Repeat the oracle queries in their frozen order without hashing. Include "
                  "packet opening, parse or prepared-cache lookup, and root propagation.",
        shrink_gate="Median of 20 unchanged step-1985 shrink calls <=1 CPU s on each plant. "
                    "Use all archived pilot proposals in the original order and original seed tags. "
                    "Use the same in-process check interface as step 1985's learned search.",
        full_reads=f"{READ_REPEATS} repeated true-support reads and one standalone cold read "
                   "per engine and practice deck. Compare the key on every read.",
        projection="345600 CPU seconds divided by measured median root check CPU gives "
                   "a root-screen-only ceiling for one 48-hour, two-worker job. "
                   "A second ceiling charges the median three-sweep shrink per rejected proposal.",
        caps=dict(memory_bytes=5 << 30, disk_floor_bytes=6 << 30, root_cpu_seconds=10),
        actual_input=False))


def benchmark(end):
    protocol = read(FREEZE)
    commit = require_freeze(FREEZE, end)
    for spec in [*protocol["source"], *protocol["builds"], protocol["reference"], protocol["oracle"]]:
        verify(spec)
    root = RootCheck(REF_PROBE), RootCheck(FAST_LIB)
    native = local(REFERENCE, end), local(FAST_LIB, end)
    results = {}
    for label in COHORTS:
        packet, support, _, _ = deck(label)
        base = NativeDeck(packet, WORK / "speed" / label, end)
        panel = protocol["decks"][label]
        verify(panel["packet"], base.base["wire"])
        queries = read(ROOT / verify(panel["query_set"])["path"])
        measures = []
        for i, (kind, literals) in enumerate(queries):
            wire = write_query(base, literals)["wire"]
            old, fast = [root[j](wire, end, False) for j in (range(2) if i % 2 == 0 else (1, 0))]
            if i % 2:
                old, fast = fast, old
            assert old[0] == fast[0] and old[2] > 0 and fast[2] > 0
            measures.append((kind, old[2], fast[2]))
        gates = dict(
            root_reference=median(old for _, old, _ in measures),
            root_fast=median(fast for _, _, fast in measures),
            root_median_paired_speedup=median(old / fast for _, old, fast in measures),
            kinds={kind: dict(reference=median(old for k, old, _ in measures if k == kind),
                              fast=median(fast for k, _, fast in measures if k == kind),
                              paired_speedup=median(old / fast for k, old, fast in measures if k == kind))
                   for kind in sorted({k for k, _, _ in measures})})
        if label in DECKS:
            full = sorted(full_assignment(83, support))
            reads = [compare_read(base, full, native, end, base.folder / "read")
                     for _ in range(READ_REPEATS)]
            assert all(pair[0][0] == "KEY_LIMIT" for pair in reads)
            gates["read_reference"], gates["read_fast"] = [
                median(pair[j][3] for pair in reads) for j in range(2)]
            cold = []
            for binary in (WORK / "sb1982-v1", FAST):
                paths = write_query(base, full, case_paths(base.folder / "cold" / binary.name))
                launch(command(binary, paths, 10, end, 1), end, 15, capture_output=True)
                receipt = read(paths["receipt"])
                assert receipt["status"] == "KEY_LIMIT"
                assert paths["keys"].read_bytes() == reads[0][0][2]
                cold.append(receipt["cpu_seconds"])
            gates["cold_read_reference"], gates["cold_read_fast"] = cold
            shrink_runs = []
            for j, check in enumerate(native):
                rows = []
                with patch("cl1985_pilot.native_check", check):
                    for tag, cards in proposal_samples(label, 83, support):
                        assert refuted(base.check(full_assignment(83, cards), FULL_CAP))
                        proof = case_paths(base.folder / "shrink" / str(j) / tag)
                        row = shrink(base, cards, tag, proof)
                        assert not set(row["core"]) <= set(full)
                        rows.append(dict(tag=tag, **row))
                shrink_runs.append(rows)
            gates["shrink_reference"], gates["shrink_fast"] = [
                median(row["shrink_cpu_seconds"] for row in rows) for rows in shrink_runs]
            gates["shrink_samples"] = shrink_runs
        results[label] = gates
        checkpoint("SPEED_PROGRESS", status="RUNNING", freeze_commit=commit, panels=results)
    passed = all(results[label]["root_median_paired_speedup"] >= 5 and
                 results[label]["shrink_fast"] <= 1 for label in DECKS)
    checkpoint("STAGE1", status="PASS" if passed else "GATE_STOP", freeze_commit=commit,
               oracle=protocol["oracle"], panels=results)


if __name__ == "__main__":
    environment(WORK / "cache")
    end = begin(1, 4500)
    match sys.argv[1:]:
        case ["oracle", attempt]:
            verify_queries(int(attempt), end)
        case ["freeze"]:
            freeze()
        case ["benchmark"]:
            benchmark(end)
        case _:
            raise SystemExit("oracle ATTEMPT | freeze | benchmark")
