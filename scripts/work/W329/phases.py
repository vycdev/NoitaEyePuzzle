"""Enumerate all 83 origins and test exact joins under a single G5 name."""

import itertools
import math
import random
import sys
import time
from collections import Counter, defaultdict

from audit import decks, pull_body, pullmaps
from protocol import (CAP, FAMILIES, GENERATED, LENGTHS, READERS, RESULTS, ROOT, WORD,
                      digest, initial_deck, literal, naming_menu, now, read, script_pins,
                      sha, swaps_t1, write)
from run import Engine

ORIGINS = tuple(range(83))
HORIZONS = (4, 8, 12, 16, 24, 32, 64, max(LENGTHS))
ALL_PHASES = (1 << len(ORIGINS)) - 1


def freeze():
    seal = read(RESULTS / "primary_seal.json")
    data = {"utc": now(), "primary_input_sha256": seal["input_sha256"],
            "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
            "late_null_seeds": list(range(329300, 329316)), "origins": ORIGINS,
            "horizons": HORIZONS, "cpu_cap_each_route": CAP,
            "script_pins": script_pins("phases.py", "protocol.py", "search.cpp", "run.py", "audit.py"),
            "binary_sha256": sha(GENERATED / "search.dylib")}
    assert not (RESULTS / "phase_protocol.json").exists()
    write(RESULTS / "phase_protocol.json", data)


def prepare():
    protocol = read(RESULTS / "phase_protocol.json")
    assert sha(GENERATED / "primary_inputs.json") == protocol["primary_input_sha256"]
    inputs = read(GENERATED / "primary_inputs.json")
    originals = [ticket for ticket in inputs if ticket["id"].startswith("split_")]
    transforms = []
    for i, ticket in enumerate(originals):
        original = ticket["ciphertext"]
        body = FAMILIES[i % 3][i % 3]
        unchanged = original[body]
        options = []
        for u, v in itertools.combinations(range(len(unchanged) - 12, len(unchanged)), 2):
            if unchanged[u] == unchanged[v]:
                continue
            altered = unchanged[:]
            altered[u], altered[v] = altered[v], altered[u]
            if all(a != b for a, b in zip(altered, altered[1:])):
                options.append((u, v, altered))
        seed = 329300 + i
        u, v, altered = random.Random(seed).choice(options)
        assert Counter(altered) == Counter(unchanged) and altered[:-12] == unchanged[:-12]
        output = original[:]
        output[body] = altered
        inputs.append({"id": f"late_{i:02}", "ciphertext": output})
        transforms.append({"id": inputs[-1]["id"], "body": body, "swap": [u, v], "seed": seed,
                           "valid_pairs": len(options)})
    path = GENERATED / "phase_inputs.json"
    assert not path.exists()
    write(RESULTS / "phase_inputs.json", {"utc": now(), "sha256": write(path, inputs),
                                         "transpositions": transforms})


def rotation_classes(base_decks):
    rotational = defaultdict(list)
    physical = set()
    for name, deck in enumerate(base_decks):
        pivot = deck.index(0)
        canonical = bytes(deck[pivot:] + deck[:pivot])
        rotational[canonical].append((name, pivot))
        physical.update(bytes(deck[o:] + deck[:o]) for o in ORIGINS)
    assert len(physical) == len(rotational) * 83
    return {"orbits": len(rotational), "physical_initial_decks": len(physical),
            "aliased_name_groups": [members for members in rotational.values() if len(members) > 1]}


def native_prefixes(table, count):
    for name in range(count):
        groups = [dict() for _ in FAMILIES]
        early = 0
        for origin in ORIGINS:
            row = name * 83 + origin
            early = max(early, min(4, min(table.depths[9 * row:9 * row + 9])))
            for f, family in enumerate(FAMILIES):
                if table.warmups[9 * row + family[0]:9 * row + family[-1] + 1] == b"\x01" * 3:
                    groups[f][origin] = tuple(table.prefix(row, b) for b in family)
        yield groups, early


def phases_for_site(site):
    return sum(1 << ((site - reader) % 83) for reader in READERS)


def bits_to_phases(bits):
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits ^= low


def independent_prefixes(packet, base_decks, moves):
    for deck in base_decks:
        initial = [0] * 83
        for site, glyph in enumerate(deck):
            initial[glyph] = site
        body_prefix_phases = []
        for body in packet:
            prefix_matches = []
            viable = ALL_PHASES
            for t, glyph in enumerate(body[:4]):
                viable &= phases_for_site((initial[glyph] - t) % 83)
                prefix_matches.append(viable)
            body_prefix_phases.append(prefix_matches)
        early = 0
        for t in range(4):
            joint = ALL_PHASES
            for phases in body_prefix_phases:
                joint &= phases[t]
            if joint:
                early = t + 1
        groups = []
        for family in FAMILIES:
            common_phases = ALL_PHASES
            for b in family:
                common_phases &= body_prefix_phases[b][3]
            groups.append({o: tuple(pull_body(packet[b], deck, o, moves, decode=True) for b in family)
                           for o in bits_to_phases(common_phases)})
        yield groups, early


