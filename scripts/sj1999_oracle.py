"""Compare complete seeded SAT key sets with physical toy enumeration."""
from hashlib import sha256
import json
from random import Random
import sys

from ft1578_runtime import environment, write
from jc1962_cases import replay
from jc1962_toys import exhaust, moves, toy_encode
from jl1966_cases import at_zero, hide
from jl1966_model import build, next_key
from sj1999_seed import SEEDS, solver_seed


def toy(variant, kind):
    rng = Random(1999000 + 10 * variant + kind)
    n = 5 + variant % 3
    width = 2 + variant % 2
    count = 3 + variant % 2
    q = rng.sample(range(n), n)
    sites = rng.sample(range(n), count)
    move = rng.choice(list(moves(n, width)))
    if kind == 0:
        ciphertext = [[0, 0]]
        prefixes = [[0, 0]]
    else:
        length = 3 if kind == 1 else 14
        plain = [[a] + rng.choices(range(count), k=length - 1) for a in range(count)]
        ciphertext = toy_encode(sites, q, move, plain)
        prefixes = [line[:2] for line in plain] if kind == 1 else plain
    return at_zero(hide(dict(n=n, width=width, reader_count=count,
                             ciphertext=ciphertext, prefixes=prefixes)))


def signature(key):
    return json.dumps(key, sort_keys=True, separators=(",", ":"))


def all_sat_keys(case, seed):
    with solver_seed(seed):
        model = build(case)
    ordered = []
    try:
        while key := next_key(model):
            replay(case, key)
            ordered.append(signature(key))
            model.block_joint_key(key["q"], key["separator_row"], key["sites"])
        return ordered, model.solver.accum_stats()
    finally:
        model.solver.delete()


def digest(keys):
    return sha256("\n".join(keys).encode()).hexdigest()


def audit(path):
    rows = []
    for variant in range(4):
        for kind in range(3):
            case = toy(variant, kind)
            expected = sorted(map(signature, exhaust(case)))
            assert expected == sorted(set(expected))
            trials = []
            for seed in SEEDS:
                keys, stats = all_sat_keys(case, seed)
                assert sorted(keys) == expected, (variant, kind, seed, len(keys), len(expected))
                trials.append(dict(seed=seed, order_sha256=digest(keys), stats=stats))
            rows.append(dict(variant=variant, kind=kind, n=case["n"], width=case["width"],
                             key_count=len(expected), key_set_sha256=digest(expected), trials=trials))
    assert any(row["key_count"] > 1 for row in rows)
    assert any(row["key_count"] == 1 for row in rows)
    assert any(row["key_count"] == 0 for row in rows)
    signatures = {seed: digest([json.dumps(row["trials"][seed], sort_keys=True) for row in rows])
                  for seed in SEEDS}
    # A change in just the seed label cannot count as a changed search.
    behavior = {seed: digest([json.dumps({k: v for k, v in row["trials"][seed].items() if k != "seed"},
                                          sort_keys=True) for row in rows]) for seed in SEEDS}
    assert len(set(behavior.values())) == len(SEEDS), behavior
    write(path, dict(status="PASS", cases=rows, seed_receipt_sha256=signatures,
                     behavior_sha256=behavior, keys=sum(row["key_count"] for row in rows)))


if __name__ == "__main__":
    from pathlib import Path

    output = Path(sys.argv[1])
    environment(output.parent / "generated")
    audit(output)
