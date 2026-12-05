"""Exact all-subset two-phase joins without supplied opening-family labels."""

import hashlib
import itertools
import sys
import time

from audit import decks, pull_body, pullmaps
from phases import ALL_PHASES, HORIZONS, ORIGINS, bits_to_phases, phases_for_site
from protocol import (CAP, FAMILIES, GENERATED, LENGTHS, RESULTS, ROOT, WORD, digest,
                      initial_deck, literal, naming_menu, now, read, script_pins, sha,
                      swaps_t1, write)
from run import Engine

SUBSETS = tuple(itertools.combinations(range(9), 3))
COMPLEMENTS = tuple(tuple(b for b in range(9) if b not in group) for group in SUBSETS)


def freeze():
    settings = {"utc": now(), "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
                "input_sha256": read(RESULTS / "phase_inputs.json")["sha256"],
                "reference_phase_sha256": sha(RESULTS / "phase_results.json"),
                "script_pins": script_pins("regroup.py", "phases.py", "protocol.py", "audit.py",
                                           "run.py", "search.cpp"),
                "cpu_cap_each_route": CAP, "binary_sha256": sha(GENERATED / "search.dylib"),
                "subset_count": len(SUBSETS), "horizons": HORIZONS, "origins": ORIGINS}
    assert not (RESULTS / "regroup_protocol.json").exists()
    write(RESULTS / "regroup_protocol.json", settings)


def phase_profiles(packet, base_decks, moves):
    reader_translates = [phases_for_site(site) for site in ORIGINS]
    for deck in base_decks:
        pos = [deck.index(g) for g in ORIGINS]
        bodies = []
        for body in packet:
            allowed = ALL_PHASES
            for t, glyph in enumerate(body[:4]):
                allowed &= reader_translates[(pos[glyph] - t) % 83]
            bodies.append({origin: pull_body(body, deck, origin, moves, decode=True)
                           for origin in bits_to_phases(allowed)})
        yield bodies


def native_profiles(table, map_count):
    for name in range(map_count):
        maps = [dict() for _ in range(9)]
        for o in ORIGINS:
            row = name * 83 + o
            for b, warm in enumerate(table.warmups[9 * row:9 * row + 9]):
                if warm:
                    maps[b][o] = table.prefix(row, b)
        yield maps


def intersect(branches, bodies):
    candidates = ALL_PHASES
    for b in bodies:
        candidates &= branches[b]
    return candidates


def observe(packet, candidates, encode, started):
    shared = [0] * len(HORIZONS)
    split = [[0] * len(SUBSETS) for _ in HORIZONS]
    shared_witnesses = []
    witnesses = []
    signature = hashlib.sha256()

    def replay(name, profiles, phases):
        outputs = []
        for b, origin in enumerate(phases):
            p = profiles[b][origin]
            assert len(p) == LENGTHS[b] and encode(name, origin, p) == bytes(packet[b])
            outputs.append(p)
        return digest(b"".join(outputs))

    for name, profiles in enumerate(candidates):
        if time.process_time() - started >= CAP:
            return {"capped": True, "completed_names": name}
        phased = [dict() for _ in range(9)]
        for b, p in enumerate(profiles):
            for o, text in p.items():
                assert len(text) >= 4
                signature.update(bytes((b, o, len(text))) + text)
                phased[b][o] = max(LENGTHS) if len(text) == LENGTHS[b] else len(text)
        signature.update(b"\xff")
        if not all(phased):
            continue
        for i, horizon in enumerate(HORIZONS):
            branches = [sum(1 << o for o, reached in p.items() if reached >= horizon) for p in phased]
            if not all(branches):
                break
            common = intersect(branches, range(9))
            shared[i] += bin(common).count("1")
            if horizon == max(LENGTHS):
                for o in bits_to_phases(common):
                    shared_witnesses.append([name, o, replay(name, profiles, (o,) * 9)])
            for j, (group, others) in enumerate(zip(SUBSETS, COMPLEMENTS)):
                left, right = intersect(branches, group), intersect(branches, others)
                if left and right:
                    split[i][j] += (bin(left).count("1") * bin(right).count("1")
                                    - bin(left & right).count("1"))
                    if horizon == max(LENGTHS):
                        for o, old in itertools.product(bits_to_phases(left), bits_to_phases(right)):
                            if o == old:
                                continue
                            phases = tuple(o if b in group else old for b in range(9))
                            witnesses.append({"name": name, "subset": group, "changed_phase": o,
                                              "other_phase": old, "sha256": replay(name, profiles, phases)})
    return {"capped": time.process_time() - started >= CAP, "shared": shared, "split": split,
            "complete_shared": shared_witnesses, "complete": witnesses,
            "prefix_sha256": signature.hexdigest()}


