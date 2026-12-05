"""Competing branch-reset and branch-naming explanations with exact replay."""

import itertools
import random
import re
import sys
import time
from collections import Counter

from audit import decks, pull_body, pullmaps
from phases import HORIZONS, ORIGINS, independent_prefixes, native_prefixes
from protocol import (CAP, FAMILIES, GENERATED, LENGTHS, RESULTS, ROOT, WORD, digest,
                      draw_plaintext, initial_deck, literal, naming_menu, now, read,
                      script_pins, sha, source_text, swaps_t1, write)
from run import Engine

LAWS = ("shared", "phase_only", "name_only")


def freeze():
    primary = read(RESULTS / "primary_seal.json")
    sweep = read(RESULTS / "sweep_prepared.json")
    trial = {"utc": now(), "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
             "seeds": list(range(329510, 329526)), "naming_seed": 329500,
             "source_draw_references": [primary["answer_sha256"], sweep["answer_sha256"]],
             "laws": LAWS, "horizons": HORIZONS, "origins": ORIGINS, "cpu_cap_each_route": CAP,
             "script_pins": script_pins("naming_controls.py", "phases.py", "protocol.py", "audit.py",
                                        "run.py", "search.cpp"),
             "binary_sha256": sha(GENERATED / "search.dylib")}
    assert not (RESULTS / "naming_protocol.json").exists()
    write(RESULTS / "naming_protocol.json", trial)


