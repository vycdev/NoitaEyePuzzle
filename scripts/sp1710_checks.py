"""Exhaustive tiny comparisons for exact hidden-letter proof and row bounds."""
from contextlib import ExitStack
from random import Random

from cl1466_engine import LayoutCase
from cw1656_worker import timed_solver
from ds1484_checks import banks, signature
from ds1484_packets import encrypt
from fm1577_encoding import opening_root
from ft1578_runtime import awake, write
from sp1665_checks import literal
from sp1665_search import prefix_case
from sp1710_search import PrefixReplay, RepairPuzzle, initial_cores, min_rows
from wt1694_solver import solver_for


def audit(timer_path, output):
    seed = 1710007
    rng = Random(seed)
    comparisons = []
    for n in (7, 8):
        readers = [n*x//3 for x in range(3)]
        bank = banks(n, tuple(readers))
        for i in range(6):
            q = rng.sample(range(n), n)
            rows = [list(rng.choice(choices)) for choices in bank]
            text = [[rng.randrange(3) for _ in range(6)] for _ in range(2)]
            cuts = (1+i%3, 2+i%3)
            cipher = encrypt(text, q, rows, readers)
            if i % 2:
                cipher[-1][-1] = (cipher[-1][-1] + 1) % n
            names = {slot: q[slot] for slot in rng.sample(range(n), n - 2)}
            fixed = {0: rows[0]} if n == 7 and i in (2, 3) else {0: rows[0], 2: rows[2]}
            case = LayoutCase(n, 3, names, fixed, cipher,
                              [line[:cut] + [None]*(len(line)-cut) for line, cut in zip(text, cuts, strict=True)],
                              "-", "-", readers)
            cropped = prefix_case(case)
            root = opening_root(cropped, "L1249")
            proposal = dict(q=rng.sample(range(n), n), T=[fixed.get(x, list(rng.choice(options)))
                                                         for x, options in enumerate(bank)])
            prefix, evaluated = literal(case, cropped)
            expected = {key: line for key, line in prefix.items() if line is not None}
            def distance(key):
                return sum(row != first for row, first in zip(key[1], map(tuple, proposal["T"]), strict=True))

            with ExitStack() as stack:
                puzzle = RepairPuzzle(stack, case, root, proposal, awake()+30, None)
                cores = initial_cores(puzzle)
                for core in cores:
                    assert all(any(key[1][x] != tuple(proposal["T"][x]) for x in core) for key in expected)
                hit = min_rows(puzzle, cores, dict.fromkeys(puzzle.rows, 0))
                assert not expected or hit is not None and len(hit) <= min(map(distance, expected))

                solver = stack.enter_context(solver_for("stock"))
                engine = PrefixReplay(solver, case, root, proposal, match=True)
                timer = stack.enter_context(timed_solver(solver, timer_path))
                for k in range(len(puzzle.rows) + 1):
                    expected_sat = any(distance(key) <= k for key in expected)
                    verdict, key, _ = engine.test(engine.at_most(k), awake()+20, timer)
                    assert verdict == ("SAT" if expected_sat else "UNSAT")
                    if key:
                        actual = signature(key["q"], key["T"])
                        assert actual in expected and distance(actual) <= k
                seen = {}
                while True:
                    verdict, key, _ = engine.test([], awake()+20, timer)
                    assert verdict in ("SAT", "UNSAT")
                    if verdict == "UNSAT":
                        break
                    actual = signature(key["q"], key["T"])
                    assert actual not in seen
                    seen[actual] = tuple(map(tuple, key["plaintext"]))
                    pushes = [[row.index((old-1) % n) for old in range(n)] for row in key["T"]]
                    engine.pool.block(key, pushes)
                assert expected == seen
                # Keep the crib-only expected outcomes separate from suffix failures.
                comparisons.append(dict(cards=n, trial=i, enumerated=evaluated, prefix_keys=len(prefix),
                                        whole_keys=len(seen), keyless=not seen, core_count=len(cores),
                                        bounded_checks=len(puzzle.rows)+1, replay=engine.stats()))
    assert any(row["keyless"] for row in comparisons)
    assert any(row["replay"]["rejected_suffix_paths"] for row in comparisons)
    assert any(row["prefix_keys"] > row["whole_keys"] > 0 for row in comparisons)
    write(output, dict(status="PASS", seed=seed, cases=comparisons))
