"""Check explanation verdicts, replay the cited facts, and time the frozen pilot."""
from collections import Counter
import ctypes
import hashlib
from itertools import product
import os
from random import Random
from statistics import median
import sys
import time

from cl1985_search import RungLimit
from cl1985_pilot import (COHORTS, NativeDeck, deck, full_assignment,
                          proposal_samples, require_freeze)
from fc1987_oracle import RootCheck, compare_read, local, write_query
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from sb1982_run import make_packet
from sb1982_toys import make_toy, oracle as enumerate_toy
from su1981_run import case_paths
from ex1990_build import build
from ex1990_run import (DECKS, EXPLAIN, FAST, HISTORY, OUT, REFERENCE_ROOT, WORK,
                       begin, checkpoint)

SEED = 19900120261128
TOY_SEED = 19900020261128
QUERIES = 2000
FREEZE = OUT / "GATE_FREEZE.json"
PHASES = ("static", "bridge", "move", "site", "crib", "opening", "motion",
          "reset matching", "glyph", "support demands", "reader footprints")


class Explain:
    def __init__(self):
        self.check = ctypes.CDLL(str(EXPLAIN)).ex1990_root
        self.check.argtypes = [ctypes.c_char_p, ctypes.c_double, ctypes.c_double,
                               ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint64),
                               ctypes.POINTER(ctypes.c_int)]
        self.check.restype = ctypes.c_int

    def __call__(self, path, end, digest=False, cap=10, allow_cap=False):
        sha = (ctypes.c_ubyte * 32)() if digest else None
        reason = (ctypes.c_uint64 * 2)()
        phase = ctypes.c_int()
        verdict = self.check(os.fsencode(path), cap, end, sha, reason, ctypes.byref(phase))
        if verdict == -1 and allow_cap:
            raise RungLimit
        if verdict < 0:
            raise RuntimeError(f"Explained root check returned {verdict}")
        return verdict, bytes(sha) if digest else b"", reason[0] | reason[1] << 64, PHASES[phase.value]


def literals_used(reason, literals):
    result = sorted(x for x in literals if reason & (1 << (abs(x) - 1)))
    assert len(result) == reason.bit_count()
    return result


def support_filter(support, core):
    return all((abs(lit) - 1 in support) == (lit > 0) for lit in core)


def fresh_queries(label, support, disallowed):
    rng = Random(f"ex1990-v1/{SEED}/{label}")
    inside = set(support)
    outside = sorted(set(range(83)) - inside)
    anchor = tuple(sorted(full_assignment(83, support)))
    seen = {anchor} | {tuple(sorted(lits)) for _, lits in disallowed}
    rows = [("true-support control" if label in DECKS else "control support", anchor)]

    def draw(kind, size, generate):
        for _ in range(size):
            while (row := tuple(sorted(generate()))) in seen:
                pass
            rows.append((kind, row))
            seen.add(row)

    for distance in (1, 2):
        draw(f"bad{distance}", 350, lambda: full_assignment(
            83, inside - set(rng.sample(support, distance)) | set(rng.sample(outside, distance))))
    for size in (8, 12):
        draw(f"partial{size}", 300, lambda: [
            (p + 1) * (1 if (p in inside) ^ (rng.random() < 0.20) else -1)
            for p in rng.sample(range(83), size)])
    draw("uniform", QUERIES - len(rows), lambda: full_assignment(83, rng.sample(range(83), 16)))
    rng.shuffle(rows)
    return rows


def audit_case(base, literals, end, explain, fast, reference, supports, proof, counts, failures):
    wire = write_query(base, literals)["wire"]
    old, sha, _ = fast(wire, end, True)
    if reference is not None:
        original = reference(wire, end, True)
        assert original[:2] == (old, sha)
    verdict, digest, reason, phase = explain(wire, end, True)
    counts["queries"] += 1
    if (old, sha) != (verdict, digest):
        counts["mismatches"] += 1
        raise AssertionError(f"{base.folder.name}: verdict or state mismatch for {literals}")
    if verdict:
        counts["survived"] += 1
        return None
    core = literals_used(reason, literals)
    replay, _, _ = fast(write_query(base, core, proof)["wire"], end, False)
    preserves = not any(support_filter(support, core) for support in supports)
    counts["explained"] += 1
    counts[phase] += 1
    if replay or not preserves:
        counts["replay_misses"] += bool(replay)
        counts["excludes_legal_support"] += not preserves
        if len(failures) < 20:
            failures.append(dict(query=list(literals), rule=core, phase=phase,
                                 survived_replay=bool(replay), excludes_key=not preserves))
    return core


