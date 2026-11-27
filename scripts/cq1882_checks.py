"""Independent exhaustive small-card tests and historical replay checks."""

from hashlib import sha256
from itertools import combinations, permutations
import json
from random import Random
from time import process_time

from cq1882_solver import canonical, identity, replay, search, trace_signature
from fm1577_common import encrypt, decrypt
from ft1578_runtime import read


def raw_rows(n):
    """Enumerate every legal row by explicit directed cycles or unordered swaps."""
    yield list(range(n))
    for a, b, c in combinations(range(n), 3):
        for cycle in ((a, b, c), (a, c, b)):
            row = list(range(n))
            for dest, source in zip(cycle, cycle[1:] + cycle[:1], strict=True):
                row[dest] = source
            yield row
    for a, b, c, d in combinations(range(n), 4):
        for j, k, l in ((b, c, d), (c, b, d), (d, b, c)):
            row = list(range(n))
            row[a], row[j], row[k], row[l] = j, a, l, k
            yield row


def brute(packet):
    """Enumerate entire rows and compatible reset permutations by physical replay."""
    n = packet["n"]
    pins = dict(packet["names"])
    slots = sorted(set(range(n)) - pins.keys())
    unseen = sorted(set(range(n)) - set(pins.values()))
    fixed = dict(packet["moves"])
    keys, classes, trace_ids = 0, set(), set()
    for values in permutations(unseen):
        placed = pins | dict(zip(slots, values, strict=True))
        q = [placed[p] for p in range(n)]
        for row in raw_rows(n):
            rows = [fixed[0], row, fixed[2]]
            text = decrypt(packet["ciphertext"], q, rows, packet["sites"])
            if text is None or any(x is not None and x != y
                                   for line, exact in zip(packet["crib"], text, strict=True)
                                   for x, y in zip(line, exact, strict=True)):
                continue
            key = dict(q=q, T=rows, plaintext=text)
            key_class = identity(key)
            keys += 1
            classes.add(key_class)
            trace_ids.add((key_class, trace_signature(packet, key)))
    return keys, classes, trace_ids


def toy(n, seed, kind):
    rng = Random(seed)
    sites = sorted(rng.sample(range(0, n - 1, 2), 3))
    q = rng.sample(range(n), n)
    catalog = list(raw_rows(n))
    rows = [catalog[0], rng.choice(catalog), rng.choice(catalog)]
    text = [[rng.randrange(3) for _ in range(length)] for length in (8, 7, 6)]
    if kind == "short":
        text = [[0, 1, 2], [1, 0], [2, 1, 0]]
    glyphs = encrypt(text, q, rows, sites)
    crib = [line[:] for line in text]
    if kind in ("hidden", "short"):
        crib = [line[:2] + [None] * (len(line) - 2) for line in text]
    if kind == "impossible":
        crib[1][0] = crib[0][0]
        glyphs[1][0] = (glyphs[0][0] + 1) % n
    pinned = set(rng.sample(range(n), n - 2))
    packet = dict(n=n, a=3, sites=sites, names=[[i, q[i]] for i in sorted(pinned)],
                  moves=[[0, rows[0]], [2, rows[2]]], ciphertext=glyphs, crib=crib)
    return packet, dict(q=q, T=rows, plaintext=text)


def census(bridge, wall_end):
    checks, plants = [], []
    for index in range(25):
        n = 9 + index % 5
        kind = ("short", "full", "hidden", "impossible")[index % 4]
        if index == 24:
            kind = "different paths, same class"
            packet, planted = alternate_paths_toy()
            n = packet["n"]
        else:
            packet, planted = toy(n, 18820000 + index, kind)
        raw, expected, traces = brute(packet)
        seen = set()

        def visit(key):
            key_class = identity(key)
            assert key_class not in seen
            seen.add(key_class)
            assert (key_class, trace_signature(packet, key)) in traces

        status, _, stats = search(packet, True, process_time() + 60, wall_end, bridge, visit)
        assert status == "complete" and seen == expected, (index, status, len(seen), len(expected))
        checks.append(dict(index=index, cards=n, kind=kind, raw_keys=raw, classes=len(expected),
                           path_signatures=len(traces), encoded_classes=len(seen), stats=stats))
        if index in (1, 5, 9):
            free = dict(packet, moves=packet["moves"][:1], names=[])
            status, candidate, stats = search(free, True, process_time() + 60, wall_end, bridge)
            assert status == "key found"
            seen_planted = identity(candidate) == identity(planted)
            if not seen_planted:
                def find_planted(key):
                    if identity(key) == identity(planted):
                        raise PlantedFound
                try:
                    search(free, True, process_time() + 60, wall_end, bridge, find_planted)
                except PlantedFound:
                    seen_planted = True
            assert seen_planted, (index, candidate, planted)
            replay(free, candidate)
            plants.append(dict(index=index, cards=n, found_planted_class=True,
                               first_key_in_planted_class=identity(candidate) == identity(planted), stats=stats))
    assert sum(row["classes"] > 1 for row in checks) > 0
    assert any(row["path_signatures"] > row["classes"] for row in checks)
    assert any(row["raw_keys"] > row["classes"] for row in checks)
    canon_check = check_canonical(bridge, wall_end)
    return checks, plants, canon_check


