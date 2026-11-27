"""Exhaustive small-deck check of the path cut, including hidden letters."""

from itertools import combinations, permutations, product
from random import Random

from pc1898_cut import cpu, cut, key_fits, known_roots
from wr1784_repair import fits

SEED = 1898


def catalogue(n):
    identity = tuple(range(n))
    yield identity
    for size in (3, 4):
        for sites in combinations(range(n), size):
            for values in permutations(sites):
                if any(i == j for i, j in zip(sites, values, strict=True)):
                    continue
                row = list(identity)
                for i, j in zip(sites, values, strict=True):
                    row[i] = j
                if size == 3 or all(row[row[i]] == i for i in sites):
                    yield tuple(row)


def encrypt(text, q, rows, sites):
    deck = list(q)
    cipher = []
    for x in text:
        cipher.append(deck[sites[x]])
        shifted = deck[1:] + deck[:1]
        deck = [shifted[i] for i in rows[x]]
    return cipher


def fillings(crib, alphabet):
    for hidden in product(range(alphabet), repeat=crib.count(None)):
        letters = iter(hidden)
        yield tuple(next(letters) if x is None else x for x in crib)


def reset_constraints(n, text, cipher, rows, sites):
    """Map a read back to its reset slot by carrying slot IDs, independently."""
    deck = list(range(n))
    constraints = {}
    seen = {}
    for x, glyph in zip(text, cipher, strict=True):
        slot = deck[sites[x]]
        if constraints.get(slot, glyph) != glyph or seen.get(glyph, slot) != slot:
            return None
        constraints[slot] = glyph
        seen[glyph] = slot
        shifted = deck[1:] + deck[:1]
        deck = [shifted[i] for i in rows[x]]
    return constraints


def merge_names(parts, names):
    q, slots = dict(names), {g: i for i, g in names}
    for part in parts:
        for i, g in part.items():
            if q.get(i, g) != g or slots.get(g, i) != i:
                return None
            q[i] = g
            slots[g] = i
    return q


def toy(n, index, rng):
    a, sites = 3, [0, 2, 4]
    bank = tuple(catalogue(n))
    identity = bank[0]
    rows = (identity, rng.choice(bank), rng.choice(bank))
    q = rng.sample(range(n), n)
    # Cover unknown updates between anchors, both within an opening branch and
    # at the beginning of a message, plus one hidden final read.
    if index < 4:
        texts = [[rng.randrange(a) for _ in range(10)] for _ in range(3)]
        missing = [(3, 6), ((0 if index % 2 else 4), 9), (2, 3)]
    else:
        texts = [[rng.randrange(a) for _ in range(length)] for length in (6, 5)]
        missing = [(1, 5), (0,)]
    cribs = [[None if i in miss else x for i, x in enumerate(text)]
             for text, miss in zip(texts, missing, strict=True)]
    cipher = [encrypt(line, q, rows, sites) for line in texts]
    names = [(0, q[0])] if index % 3 == 0 else []
    packet = dict(n=n, a=a, sites=sites, moves=[(0, identity)], names=names,
                  ciphertext=cipher, crib=cribs)
    other = tuple(dict.fromkeys([rows[2], *rng.sample(bank, 3)]))
    released = [1, 2] if n == 6 and index % 2 == 0 else [1]
    stored = [(identity,), (), other]
    complete_domains = [bank if x in released else stored[x] for x in range(a)]
    possible_texts = [tuple(fillings(crib, a)) for crib in cribs]
    feasible = {x: set() for x in released}
    found_plant = False
    keys, move_tuples = 0, 0
    exact_witnesses = []
    for moves in product(*complete_domains):
        move_tuples += 1
        admissible = []
        for texts_here, encrypted in zip(possible_texts, cipher, strict=True):
            possible = [(text, pair) for text in texts_here
                        if (pair := reset_constraints(n, text, encrypted, moves, sites)) is not None]
            if not possible:
                break
            admissible.append(possible)
        if len(admissible) != len(cipher):
            continue
        for parts in product(*admissible):
            decoded, mappings = zip(*parts, strict=True)
            forced = merge_names(mappings, names)
            if forced is None:
                continue
            left = sorted(set(range(n)) - forced.keys())
            for rest in permutations(sorted(set(range(n)) - set(forced.values()))):
                reset = dict(forced) | dict(zip(left, rest, strict=True))
                ordering = [reset[i] for i in range(n)]
                exact_witnesses.append((moves, ordering, decoded))
                found_plant |= moves == rows and ordering == q
                keys += 1
            for x in released:
                feasible[x].add(moves[x])
    assert found_plant
    wrong_pool = {x: sorted(set(bank) - feasible[x]) for x in released}
    wrong_samples = {x: rng.sample(choices, min(len(choices), 16))
                     for x, choices in wrong_pool.items()}

    def audit(tables, counts, retained, paths, trace):
        assert trace["status"] == "COMPLETE"
        for moves, reset, decoded in exact_witnesses:
            key_fits(packet, tables, dict(T=moves, q=reset, plaintext=decoded), paths)
        wrong_moves = sum(len(bank) - len(feasible[x]) for x in released)
        removed = sum(len(bank) - counts[x] for x in released)
        sampled_removed = sum(not fits(row, tables[x], n)
                              for x in released for row in wrong_samples[x])
        assert 0 <= removed <= wrong_moves
        return dict(keys=keys, move_tuples=move_tuples, wrong_moves=wrong_moves, cut_wrong_moves=removed,
                    perturbed_moves=sum(map(len, wrong_samples.values())), cut_perturbed_moves=sampled_removed,
                    verified_planted=True, gap_fills_per_message=[len(t) for t in possible_texts])

    result = cut(f"toy_{n}_{index}", packet, known_roots(packet), stored, released, audit=audit, transient=True)
    return dict(n=n, case=index, **result["audit"], branches=result["tested"], discarded_branches=result["dead"])


def checks(cutoff):
    from ft1578_runtime import awake

    rng = Random(SEED)
    started = cpu()
    records = []
    for n in range(6, 11):
        for index in range(6):
            if awake() >= cutoff:
                raise TimeoutError("toy stage deadline")
            records.append(toy(n, index, rng))
    fields = ("keys", "move_tuples", "wrong_moves", "cut_wrong_moves", "perturbed_moves",
              "cut_perturbed_moves", "branches", "discarded_branches")
    return dict(seed=SEED, cases=records, cpu_seconds=round(cpu()-started, 6),
                **{field: sum(row[field] for row in records) for field in fields})