def run(audit=False):
    frozen = read(RESULTS / "regroup_protocol.json")
    assert sha(GENERATED / "search.dylib") == frozen["binary_sha256"]
    inputs = GENERATED / "phase_inputs.json"
    assert sha(inputs) == frozen["input_sha256"]
    maps, _, _ = naming_menu()
    engine = None if audit else Engine()
    base = decks(maps) if audit else [initial_deck(WORD, h) for h in maps]
    moves = pullmaps(27, "T1", WORD) if audit else swaps_t1(WORD)

    def encode(name, origin, p):
        if audit:
            return pull_body(p, base[name], origin, moves, decode=False)
        return literal(p, base[name], origin, moves)

    rows = []
    for ticket in read(inputs):
        started = time.process_time()
        packet = ticket["ciphertext"]
        if audit:
            candidates = phase_profiles(packet, base, moves)
        else:
            table = engine.scan(packet, maps, ORIGINS, CAP)
            if table.rows < len(maps) * len(ORIGINS):
                rows.append({"id": ticket["id"], "capped": True, "complete_rows": table.rows})
                continue
            candidates = native_profiles(table, len(maps))
        result = observe(packet, candidates, encode, started)
        rows.append({"id": ticket["id"], "cpu": time.process_time() - started, **result})
    write(RESULTS / ("regroup_audit.json" if audit else "regroup_seal.json"), {"utc": now(), "packets": rows})


def grade():
    normal = read(RESULTS / "regroup_seal.json")["packets"]
    audit = read(RESULTS / "regroup_audit.json")["packets"]
    p = RESULTS / "phase_results.json"
    assert sha(p) == read(RESULTS / "regroup_protocol.json")["reference_phase_sha256"]
    phase = read(p)["rows"]
    assert len(phase) == len(normal) == len(audit) == 64
    summary = []
    for original, a, b in zip(phase, normal, audit):
        identity = original["id"]
        assert identity == a["id"] == b["id"]
        if a["capped"] or b["capped"]:
            summary.append({"id": identity, "capped": True})
            continue
        assert {k: v for k, v in a.items() if k != "cpu"} == {k: v for k, v in b.items() if k != "cpu"}
        original_columns = [SUBSETS.index(f) for f in FAMILIES]
        assert a["shared"] == [r[0] for r in original["horizon_counts"]]
        for trial, reported in zip(a["split"], original["horizon_counts"]):
            assert [trial[j] for j in original_columns] == reported[1:4]
        family_index = SUBSETS.index(FAMILIES[original["family"]])
        found = [i for i, n in enumerate(a["split"][-1]) if n]
        true_subset = found == [family_index] and a["shared"][-1] == 0
        summary.append({"id": identity, "capped": False, "shared": a["shared"],
                        "subsets_by_horizon": [sum(n > 0 for n in row) for row in a["split"]],
                        "settings_by_horizon": [sum(row) for row in a["split"]],
                        "correct_by_horizon": [not shared and row[family_index] > 0 and
                                               sum(n > 0 for n in row) == 1
                                               for shared, row in zip(a["shared"], a["split"])],
                        "true_subset_at_full": true_subset, "complete": a["complete"]})
    write(RESULTS / "regroup_results.json", {"utc": now(), "horizons": HORIZONS,
                                            "subsets": SUBSETS, "rows": summary})


if __name__ == "__main__":
    {"freeze": freeze, "scan": run, "audit": lambda: run(audit=True), "grade": grade}[sys.argv[1]]()
