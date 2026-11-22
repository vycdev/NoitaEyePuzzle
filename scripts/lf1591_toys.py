"""Recreate the frozen 1587 toys and compare complete physical key sets."""
from itertools import permutations
from random import Random

from cg1426_pool import ProjectedModel
from fm1577_common import awake, encrypt, replay
from fr1587_free import TOY_SEED, signature
from sc1409_sat import FixedValues
from wr1580_toys import brute


def keys(solver_factory, build, packet, prepare):
    with solver_factory() as solver:
        pool = build(solver, packet)
        if pool.names is not None:
            prepare(solver, pool)
        values = ProjectedModel(FixedValues(solver))
        observed = set()
        while solver.solve():
            key = pool.extract(values)
            assert replay(packet | {"sites": key["readers"]}, key, "W4") == len(packet["crib"])
            item = signature(key)
            assert item not in observed
            observed.add(item)
            pool.block_key(key)
    return observed


def toys(solver_factory, build, prepare):
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7):
        start = awake()
        readers = list(permutations(range(n), 2))
        moves = [(row, tuple((old+1) % n for old in row))
                 for row in permutations(range(n))
                 if sum(dest != old for dest, old in enumerate(row)) <= 4]
        q = rng.sample(range(n), n)
        rows = [list(range(n)), list(rng.choice(moves)[0])]
        text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
        plant = dict(n=n, a=2, names=[], moves=[], crib=text, sites=None, lm="-",
                     source_model="-", ciphertext=encrypt(text, q, rows, rng.choice(readers)))
        trials = [("plant", plant)]
        if n == 5:
            a, b = next((i, j) for i in range(len(text)) for j in range(i) if text[i][0] == text[j][0])
            conflict = [body[:] for body in plant["ciphertext"]]
            assert conflict[a][0] == conflict[b][0]
            conflict[a][0] = (conflict[a][0]+1) % n
            trials.append(("conflict", plant | {"ciphertext": conflict}))
        for label, packet in trials:
            expected = {(sites, reset, rows) for sites, keys_for_layout in
                        zip(readers, brute(n, readers, text, packet["ciphertext"], moves),
                            strict=True) for reset, rows in keys_for_layout}
            observed = keys(solver_factory, build, packet, prepare)
            assert observed == expected, (n, label, len(expected-observed), len(observed-expected))
            results.append(dict(cards=n, label=label, models=len(observed),
                                row_pairs=len(readers)*len(moves)**2, elapsed=awake()-start))
    assert [trial["models"] for trial in results] == [50, 0, 72, 105]
    return dict(status="PASS", seed=TOY_SEED, trials=results,
                row_pairs=sum(row["row_pairs"] for row in results))