def audit_toys(end, explain, fast):
    totals = Counter()
    rows = []
    for i in range(12):
        width = 2 + i % 3
        cipher, words, _, _, _ = make_toy(TOY_SEED + i, width)
        packet, _ = make_packet(cipher, words, 6, 3, width, 2 + i % 6, "pattern")
        packet["sites"][-1] = 0
        keys = enumerate_toy(cipher, width, packet["crib"], {"all": (set(), set())}, end)["all"]
        expected = {key for key in keys if key[2][-1] == 0}
        supports = {frozenset(p for p, q in enumerate(key[1]) if p != q) for key in expected}
        base = NativeDeck(packet, WORK / "toys" / str(i), end)
        proof = case_paths(base.folder / "proof")
        counts, failures = Counter(), []
        for choice in product((-1, 0, 1), repeat=6):
            literals = [sign * (p + 1) for p, sign in enumerate(choice) if sign]
            core = audit_case(base, literals, end, explain, fast, None,
                              supports, proof, counts, failures)
            if core is not None:
                assert not any(support_filter(support, literals) for support in supports)
        totals.update(counts)
        totals["keys"] += len(expected)
        rows.append(dict(seed=TOY_SEED + i, width=width, legal_keys=len(expected),
                         legal_supports=len(supports), counts=dict(counts), failures=failures))
    return dict(totals), rows


def audit(end):
    build(end)
    explain, fast, reference = Explain(), RootCheck(FAST), RootCheck(REFERENCE_ROOT)
    toys, toy_rows = audit_toys(end, explain, fast)
    checkpoint("TOYS", status="COMPLETE", totals=toys, cases=toy_rows)
    old = read(HISTORY / "ORACLE.json")
    results = {}
    libraries = local(FAST, end), local(EXPLAIN, end)
    for label in COHORTS:
        packet, support, _, _ = deck(label)
        base = NativeDeck(packet, WORK / "oracle" / label, end)
        proof = case_paths(base.folder / "proof")
        forbidden = read(ROOT / verify(old["panels"][label]["query_set"])["path"])
        forbidden.extend(("pilot", full_assignment(83, cards))
                         for _, cards in proposal_samples(label, 83, support))
        queries = fresh_queries(label, support, forbidden)
        query_path = base.folder / "queries.json"
        write(query_path, queries)
        audit_path = base.folder / "explanations.jsonl"
        counts, failures = Counter(), []
        sizes = []
        with audit_path.open("w") as rules:
            for i, (kind, literals) in enumerate(queries):
                core = audit_case(base, literals, end, explain, fast, reference,
                                  (set(support),) if label in DECKS else (), proof, counts, failures)
                if core is not None:
                    sizes.append(len(core))
                    rules.write(f"{i} {' '.join(map(str, core))}\n")
                elif len(literals) == 83:
                    compare_read(base, literals, libraries, end, base.folder / "key")
                    counts["agreed_full_reads"] += 1
        results[label] = dict(counts=dict(counts), failures=failures,
                              rule_median=median(sizes), rules=pin(audit_path),
                              packet=pin(base.base["wire"]), queries=pin(query_path))
        checkpoint("ORACLE_PROGRESS", status="RUNNING", toys=toys, panels=results)
    totals = Counter(toys)
    for row in results.values():
        totals.update(row["counts"])
    passed = not any(totals[x] for x in ("mismatches", "replay_misses", "excludes_legal_support"))
    checkpoint("ORACLE", status="PASS" if passed else "FAIL", panels=results, toys=toys,
               counts=dict(totals), mismatches=totals["mismatches"],
               replay_misses=totals["replay_misses"], unsound_explanations=totals["excludes_legal_support"],
               seed=SEED, toy_seed=TOY_SEED, binary=pin(EXPLAIN))


def freeze(end):
    assert not FREEZE.exists() and read(OUT / "ORACLE.json")["status"] == "PASS"
    previous = read(HISTORY / "STAGE1.json")
    panels = {}
    for label in DECKS:
        packet, support, _, _ = deck(label)
        base = NativeDeck(packet, WORK / "pilot" / label, end)
        proposals = list(proposal_samples(label, 83, support))
        baseline = previous["panels"][label]["shrink_samples"][1]
        assert [tag for tag, _ in proposals] == [row["tag"] for row in baseline]
        panels[label] = dict(packet=pin(base.base["wire"]), planted_support=list(support),
                             samples=[dict(tag=tag, support=list(cards),
                                           old_size=len(row["core"]), old_cpu=row["shrink_cpu_seconds"])
                                      for (tag, cards), row in zip(proposals, baseline)])
    sources = [*sorted((ROOT / "scripts").glob("ex1990_*")),
               *(ROOT / "scripts" / name for name in
                 ("sb1982_v1.cpp", "fc1987_build.py", "fc1987_paths.hpp", "fc1987_api.hpp",
                  "fc1987_reuse.hpp", "fc1987_probe.hpp", "cl1985_pilot.py"))]
    write(FREEZE, dict(solver="ex1990-v1", panels=panels, seeds=dict(deck=SEED, toys=TOY_SEED),
                       binaries=[pin(FAST), pin(EXPLAIN)], oracle=pin(OUT / "ORACLE.json"),
                       sources=[pin(path) for path in sources],
                       baseline=pin(HISTORY / "STAGE1.json"), cpu_median_max=0.05,
                       size_med_multiplier=2, per_deck_proposals=20,
                       clock="Process CPU from writing proposal through tracing and independent root replay. "
                             "Includes the bounded divide-and-conquer call for rules over two facts.",
                       refinement="Use the signed reason order for a bounded QuickXplain split over the "
                                  "verified reason only. Max eight probes and 25 ms CPU including initial "
                                  "explain/replay. A surviving or unfinished probe cannot prove a rule.",
                       budget=dict(stage_awake_s=4800, workers=1, memory_bytes=5 << 30),
                       actual_input=False))


