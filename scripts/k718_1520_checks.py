"""Check the shorter framing against the frozen practice puzzle encodings."""
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from k718_1520_run import prefix_sizes
import kn25_1493_checks as frozen
from ds1484_checks import banks, brute, signature
from sc1409_replay_io import Case, read, text_hash, write


def toys(output):
    # The frozen 1493 ten-toy harness, with the wrapper's rounding applied to each line.
    rng = Random(1493_000_000)
    results = []
    n = 7
    for trial in range(10):
        a = 2 if trial % 2 == 0 else 3
        readers = [n * x // a for x in range(a)]
        sites = list(range(n))
        moves = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        fixed = {0: sites} if a == 2 else {0: sites, 1: moves[1]}
        q = rng.sample(sites, n)
        names = {site: q[site] for site in rng.sample(sites, 3 + trial % 2)}
        sizes = (5, 10) if trial < 6 else (10, 15)
        text = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        known = prefix_sizes(sizes)
        crib = [row[:k] + [None] * (len(row) - k) for row, k in zip(text, known, strict=True)]
        case = Case(n, a, names, fixed, frozen.encrypt(text, q, moves, readers), crib, "-", "-")
        root = frozen.toy_root(case)
        expected = brute(case)
        texts = {text_hash(value) for value in expected.values()}
        assert signature(q, moves) in expected
        for engine in frozen.ENGINES:
            with Cadical300() as solver:
                solver.configure({"seed": frozen.SEED})
                model = frozen.build(solver, case, root, engine)
                actual = {}
                while solver.solve():
                    key, pushes = frozen.extract(model, solver, engine)
                    sig = signature(key["q"], key["T"])
                    assert sig not in actual
                    actual[sig] = tuple(map(tuple, key["plaintext"]))
                    model.block(key, pushes)
                assert actual == expected, (trial, engine)
            dest = output.with_name(f"toy_{trial}_{engine}.json")
            start = frozen.awake()
            solve = frozen.lazy.solve if engine == "lazy" else frozen.eager.solve
            solve(case, root, dest, start + 20, 0, start, start, "adaptive" if engine == "lazy" else frozen.ARM)
            raw = read(dest)
            assert raw["status"] == "EXHAUSTED", (trial, engine, raw["status"])
            assert {row["text_sha256"] for row in raw["certificates"]} == texts
        results.append(dict(trial=trial, lengths=sizes, prefixes=known, keys=len(expected), texts=len(texts)))
    assert any(row["texts"] > 1 for row in results)
    return dict(status="PASS", engines=frozen.ENGINES, cases=results)


def main(output, config, action, *args):
    output = Path(output)
    if action == "toys":
        result = toys(output)
    else:
        spec = read(config)
        if action == "wrong":
            result = frozen.wrong_row(spec["cases"], spec["answers"])
        else:
            assert action == "plant"
            tag, arm = args
            result = frozen.check_plant(spec["cases"][tag], spec["answers"][tag], arm, specialize=False)
    write(output, result)


if __name__ == "__main__":
    main(*sys.argv[1:])
