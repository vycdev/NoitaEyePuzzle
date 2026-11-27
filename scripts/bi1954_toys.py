"""Independent exhaustive physical checks for the Separator reader bank."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial
from random import Random
import subprocess

from bi1954_run import (
    BINARY, OUT, ROOT, SOURCE, CASES, clock, command, compile_native,
    confirm, inputs, load_case, pin, prepare, read, write,
)
from ra1941_practice import packet


def seed(trial):
    return int.from_bytes(sha256(f"BANKINFER1954/toy/{trial}".encode()).digest()[:8], "big")


def independent_sites(sites, n):
    return not any((p + 1) % n in sites for p in sites)


def toy(trial, hide_space):
    rng = Random(seed(trial))
    n = 11 + trial % 7
    a = min(4 + trial % 3, n // 2)
    if trial in (0, 1, 2, 27, 28, 29):
        n, a = 11, 4
    width = 3 + trial % 3
    places = list(range(n))
    legal = [b for b in combinations(places, a) if independent_sites(b, n)]
    readers = rng.sample(rng.choice(legal), a)
    q = rng.sample(places, n)
    support = rng.sample(places, width)
    dest = rng.choice([p for p in permutations(support)
                       if all(x != y for x, y in zip(support, p, strict=True))])
    pull = places.copy()
    for x, y in zip(support, dest, strict=True):
        pull[x] = y
    alphabet = list(range(a - (trial % 5 == 0)))
    if trial % 5 == 0:
        alphabet[-1] = a - 1
    shared = [rng.choice(alphabet) for _ in range(2)]
    words = [shared + [rng.choice(alphabet) for _ in range(5 + j)] for j in range(3)]
    ciphertext = []
    for word in words:
        deck = q.copy()
        line = []
        for x in word:
            line.append(deck[readers[x]])
            deck = deck[1:] + deck[:1]
            if x == a - 1:
                deck = [deck[p] for p in pull]
        ciphertext.append(line)
    if trial % 4 == 3:
        ciphertext[-1][4] = (ciphertext[-1][4] + 1) % n
    hidden = set(rng.sample(places, 4 + trial % 3))
    q_hint = [g if p not in hidden else -1 for p, g in enumerate(q)]
    if trial in (0, 1, 2, 27, 28, 29):
        q_hint = [-1] * n
    sites = [-1] * a
    if not hide_space:
        sites[-1] = readers[-1]
    return packet(n, a, width, ciphertext, [[None] * len(x) for x in ciphertext],
                  sites=sites, q=q_hint, separator_row=pull)


def signature(case, q, sites):
    locations = {g: p for p, g in enumerate(q)}
    observed = sorted(set(g for line in case["ciphertext"] for g in line))
    return sites[-1], tuple(sorted(sites)), tuple(locations[g] for g in observed)


def exhaustive(case):
    """Assign new cards by literal chronological replay and enumerate spare sites."""
    n, a = case["n"], case["a"]
    target = case["sites"][-1]
    pull = case["separator_row"]
    init = tuple(range(n))
    positions = {g: p for p, g in enumerate(case["q"]) if g >= 0}
    legal = [frozenset(b) for b in combinations(init, a) if independent_sites(b, n)]
    observed = sorted(set(g for line in case["ciphertext"] for g in line))
    stream = [(t == 0, g) for line in case["ciphertext"] for t, g in enumerate(line)]
    mechanics, orbits = set(), {}
    key_count = 0

    def walk(i, deck, live, reads, space, occupied):
        nonlocal key_count
        if i == len(stream):
            orbit, seen = [], {}
            for site in reads:
                orbit.append(-1 if site == space else seen.setdefault(site, len(seen)))
            orbits[tuple(orbit)] = factorial(a - 1) // factorial(a - 1 - len(seen))
            for bank in legal:
                if live <= bank:
                    key = space, tuple(sorted(bank)), tuple(positions[g] for g in observed)
                    assert key not in mechanics
                    mechanics.add(key)
                    key_count += factorial(a - 1) * factorial(n - len(positions))
            return
        reset, glyph = stream[i]
        if reset:
            deck = init
        bound = glyph in positions
        origins = (positions[glyph],) if bound else set(init) - occupied
        for origin in origins:
            site = deck.index(origin)
            readers = live | {site}
            if readers != live and not any(readers <= b for b in legal):
                continue
            advanced = deck[1:] + deck[:1]
            next_deck = tuple(advanced[p] for p in pull) if site == space else advanced
            positions[glyph] = origin
            walk(i + 1, next_deck, readers, reads + (site,), space, occupied | {origin})
        if not bound:
            positions.pop(glyph, None)

    for space in init if target < 0 else (target,):
        walk(0, init, {space}, (), space, set(positions.values()))
    return mechanics, key_count, sum(orbits.values())


def summary(status):
    return {k: status[k] for k in (
        "status", "cpu_seconds", "nodes", "mechanical_keys", "labelled_keys",
        "distinct_texts_at_least", "reader_values_removed", "reader_propagation_conflicts",
        "peak_bound_read_sites",
    )}


def run_validation():
    end = read(OUT / "STAGE1_START.json")["deadline"]
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    compile_native(SOURCE, BINARY)
    counts, replays = Counter(), {}
    result = dict(status="IN_PROGRESS", source=pin(SOURCE), binary=pin(BINARY),
                  toys=[], full_key_replays=replays)
    for trial in range(32):
        assert clock()["awake_clock"] < end
        hide_space = trial >= 24
        case = toy(trial, hide_space)
        oracle, key_count, text_count = exhaustive(case)
        a = case["a"]
        ranks = [[0] * a] * (a + 1)**2
        paths = prepare("toys", f"{trial:02}", case, ranks)
        subprocess.run(command(BINARY, paths, 45, end), cwd=ROOT, check=True, timeout=60)
        status, keys = confirm(paths, case)
        found = {signature(case, key["q"], key["sites"]) for key in keys}
        assert status["exhausted"] and status["exact_text_count"]
        assert found == oracle and len(found) == len(keys) == status["mechanical_keys"]
        assert (int(status["labelled_keys"]), int(status["distinct_texts_at_least"])) == (
            key_count, text_count)
        row = dict(trial=trial, seed=seed(trial), space_withheld=hide_space,
                   all_reset_positions_withheld=all(p < 0 for p in case["q"]),
                   cards=case["n"], letters=a, width=case["width"], solver=summary(status),
                   input=pin(paths["wire"]), keys=pin(paths["keys"]))
        counts["withheld" if hide_space else "supplied"] += 1
        result["toys"].append(row)
        write(OUT / "STAGE1.json", result)
    prior, ranks = inputs()
    for label in CASES:
        assert clock()["awake_clock"] < end
        case, answer = load_case(prior, label, "plant")
        case.update({k: answer[k] for k in ("sites", "q")})
        paths = prepare("full-keys", label, case, ranks[label[:2].lower()])
        subprocess.run(command(BINARY, paths, 45, end), cwd=ROOT, check=True, timeout=60)
        status, keys = confirm(paths, case)
        assert status["exhausted"] and status["mechanical_keys"] == 1 and len(keys) == 1
        assert keys[0]["plaintext"] == answer["plaintext"]
        replays[label] = dict(messages=len(case["ciphertext"]),
                              characters=sum(map(len, keys[0]["plaintext"])), solver=summary(status),
                              input=pin(paths["wire"]), keys=pin(paths["keys"]))
    result.update(status="PASS", counts=dict(counts), finish=clock())
    write(OUT / "STAGE1.json", result)
    print(f"{counts['supplied']} supplied-site and {counts['withheld']} withheld-site toy checks; "
          f"{len(replays)} full-key replays", flush=True)