def observe(packet, prefixes, encode, started):
    counts = [[0] * 5 for _ in HORIZONS]  # shared, one split for each family, unrestricted
    local_max = [0] * len(LENGTHS)
    maximum_shared = 0
    witnesses = []
    hashes = []
    local_rows = 0
    for name, (groups, early) in enumerate(prefixes):
        if time.process_time() - started >= CAP:
            return {"capped": True, "completed_names": name}
        maximum_shared = max(maximum_shared, early)
        coverage = []
        for f, group in enumerate(FAMILIES):
            horizons = {}
            per_name_hash = []
            for o, outputs in groups[f].items():
                local_rows += 1
                depths = tuple(len(p) for p in outputs)
                assert min(depths) >= 4
                for b, d in zip(group, depths):
                    local_max[b] = max(local_max[b], d)
                horizons[o] = min(max(LENGTHS) if d == LENGTHS[b] else d for b, d in zip(group, depths))
                per_name_hash.append((o, depths, digest(b"".join(outputs))))
            coverage.append(horizons)
            hashes.append(per_name_hash)
        if not all(coverage):
            continue
        common = set(coverage[0]) & set(coverage[1]) & set(coverage[2])
        if common:
            maximum_shared = max(maximum_shared, max(min(c[o] for c in coverage) for o in common))
        for i, horizon in enumerate(HORIZONS):
            sets = [{o for o, depth in c.items() if depth >= horizon} for c in coverage]
            if not all(sets):
                break
            counts[i][0] += len(sets[0] & sets[1] & sets[2])
            counts[i][4] += math.prod(map(len, sets))
            for family in range(3):
                unaltered = sets[(family + 1) % 3] & sets[(family + 2) % 3]
                counts[i][family + 1] += len(unaltered) * len(sets[family]) - len(unaltered & sets[family])

            if horizon == max(LENGTHS):
                for origins in itertools.product(*[sorted(s) for s in sets]):
                    plaintext = []
                    for f, group in enumerate(FAMILIES):
                        for body, decoded in zip(group, groups[f][origins[f]]):
                            assert encode(name, origins[f], decoded) == bytes(packet[body])
                            plaintext.append(decoded)
                    witnesses.append({"name": name, "origins": origins,
                                      "sha256": digest(b"".join(plaintext))})
    return {"capped": False, "horizon_counts": counts, "max_shared_horizon": maximum_shared,
            "local_max": local_max, "family_origin_rows": local_rows,
            "complete": witnesses, "prefix_signature": digest(repr(hashes).encode())}


def scan(audit=False):
    protocol = read(RESULTS / "phase_protocol.json")
    assert sha(GENERATED / "search.dylib") == protocol["binary_sha256"]
    path = GENERATED / "phase_inputs.json"
    assert sha(path) == read(RESULTS / "phase_inputs.json")["sha256"]
    maps, _, _ = naming_menu()
    engine = None if audit else Engine()
    base = decks(maps) if audit else [initial_deck(WORD, h) for h in maps]
    moves = pullmaps(27, "T1", WORD) if audit else swaps_t1(WORD)
    rotations = rotation_classes(base)

    def encode(name, origin, decoded):
        if audit:
            return pull_body(decoded, base[name], origin, moves, decode=False)
        return literal(decoded, base[name], origin, moves)

    rows = []
    for ticket in read(path):
        started = time.process_time()
        packet = ticket["ciphertext"]
        if audit:
            generator = independent_prefixes(packet, base, moves)
        else:
            table = engine.scan(packet, maps, ORIGINS, CAP)
            if table.rows != len(maps) * len(ORIGINS):
                rows.append({"id": ticket["id"], "cpu": time.process_time() - started,
                             "observations": {"capped": True, "completed_rows": table.rows}})
                continue
            generator = native_prefixes(table, len(maps))
        observations = observe(packet, generator, encode, started)
        rows.append({"id": ticket["id"], "cpu": time.process_time() - started,
                     "observations": observations})
    path = RESULTS / ("phase_audit.json" if audit else "phase_seal.json")
    write(path, {"utc": now(), "rotation_classes": rotations, "packets": rows})


def grade():
    native = read(RESULTS / "phase_seal.json")
    audit = read(RESULTS / "phase_audit.json")
    assert native["rotation_classes"] == audit["rotation_classes"]
    assert len(native["packets"]) == len(audit["packets"]) == 64
    answers = read(GENERATED / "primary_answers.json")
    rows = []
    for n, a in zip(native["packets"], audit["packets"]):
        assert n["id"] == a["id"]
        name, index = n["id"].split("_")
        answer = answers[int(index)]
        results, checked = n["observations"], a["observations"]
        settings = {"id": n["id"], "audited": not (results["capped"] or checked["capped"])}
        if not settings["audited"]:
            rows.append(settings)
            continue
        assert results == checked
        truth_hash = digest(bytes(itertools.chain.from_iterable(answer["plaintext"])))
        expected_origins = [0] * 3 if name == "common" else answer["split_origins"][::3]
        truth = {"name": answer["name"], "origins": expected_origins, "sha256": truth_hash}
        settings.update(truth_found=truth in results["complete"] if name in ("common", "split") else None,
                        family=answer["disturbed_family"], **results)
        rows.append(settings)
    write(RESULTS / "phase_results.json", {"utc": now(), "horizons": HORIZONS,
                                          "rotation_classes": native["rotation_classes"], "rows": rows})


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "scan": scan,
     "audit": lambda: scan(audit=True), "grade": grade}[sys.argv[1]]()