def alternate_paths_toy():
    """Two legal rows use different intermediate paths for the same reads."""
    rng = Random(18820110)
    n, sites = 9, [0, 2, 4]
    q = rng.sample(range(n), n)
    catalog = list(raw_rows(n))
    rows = [catalog[0], rng.choice(catalog), rng.choice(catalog)]
    text = [[rng.randrange(3) for _ in range(length)] for length in (6, 5)]
    packet = dict(n=n, a=3, sites=sites, names=list(enumerate(q)),
                  moves=[[0, rows[0]], [2, rows[2]]],
                  ciphertext=encrypt(text, q, rows, sites), crib=text)
    return packet, dict(q=q, T=rows, plaintext=text)


def check_canonical(bridge, wall_end):
    packet, planted = alternate_paths_toy()
    observed = {}
    for row in raw_rows(packet["n"]):
        key = dict(planted, T=[planted["T"][0], row, planted["T"][2]])
        if encrypt(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]:
            observed[trace_signature(packet, key)] = key
    assert len(observed) == 2
    representatives = []
    for candidate in observed.values():
        status, key, _ = canonical(packet, candidate, process_time() + 15, wall_end, bridge)
        assert status == "key found" and identity(key) == identity(candidate)
        representatives.append(key)
    assert representatives[0] == representatives[1]
    return dict(paths=len(observed), distinct_representatives=1)


class PlantedFound(Exception):
    """The exact toy enumeration reached the planted reset-and-text class."""


def archived_controls(recall, intake, load):
    from rc1879_moves import key_grade

    def digest(value):
        return sha256((json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()).hexdigest()

    receipts = read(recall / "rc1879_stage0.json")["historical"]

    def pinned(name):
        return load(next(spec for spec in receipts if spec["path"].endswith("/" + name)))

    proposed = pinned("PILOT_600_PROPOSALS.json")["cases"]
    alternatives = [item for item in pinned("if1878_stage2.json")["cases"]
                    if item["supplied"] == 600 and item["status"] == "key found"]
    grouped = {}
    for tag in ("en0", "en1", "fi0"):
        source = intake["cases"][tag]
        packet, planted = load(source["packet"]), load(source["answer"])
        witness = load(proposed[f"l1249-pilot-600-{tag}"]["selected_menu"])
        signature = trace_signature(packet, planted)
        cases = []
        for case in alternatives:
            if case["deck"] != tag:
                continue
            rows = planted["T"].copy()
            for letter in case["letters"]:
                rows[letter] = witness["T"][letter]
            key = dict(planted, T=rows)
            assert case["reset_edits"] == case["plaintext_edits"] == []
            assert digest(key) == case["witness_sha256"]
            grade = key_grade(packet, planted, key)
            assert grade["status"] == "equivalence-class key" and grade["correct_letters"] == 1027
            assert identity(key) == identity(planted)
            trace = trace_signature(packet, key)
            cases.append(dict(letters=case["letters"], key_sha256=digest(key),
                              equal_class=True, equal_observed_paths=trace == signature))
        grouped[tag] = dict(class_sha256=digest(identity(planted)), alternatives=cases)
    assert [len(grouped[tag]["alternatives"]) for tag in ("en0", "en1", "fi0")] == [3, 1, 36]
    return grouped
