"""Cross-check the crib reader against exhaustive chronological toy replay."""

from hashlib import sha256
from itertools import combinations, permutations
from math import factorial
from random import Random
import subprocess

from bc1958_run import (
    BINARY, OUT, ROOT, SOURCE, awake, clock, command, compile_native, confirm,
    environment, inputs, load_case, pin, prepare, read, write, zero_ranks, WORK,
)
from ra1941_practice import CASES, packet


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
    hidden = slots if trial % 3 == 0 else rng.sample(slots, 4 + trial % 3)
    case = packet(n, a, width, ciphertext, [[None] * len(line) for line in ciphertext],
                  sites=[-1] * (a - 1) + [sites[-1]],
                  q=[g if p not in hidden else -1 for p, g in enumerate(q)],
                  separator_row=pull)
    return seed, case, words


def signature(case, q, sites):
    observed = sorted({g for row in case["ciphertext"] for g in row})
    return tuple(sorted(sites)), tuple(q.index(g) for g in observed)


def exhaustive(case):
    """Enumerate physical reset assignments and all compatible completions."""
    n, a = case["n"], case["a"]
    space = case["sites"][-1]
    pull = case["separator_row"]
    reset = tuple(range(n))
    origins = {g: p for p, g in enumerate(case["q"]) if g >= 0}
    banks = [frozenset(b) for b in combinations(reset, a) if space in b and independent(b, n)]
    stream = [(t == 0, g, clue)
              for line, crib in zip(case["ciphertext"], case["crib"], strict=True)
              for t, (g, clue) in enumerate(zip(line, crib, strict=True))]
    observed = sorted({g for _, g, _ in stream})
    representatives, texts = set(), {}
    named_keys = 0

    def walk(i, deck, reads, labels, compatible, occupied):
        nonlocal named_keys
        if i == len(stream):
            free_names = a - len(labels)
            unnamed = {}
            orbit = tuple(labels[p] if p in labels else a + unnamed.setdefault(p, len(unnamed))
                          for p in reads)
            texts[orbit] = factorial(free_names) // factorial(free_names - len(unnamed))
            for bank in compatible:
                key = tuple(sorted(bank)), tuple(origins[g] for g in observed)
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
            remaining = [bank for bank in compatible if site in bank]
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
            advanced = deck[1:] + deck[:1]
            after = tuple(advanced[p] for p in pull) if site == space else advanced
            origins[glyph] = origin
            walk(i + 1, after, reads + (site,), next_labels, remaining, occupied | {origin})
        if not already:
            origins.pop(glyph, None)

    walk(0, reset, (), {space: a - 1}, banks, set(origins.values()))
    return representatives, named_keys, sum(texts.values())


def run():
    environment(WORK / "tmp")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = read(OUT / "STAGE1_START.json")["deadline"]
    compile_native(SOURCE, BINARY)
    data = dict(status="IN_PROGRESS", source=pin(SOURCE), binary=pin(BINARY), toys=[], full_keys={})
    for trial in range(24):
        seed, original, words = toy(trial, "plant")
        wrong_seed, _, wrong = toy(trial, "wrong")
        for tag, k, letters in (("0", 0, words), ("2", 2, words), ("5", 5, words),
                                ("wrong", 7, wrong)):
            if awake() >= end:
                raise TimeoutError("Stage 1 toy validation deadline reached")
            case = original | {"crib": [row[:k] + [None] * (len(row) - k) for row in letters]}
            expected, named_keys, texts = exhaustive(case)
            assert bool(expected) == (tag != "wrong"), (trial, tag, len(expected))
            paths = prepare("toys", f"{trial:02}-{tag}", case, zero_ranks(case))
            subprocess.run(command(BINARY, paths, 45, end), cwd=ROOT, check=True, timeout=60)
            status, keys = confirm(paths, case)
            assert status["exhausted"] and status["exact_text_count"]
            assert expected == {signature(case, key["q"], key["sites"]) for key in keys}
            assert len(expected) == len(keys) == status["mechanical_keys"]
            assert named_keys == int(status["labelled_keys"])
            assert texts == int(status["distinct_texts_at_least"])
            data["toys"].append(dict(trial=trial, crib=tag, k=k, seed=seed,
                                     wrong_seed=wrong_seed if tag == "wrong" else None,
                                     cards=case["n"], letters=case["a"], width=case["width"],
                                     reset_withheld=all(p < 0 for p in case["q"]),
                                     mechanical_keys=len(keys), labelled_keys=named_keys,
                                     texts=texts, nodes=status["nodes"], input=pin(paths["wire"]),
                                     keys=pin(paths["keys"])))
        write(OUT / "STAGE1.json", data)
    prior, _ = inputs()
    for label in CASES:
        case, answer = load_case(prior, label, "plant")
        case.update({key: answer[key] for key in ("sites", "q")})
        case["crib"] = [row[:24] + [None] * (len(row) - 24) for row in answer["plaintext"]]
        paths = prepare("full-key", label, case, zero_ranks(case))
        subprocess.run(command(BINARY, paths, 45, end), cwd=ROOT, check=True, timeout=60)
        status, keys = confirm(paths, case)
        assert status["exhausted"] and status["mechanical_keys"] == 1
        assert keys[0]["plaintext"] == answer["plaintext"]
        data["full_keys"][label] = dict(messages=len(case["ciphertext"]),
                                       characters=sum(map(len, case["ciphertext"])),
                                       nodes=status["nodes"], input=pin(paths["wire"]),
                                       keys=pin(paths["keys"]))
    data.update(status="PASS", checkpoint=clock())
    write(OUT / "STAGE1.json", data)
    print("Stage 1 passed 72 correct-crib comparisons, 24 wrong cribs and four full keys", flush=True)


if __name__ == "__main__":
    run()
