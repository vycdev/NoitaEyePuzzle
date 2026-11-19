"""Compare pure legality and bounded-distance proof verdicts with finite enumeration."""
from itertools import chain
from pathlib import Path
from random import Random
import sys

from pf1474_common import checkpoint, load, write
from pf1474_engine import add_distance, build, distance, hidden_positions, witness

from pysat.solvers import Cadical300
from cl1466_checks import exhaust, toy_root
from cl1466_engine import LayoutCase
from cs1464_checks import banks, brute_force, frozen_key
from nm1399_run import encrypt

TOY_SEED = 147420261119
TOYS = 24


def sample(rng, i):
    n, a = 7, 2 if i % 3 else 3
    deck = rng.sample(range(n), n)
    stride = rng.choice((1, 2, 3, 4, 5)) if i % 2 else 1
    readers = [0, stride] + ([2*stride % n] if a == 3 else [])
    while (readers[0]-1) % n in readers:
        readers[-1] = rng.choice([j for j in range(1, n-1) if j not in readers])
    names = dict(zip(range(3 if a == 2 else 4), deck))
    rows = [rng.choice(choices) for choices in banks(tuple(readers))]
    case = LayoutCase(n, a, names, {0: list(range(n))}, [], [], "", "", readers)
    usable = 1 if i % 6 == 0 else a
    prefix = [rng.randrange(usable) for _ in range(2)]
    first = prefix + [rng.randrange(usable) for _ in range(9 + i % 8)]
    duplicate = i % 4 == 0
    second = first.copy() if duplicate else first[:4] + [rng.randrange(usable) for _ in range(8)]
    text = [first, second]
    case.ciphertext = encrypt(case.packet(), deck, rows, text)
    case.crib = [[x if j < 2 or (i % 3 == 2 and j == 6) else None
                  for j, x in enumerate(body)] for body in text]
    return case, text, duplicate


def all_keys(case, root):
    found = {}
    with Cadical300() as solver:
        encoding = build(solver, case, root)
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = encoding.candidate(values)
            data = witness(encoding, values)
            signature = frozen_key(key["q"], key["T"])
            assert signature not in found
            found[signature] = tuple(map(tuple, data["plaintext"]))
            encoding.block(key, pushes)
    return found


def run(output):
    rng = Random(TOY_SEED)
    rows = []
    for i in range(TOYS):
        case, truth, duplicate = sample(rng, i)
        root = toy_root(case)
        expected = brute_force(case)
        assert expected and exhaust(case, root) == all_keys(case, root) == expected
        texts = sorted(set(expected.values()))
        hidden = hidden_positions(case)
        reference = rng.choice(texts)
        farthest = max(distance(hidden, reference, text) for text in texts)
        radii = sorted({0, 1, len(hidden)//8, len(hidden)//3,
                        max(0, farthest-1), farthest, len(hidden)})
        results = []
        for radius in radii:
            with Cadical300() as solver:
                encoding = build(solver, case, root)
                add_distance(encoding, reference, radius)
                exists = solver.solve()
                assert exists == (farthest > radius)
                if exists:
                    far = witness(encoding, set(solver.get_model()))["plaintext"]
                    assert tuple(map(tuple, far)) in texts and distance(hidden, reference, far) > radius
                results.append(dict(radius=radius, status="SAT" if exists else "UNSAT"))
        rows.append(dict(trial=i, keys=len(expected), texts=len(texts), hidden=len(hidden),
                         readers=case.readers, duplicate_path=duplicate, farthest=farthest, queries=results))
    results = [query for query in chain.from_iterable(row["queries"] for row in rows)]
    assert {result["status"] for result in results} == {"SAT", "UNSAT"}
    write(output, dict(status="PASS", seed=TOY_SEED, toys=len(rows), keys=sum(r["keys"] for r in rows),
                       texts=sum(r["texts"] for r in rows), queries=len(results),
                       sat=sum(q["status"] == "SAT" for q in results), cases=rows))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
