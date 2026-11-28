"""Compare the unknown-space reader with exhaustive physical toy replay."""

from functools import cache
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial
from random import Random
import json
import subprocess

from ra1941_practice import CASES, packet, witness
from sf1965_run import (
    BINARY, OUT, SOURCE, WORK, awake, begin, checkpoint, compile_native,
    command, environment, frozen_prior, load_case, pin, prepare, read, replay, write,
)


def independent(sites, n):
    return not any((p + 1) % n in sites for p in sites)


def toy(trial, role):
    seed = int.from_bytes(sha256(f"BANKCRIB1958/{trial}/{role}".encode()).digest()[:8], "big")
    rng = Random(seed)
    n, a, width = 11 + trial % 7, min(4 + trial % 3, (11 + trial % 7) // 2), 3 + trial % 3
    slots = list(range(n))
    legal = [b for b in combinations(slots, a) if independent(b, n)]
    sites = rng.sample(rng.choice(legal), a)
    q = rng.sample(slots, n)
    support = rng.sample(slots, width)
    pull = slots.copy()
    order = rng.choice([row for row in permutations(support)
                        if all(p != g for p, g in zip(support, row, strict=True))])
    for p, g in zip(support, order, strict=True):
        pull[p] = g
    # Shared first two letters, then two guaranteed distinct branches.
    first = [rng.randrange(a) for _ in range(2)]
    forks = rng.sample(range(a), 3)
    words = [first + [fork] + rng.choices(range(a), k=5 + i) for i, fork in enumerate(forks)]
    ciphertext = []
    for word in words:
        deck = q.copy()
        line = []
        for x in word:
            line.append(deck[sites[x]])
            deck = deck[1:] + deck[:1]
            if x == a - 1:
                deck = [deck[p] for p in pull]
        ciphertext.append(line)
    # Keep the exhaustive oracle finite while retaining fully hidden toy resets.
    hidden = slots if n <= 12 and trial % 2 == 0 else rng.sample(slots, 4 + trial % 4)
    case = packet(n, a, width, ciphertext, [[None] * len(line) for line in ciphertext],
                  sites=[-1] * a,
                  q=[g if p not in hidden else -1 for p, g in enumerate(q)],
                  separator_row=pull)
    return seed, case, words, q, sites


def fixed_space_oracle(case, space):
    """Enumerate physical reset assignments and all compatible completions."""
    n, a = case["n"], case["a"]
    pull = case["separator_row"]
    reset = tuple(range(n))
    origins = {g: p for p, g in enumerate(case["q"]) if g >= 0}
    banks = [frozenset(b) for b in combinations(reset, a) if space in b and independent(b, n)]
    bank_membership = [sum(1 << j for j, bank in enumerate(banks) if p in bank) for p in reset]
    stream = [(t == 0, g, clue)
              for line, crib in zip(case["ciphertext"], case["crib"], strict=True)
              for t, (g, clue) in enumerate(zip(line, crib, strict=True))]
    observed = sorted({g for _, g, _ in stream})
    representatives, texts = set(), {}
    named_keys = 0

    @cache
    def advance(deck, separator):
        advanced = deck[1:] + deck[:1]
        return tuple(advanced[p] for p in pull) if separator else advanced

    def walk(i, deck, reads, labels, compatible, occupied):
        nonlocal named_keys
        if i == len(stream):
            free_names = a - len(labels)
            unnamed = {}
            orbit = tuple(labels[p] if p in labels else a + unnamed.setdefault(p, len(unnamed))
                          for p in reads)
            texts[orbit] = factorial(free_names) // factorial(free_names - len(unnamed))
            while compatible:
                low = compatible & -compatible
                bank = banks[low.bit_length() - 1]
                compatible ^= low
                key = space, tuple(sorted(bank)), tuple(origins[g] for g in observed)
                assert key not in representatives
                representatives.add(key)
                named_keys += factorial(free_names) * factorial(n - len(origins))
            return
        starts, glyph, clue = stream[i]
        if starts:
            deck = reset
        already = glyph in origins
        candidates = (origins[glyph],) if already else set(reset) - occupied
        for origin in candidates:
            site = deck.index(origin)
            remaining = compatible & bank_membership[site]
            if not remaining:
                continue
            next_labels = labels
            if clue is not None:
                if site in labels:
                    if labels[site] != clue:
                        continue
                elif clue in labels.values():
                    continue
                else:
                    next_labels = labels | {site: clue}
            after = advance(deck, site == space)
            origins[glyph] = origin
            walk(i + 1, after, reads + (site,), next_labels, remaining, occupied | {origin})
        if not already:
            origins.pop(glyph, None)

    walk(0, reset, (), {space: a - 1}, (1 << len(banks)) - 1, set(origins.values()))
    return representatives, named_keys, texts


def signature(case, q, sites):
    observed = sorted({g for row in case["ciphertext"] for g in row})
    return sites[-1], tuple(sorted(sites)), tuple(q.index(g) for g in observed)


def exhaustive(case):
    keys, key_count, texts = set(), 0, {}
    for space in range(case["n"]):
        acquired, count, orbits = fixed_space_oracle(case, space)
        assert keys.isdisjoint(acquired)
        keys.update(acquired)
        key_count += count
        for orbit, mass in orbits.items():
            assert texts.get(orbit, mass) == mass
            texts[orbit] = mass
    return keys, key_count, sum(texts.values())


def count_texts(case, keys):
    fixed = {x for row in case["crib"] for x in row if x is not None} | {case["a"] - 1}
    free = case["a"] - len(fixed)
    texts = {}
    for key in keys:
        new_names = {}
        pattern = tuple(x if x in fixed else case["a"] + new_names.setdefault(x, len(new_names))
                        for row in key["plaintext"] for x in row)
        mass = factorial(free) // factorial(free - len(new_names))
        assert mass == int(key["text_orbit_mass"])
        assert texts.setdefault(pattern, mass) == mass
    return sum(texts.values())


def run_native(case, group, tag, end):
    paths = prepare(group, tag, case)
    with paths["errors"].open("w") as stderr:
        subprocess.run(command(BINARY, paths, 60, end), stderr=stderr, check=True,
                       timeout=min(100, end - awake() + 2))
    status = read(paths["receipt"])
    keys = [json.loads(line) for line in paths["keys"].read_text().splitlines()]
    trajectories = set()
    for key in keys:
        replay(case, key, trajectories)
    assert status["exhausted"]
    assert len(keys) == status["mechanical_keys"]
    signatures = {signature(case, key["q"], key["sites"]) for key in keys}
    assert len(signatures) == len(keys)
    return status, signatures, keys, paths


def run():
    environment(WORK / "tmp")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 3000)
    compile_native(SOURCE, BINARY)
    data = dict(status="IN_PROGRESS", source=pin(SOURCE), binary=pin(BINARY),
                toys=[], full_keys={}, renamings=[])
    for trial in range(24):
        seed, original, words, q, sites = toy(trial, "plant")
        wrong_seed, _, wrong, _, _ = toy(trial, "wrong")
        for tag, k, letters in (("0", 0, words), ("2", 2, words), ("5", 5, words), ("wrong", 7, wrong)):
            if awake() >= end:
                raise TimeoutError("Stage 1 toy validation deadline reached")
            case = original | {"crib": [row[:k] + [None] * (len(row) - k) for row in letters]}
            expected, key_count, texts = exhaustive(case)
            assert bool(expected) == (tag != "wrong"), (trial, tag, len(expected))
            status, signatures, keys, paths = run_native(case, "toys", f"{trial:02}-{tag}", end)
            assert signatures == expected
            assert key_count == int(status["labelled_keys"])
            assert texts == count_texts(case, keys)
            bound = int(status["distinct_texts_at_least"])
            assert bound == texts if status["exact_text_count"] else bound <= texts
            if tag != "wrong":
                assert signature(case, q, sites) in signatures
                replay(case, dict(q=q, sites=sites, separator_row=case["separator_row"],
                                  plaintext=words), set())
            data["toys"].append(dict(trial=trial, crib=tag, k=k, seed=seed, cards=case["n"],
                                     wrong_seed=wrong_seed if tag == "wrong" else None,
                                     mechanical_keys=len(expected), labelled_keys=key_count,
                                     texts=texts, native_text_count_exact=status["exact_text_count"],
                                     nodes=status["nodes"], input=pin(paths["wire"]),
                                     keys=pin(paths["keys"])))
            if tag == "5" and trial < 8:
                space = case["a"] - 1
                mapping = [(x + 1) % space for x in range(space)] + [space]
                renamed = case | {"crib": [[x if x is None else mapping[x] for x in row]
                                           for row in case["crib"]]}
                other, other_sigs, _, renamed_paths = run_native(renamed, "toys", f"{trial:02}-renamed", end)
                assert signatures == other_sigs
                for field in ("status", "mechanical_keys", "labelled_keys", "distinct_texts_at_least"):
                    assert status[field] == other[field], (trial, field)
                data["renamings"].append(dict(trial=trial, mapping=mapping, status=other["status"],
                                              keys=other["mechanical_keys"], labelled_keys=key_count,
                                              text_count=texts, input=pin(renamed_paths["wire"]),
                                              witnesses=pin(renamed_paths["keys"])))
        write(OUT / "STAGE1.json", data)
        print(f"Toy {trial + 1}/24", flush=True)
    for label in CASES:
        case, answer = load_case(frozen_prior(), label, "plant")
        case.update({field: answer[field] for field in ("sites", "q")})
        case["crib"] = [row[:24] + [None] * (len(row) - 24) for row in answer["plaintext"]]
        status, _, keys, paths = run_native(case, "full-key", label, end)
        assert len(keys) == 1 and keys[0]["plaintext"] == answer["plaintext"]
        assert witness(case, keys[0]) == sum(map(len, case["ciphertext"]))
        data["full_keys"][label] = dict(messages=len(case["ciphertext"]),
                                       characters=sum(map(len, case["ciphertext"])),
                                       nodes=status["nodes"], input=pin(paths["wire"]),
                                       keys=pin(paths["keys"]))
    data["status"] = "PASS"
    checkpoint("STAGE1", **data)


if __name__ == "__main__":
    run()