def prepare():
    trial = read(RESULTS / "naming_protocol.json")
    references = (GENERATED / "primary_answers.json", GENERATED / "sweep_answers.json")
    assert [sha(path) for path in references] == trial["source_draw_references"]
    used = [(start, start + n) for row in read(references[0]) for start, n in zip(row["windows"], LENGTHS)]
    used.extend((start, start + n) for row in read(references[1]) for start, n in
                zip(row["source_starts"], LENGTHS))
    maps, _, _ = naming_menu()
    ordered = [initial_deck(WORD, h) for h in maps]
    names = random.Random(329500).sample(range(len(maps)), 16)
    source = source_text()
    starts = [0] + [match.end() for match in re.finditer(" ", source)]
    moves = swaps_t1(WORD)
    cases = []
    answers = []
    for i, name in enumerate(names):
        plaintext, windows = draw_plaintext(329510 + i, source, starts, used)
        base = ordered[name]
        distances = [(sum(a != b for a, b in zip(base, other)), h)
                     for h, other in enumerate(ordered) if h != name]
        distance, alternative = min(distances)
        assert 1 <= distance <= 83
        for law in LAWS:
            settings = [[name, 0] for _ in FAMILIES]
            if law == "phase_only":
                settings[i % 3][1] = 1
            elif law == "name_only":
                settings[i % 3][0] = alternative
            packet = []
            for b, p in enumerate(plaintext):
                h, o = settings[b // 3]
                packet.append(list(literal(p, ordered[h], o, moves)))
            identity = f"{law}_{i:02}"
            cases.append({"id": identity, "ciphertext": packet})
            answers.append({"id": identity, "base_name": name, "nearest_name": alternative,
                            "nearest_distance": distance, "settings": settings, "windows": windows,
                            "truth_sha256": digest(bytes(itertools.chain.from_iterable(plaintext)))})
    path = GENERATED / "naming_inputs.json"
    assert not path.exists()
    write(RESULTS / "naming_inputs.json", {"utc": now(), "inputs": write(path, cases),
                                          "answers": write(GENERATED / "naming_answers.json", answers)})


def count_patterns(sets, audit):
    common = sets[0] & sets[1] & sets[2]
    patterns = [[len(common)], [0] * 3, [0] * 3]
    for f, affected in enumerate(sets):
        others = sets[(f + 1) % 3] & sets[(f + 2) % 3]
        for component in (0, 1):
            if audit:
                count = sum(x[component] == y[component] and x != y for x in others for y in affected)
            else:
                lookup = Counter(x[component] for x in affected)
                count = sum(lookup[x[component]] for x in others) - len(common)
            patterns[component + 1][f] = count
    return patterns


def complete_settings(sets):
    common = sets[0] & sets[1] & sets[2]
    for value in sorted(common):
        yield "shared", (value,) * 3
    for f, affected in enumerate(sets):
        for value in sorted(sets[(f + 1) % 3] & sets[(f + 2) % 3]):
            for alt in sorted(affected):
                if alt == value:
                    continue
                conditions = (alt[0] == value[0], alt[1] == value[1])
                if any(conditions):
                    law = "phase_only" if conditions[0] else "name_only"
                    yield law, tuple(alt if group == f else value for group in range(3))


def observe(packet, prefixes, encode, started, audit):
    profiles = [dict() for _ in FAMILIES]
    hashes = []
    for name, (groups, _) in enumerate(prefixes):
        if time.process_time() - started >= CAP:
            return {"capped": True, "completed_names": name}
        for f, family in enumerate(FAMILIES):
            for origin, outputs in groups[f].items():
                depths = tuple(len(p) for p in outputs)
                horizon = min(max(LENGTHS) if d == LENGTHS[b] else d for b, d in zip(family, depths))
                profiles[f][name, origin] = (horizon, outputs)
                hashes.append((name, f, origin, depths, digest(b"".join(outputs))))
    counts = []
    for horizon in HORIZONS:
        allowed = [{key for key, (reach, _) in p.items() if reach >= horizon} for p in profiles]
        counts.append(count_patterns(allowed, audit))
    witnesses = []
    for law, values in complete_settings(allowed):
        outputs = []
        for f, (name, origin) in enumerate(values):
            for b, p in zip(FAMILIES[f], profiles[f][name, origin][1]):
                assert len(p) == LENGTHS[b] and encode(name, origin, p) == bytes(packet[b])
                outputs.append(p)
        witnesses.append({"law": law, "settings": values, "sha256": digest(b"".join(outputs))})
    assert sum(map(sum, counts[-1])) == len(witnesses)
    return {"capped": time.process_time() - started >= CAP, "counts": counts, "full": witnesses,
            "prefix_signature": digest(repr(hashes).encode())}


def run(audit=False):
    frozen = read(RESULTS / "naming_protocol.json")
    assert sha(GENERATED / "search.dylib") == frozen["binary_sha256"]
    path = GENERATED / "naming_inputs.json"
    assert sha(path) == read(RESULTS / "naming_inputs.json")["inputs"]
    maps, _, _ = naming_menu()
    native = None if audit else Engine()
    ordered = decks(maps) if audit else [initial_deck(WORD, h) for h in maps]
    moves = pullmaps(27, "T1", WORD) if audit else swaps_t1(WORD)

    def encode(name, origin, plaintext):
        if audit:
            return pull_body(plaintext, ordered[name], origin, moves, decode=False)
        return literal(plaintext, ordered[name], origin, moves)

    rows = []
    for case in read(path):
        started = time.process_time()
        packet = case["ciphertext"]
        if audit:
            prefixes = independent_prefixes(packet, ordered, moves)
        else:
            table = native.scan(packet, maps, ORIGINS, CAP)
            if table.rows != len(maps) * len(ORIGINS):
                rows.append({"id": case["id"], "capped": True, "complete_rows": table.rows})
                continue
            prefixes = native_prefixes(table, len(maps))
        observed = observe(packet, prefixes, encode, started, audit)
        rows.append({"id": case["id"], "cpu": time.process_time() - started, **observed})
    out = "naming_audit.json" if audit else "naming_seal.json"
    write(RESULTS / out, {"utc": now(), "packets": rows})


def grade():
    normal = read(RESULTS / "naming_seal.json")["packets"]
    audited = read(RESULTS / "naming_audit.json")["packets"]
    path = GENERATED / "naming_answers.json"
    assert sha(path) == read(RESULTS / "naming_inputs.json")["answers"]
    answers = read(path)
    assert len(normal) == len(audited) == len(answers) == 48
    out = []
    for a, b, truth in zip(normal, audited, answers):
        assert a["id"] == b["id"] == truth["id"]
        law = truth["id"].rsplit("_", 1)[0]
        if a["capped"] or b["capped"]:
            out.append({"id": truth["id"], "capped": True})
            continue
        assert {k: v for k, v in a.items() if k != "cpu"} == {k: v for k, v in b.items() if k != "cpu"}
        intended = {"law": law, "settings": truth["settings"], "sha256": truth["truth_sha256"]}
        out.append({"id": truth["id"], "capped": False, "truth": intended in a["full"],
                    "crossed": sum(x["law"] != law for x in a["full"]),
                    "counts": a["counts"], "full": a["full"], "nearest_distance": truth["nearest_distance"]})
    write(RESULTS / "naming_results.json", {"utc": now(), "horizons": HORIZONS, "laws": LAWS, "rows": out})


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "scan": run,
     "audit": lambda: run(audit=True), "grade": grade}[sys.argv[1]]()