def refine(core, refutes, deadline):
    probes = 0

    def split(base, choices):
        nonlocal probes
        if len(choices) <= 1 or probes >= 8 or time.process_time() >= deadline:
            return choices
        if base:
            probes += 1
            if refutes(base, deadline - time.process_time()):
                return ()
        low, high = choices[:len(choices) // 2], choices[len(choices) // 2:]
        second = split(base + low, high)
        return split(base + second, low) + second

    return sorted(split((), tuple(core))), probes


def explain_verified(base, literals, end, explain, fast, proof, cap=10, allow_unreplayed=False):
    start = time.process_time()
    wire = write_query(base, literals)["wire"]
    verdict, _, reason, phase = explain(wire, end, cap=cap, allow_cap=allow_unreplayed)
    if verdict:
        return None

    def refutes(facts, probe_cap=10):
        if probe_cap <= 0:
            return False
        tested = write_query(base, facts, proof)["wire"]
        elapsed = ctypes.c_double()
        replay = fast.check(os.fsencode(tested), probe_cap, end, None, ctypes.byref(elapsed))
        if replay == -2:
            raise RuntimeError("fc1987 replay rejected the explanation packet")
        return replay == 0

    raw = literals_used(reason, literals)
    if not refutes(raw):
        if allow_unreplayed:
            return dict(raw=raw, phase=phase, replay_miss=True)
        raise AssertionError((phase, raw, "explanation did not replay"))
    core, probes = refine(raw, refutes, start + 0.025) if len(raw) > 2 else (raw, 0)
    if core != raw and not refutes(core):
        core = raw
    return dict(core=core, raw=raw, phase=phase, split_probes=probes,
                explain_verify_cpu_seconds=time.process_time() - start)


def gate(end):
    protocol = read(FREEZE)
    commit = require_freeze(FREEZE, end)
    for file in (*protocol["sources"], *protocol["binaries"], protocol["oracle"], protocol["baseline"]):
        verify(file)
    explain, fast = Explain(), RootCheck(FAST)
    results = {}
    for label in DECKS:
        panel = protocol["panels"][label]
        packet, support, _, _ = deck(label)
        base = NativeDeck(packet, WORK / "pilot" / label, end)
        verify(panel["packet"], base.base["wire"])
        proof = case_paths(base.folder / "proof")
        rows = []
        for sample in panel["samples"]:
            literals = full_assignment(83, sample["support"])
            row = explain_verified(base, literals, end, explain, fast, proof)
            assert row is not None and not support_filter(set(support), row["core"])
            rows.append(sample | row)
        old_cpu = median(row["old_cpu"] for row in rows)
        new_cpu = median(row["explain_verify_cpu_seconds"] for row in rows)
        old_size = median(row["old_size"] for row in rows)
        new_size = median(len(row["core"]) for row in rows)
        results[label] = dict(old_cpu=old_cpu, new_cpu=new_cpu, old_rule_size=old_size,
                              new_rule_size=new_size, raw_rule_size=median(len(row["raw"]) for row in rows),
                              old_proposals_per_1200=int(1200 / old_cpu),
                              new_proposals_per_1200=int(1200 / new_cpu),
                              passes=new_cpu <= protocol["cpu_median_max"] and
                              new_size <= protocol["size_med_multiplier"] * old_size, samples=rows)
    checkpoint("STAGE1", status="PASS" if all(row["passes"] for row in results.values()) else "GATE_STOP",
               freeze_commit=commit, panels=results)


if __name__ == "__main__":
    environment(WORK / "cache")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = begin(1, 4800)
    {"audit": audit, "freeze": freeze, "gate": gate}[sys.argv[1]](deadline)
