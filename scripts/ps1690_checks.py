"""Check exact projected pools and binary64 scores against literal practice oracles."""

from itertools import permutations, product
from random import Random
from unittest.mock import patch

import numpy as np

from fm1577_common import awake
from ore1638_checks import literal_emit, literal_read
from pr1688_search import pair_search, search_pair
from ps1690_search import LIB, unseen
from ps1690_stream import Readings, score_pool
from sr1652_pool import score_profiles


def tiny(stop):
    rng = Random(16900001)
    # Sparse alphabet inside the scoring alphabet, including many exact score ties.
    tables = {order: np.zeros(27**order) for order in (3, 4, 5)}
    for order, table in tables.items():
        for letters in product(range(3), repeat=order):
            tag = 0
            for letter in letters:
                tag = 27*tag + letter
            table[tag] = -rng.randint(1, 80) / 7
    rows = list(map(list, permutations(range(4))))
    sites = [0, 1, 3]
    trials, result = 0, []
    reference = LIB / "reference" / "deadline.dylib"
    for attempt in range(1, 1500):
        if len(result) == 8:
            break
        n, a = 4, 3
        suffix_only = len(result) % 2 == 1
        pair = (0, 1)
        q = rng.sample(range(n), n)
        key = dict(q=q, T=rng.choices(rows, k=a))
        truth = dict(q=q, T=rng.choices(rows, k=2)+[key["T"][2]])
        reading = [[2, 0] + rng.choices(range(a), k=10) if suffix_only else
                   [0, 1] + rng.choices(range(a), k=10) for _ in range(3)] * 3
        cipher = literal_emit(reading, truth, sites)
        if len(result) == 6:
            cipher[0][0] = (cipher[0][0]+1) % n
        crib = [line[:2]+[None]*10 for line in reading]
        fixed = [line.copy() for line in crib]
        if len(result) in (2, 3):
            fixed[0] = reading[0]
        packet = dict(n=n, a=a, sites=sites, names=[], moves=[], crib=crib, ciphertext=cipher)
        literal = set()
        for moves in product(rows, repeat=2):
            trial = key | dict(T=list(moves)+[key["T"][2]])
            outcome = literal_read(packet, trial, fixed)
            if outcome is not None:
                literal.add(tuple(map(bytes, outcome)))
        if not literal and len(result) != 6:
            continue
        if len(result) < 6 and len(literal) < 2:
            continue
        trials += len(rows)**2
        materialized = {}
        old = search_pair(packet, key, fixed, pair, reference, stop, materialized, 200_000,
                          LIB / "tiny-reference.bin")
        pool = Readings(packet)
        # Insert a repeated known reading as stock to test exact union dedup.
        base = Readings(packet)
        if materialized and len(result) % 3 == 0:
            first = next(iter(materialized))
            base[first] = materialized[first]
            pool[first] = materialized[first]
            pool[first] = materialized[first]
        if suffix_only:
            new = unseen(packet, key, fixed, pair, stop, pool, lambda _: None)
        else:
            new = pair_search(packet, key, fixed, pair, LIB / "deadline.dylib", stop, pool, float("inf"))
        assert new["status"] == old["status"] == "COMPLETE", (new, old)
        assert len(pool) == len(literal) and all(reading in pool for reading in literal)
        assert set(materialized) == literal
        order = list(base.entries)
        if order:
            first = next(iter(materialized))
            materialized = {first: materialized[first]} | materialized
        texts = list(materialized)
        bodies = [np.frombuffer(b"".join(text[b] for text in texts), dtype=np.uint8).reshape(len(texts), 12)
                  for b in range(9)]

        def witness(i):
            rows = key["T"].copy()
            for row, replacement in materialized[texts[i]]:
                rows[row] = list(replacement)
            return dict(q=q, T=rows, plaintext=[list(line) for line in texts[i]])

        expected = score_profiles(tables, bodies, packet, len(texts), witness, fixed)
        with patch("ps1690_stream.BATCH", 3):
            actual = score_pool(pool, tables, packet, key, fixed, stop)
        assert expected == actual, (attempt, len(literal))
        result.append(dict(attempt=attempt, suffix_only=suffix_only, distinct_readings=len(literal),
                           pair_models=len(rows)**2, exact_scores_witnesses=True))
    assert len(result) == 8 and awake() < stop
    return dict(status="PASS", cases=result, literal_pair_assignments=trials,
                counts_scores_and_witnesses_equal=True)
