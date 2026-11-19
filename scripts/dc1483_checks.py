"""Cross-check clause bytes, finite key sets, and supplied keys on synthetic decks."""
from dataclasses import replace
from functools import cache
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random
import struct
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from cl1466_lean import lean_layout as pinned_layout
from dc1483_engine import solve
from dc1483_lean import compact_layout, lean_layout
from dl1457_packets import decrypt, encrypt, legal_row
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import SEED


class ClauseStream:
    """Hash every emitted clause in order, as signed LE32 literals ending in zero."""
    def __init__(self):
        self.digest = sha256()
        self.buffer = bytearray()

    def add_clause(self, clause):
        self.buffer.extend(struct.pack(f"<{len(clause) + 1}i", *clause, 0))
        if len(self.buffer) >= 1 << 16:
            self.digest.update(self.buffer)
            self.buffer.clear()

    def signature(self, formula):
        count = formula.counts()
        digest = self.digest.copy()
        digest.update(self.buffer)
        return dict(count, sha256=digest.hexdigest(), clause_bytes=4*(count["literals"] + count["clauses"]))


def formula_signatures(packets):
    case, root = load_case(packets[0]), read(packets[1])
    results = {}
    for label, layout in (("pinned", pinned_layout), ("general", lean_layout)):
        encoding, args, options, project, policy = layout("adaptive", case, root)
        stream = ClauseStream()
        formula = MeteredFormula(stream)
        model = encoding(formula, case, root, *args)
        model.prepare("B")
        initial = stream.signature(formula)
        phases = sha256(struct.pack(f"<{len(formula.phases)}i", *formula.phases)).hexdigest()
        model.prepare("A")
        results[label] = dict(initial=initial, fully_materialized=stream.signature(formula), phases_sha256=phases,
                              policy=policy, options=options, project=project)
    assert results["pinned"] == results["general"]
    return results


@cache
def banks(n, readers):
    return [[row for row in permutations(range(n)) if legal_row(row, x, readers, n)]
            for x in range(len(readers))]


def signature(q, moves):
    return tuple(q), tuple(map(tuple, moves))


def brute(case):
    observed = {}
    unused = sorted(set(range(case.n)) - set(case.names.values()))
    slots = sorted(set(range(case.n)) - set(case.names))
    legal = banks(case.n, tuple(case.readers))
    moves = [legal[x] if x not in case.moves else [case.moves[x]] for x in range(case.a)]
    for rest in permutations(unused):
        mapping = case.names | dict(zip(slots, rest, strict=True))
        q = [mapping[i] for i in range(case.n)]
        if any(q[case.readers[crib[0]]] != line[0]
               for crib, line in zip(case.crib, case.ciphertext, strict=True)):
            continue
        for rows in product(*moves):
            text = decrypt(case.ciphertext, q, rows, case.readers, case.crib)
            if text is not None:
                observed[signature(q, rows)] = tuple(map(tuple, text))
    return observed


def exhaust(case, root):
    encoding, args, options, _, _ = lean_layout("adaptive", case, root)
    observed = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        model = encoding(MeteredFormula(solver), case, root, *args)
        model.prepare("A")
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = model.candidate(values)
            text, failures = model.trace(key, pushes, values)
            assert not failures
            physical(case.packet(), key, text, case.names, case.moves)
            sig = signature(key["q"], key["T"])
            assert sig not in observed
            observed[sig] = tuple(map(tuple, text))
            model.block(key, pushes)
    return observed


def toys(output, case):
    seed = 1483007
    rng = Random(seed)
    results = []
    for n in (7, 9):
        for trial in range(12):
            a = 2 if trial % 3 == 0 else 3
            readers = [n*x//a for x in range(a)]
            slots = list(range(n))
            q = rng.sample(slots, n)
            rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
            declared = {0: slots} if a == 2 else {0: slots, 1: rows[1]}
            names = {slot: q[slot] for slot in rng.sample(slots, n - (2 if trial % 4 == 0 else 3))}
            used = a - 1 if trial % 4 == 0 else a
            sizes = [rng.randint(15, 25) for _ in range(1 + trial % 2)]
            text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
            cribs = [[value if i in (0, 1, 2, 7, len(body) - 3) else None
                      for i, value in enumerate(body)] for body in text]
            if trial % 6 == 5:
                # Leave a short suffix deliberately underdetermined. Both
                # the key set and the distinct text set must be enumerated.
                assert a == 3
                declared = {0: slots, 2: rows[2]}
                text, cribs = [[1, 2]], [[1, None]]
                sizes = [2]
            toy = LayoutCase(n, a, names, declared, encrypt(text, q, rows, readers), cribs,
                             case.lm, case.source_model, readers)
            root = toy_root(toy)
            expected = brute(toy)
            assert signature(q, rows) in expected
            assert exhaust(toy, root) == expected, (n, trial)
            texts = {text_hash(value) for value in expected.values()}
            dest = output.parent / f"toy-{n}-{trial}.json"
            start = awake()
            solve(toy, root, dest, start + 20, 0, start, start)
            result = read(dest)
            assert result["status"] == "EXHAUSTED", (n, trial, result["status"])
            assert {row["text_sha256"] for row in result["certificates"]} == texts
            results.append(dict(n=n, trial=trial, keys=len(expected), texts=len(texts),
                                messages=len(sizes), interior_units=result["topology"].get("interior_crib_units", 0)))
    assert any(row["keys"] > row["texts"] for row in results)
    assert any(row["texts"] > 1 for row in results)
    return dict(seed=seed, cases=results)


def known_keys(packet, truth, donor):
    from dl1457_plants import wrong_key

    case = load_case(packet)
    truth, donor = read(truth), read(donor)
    bad, letter, first = wrong_key(case.packet(), truth, donor)
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    # Pin all names and all other move rows. The one variable row is
    # tested in the same fully expanded formula under two assumptions.
    partial = replace(case, names=dict(enumerate(truth["q"])),
                      moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
    root = toy_root(partial)
    encoding, args, options, _, _ = compact_layout("adaptive", partial, root)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        formula = MeteredFormula(solver)
        model = encoding(formula, partial, root, *args)
        model.prepare("A")

        def assumptions(key):
            row = key["T"][letter]
            values = [model.moves[letter].inverse[new].get((old + 1) % case.n, FALSE)
                      for new, old in enumerate(row)]
            assert FALSE not in values
            return [lit for lit in values if lit > 1]

        assert solver.solve(assumptions=assumptions(truth))
        values = set(solver.get_model())
        found, pushes = model.candidate(values)
        text, failures = model.trace(found, pushes, values)
        assert not failures and text == truth["plaintext"]
        assert all(found[field] == truth[field] for field in ("q", "T"))
        physical(case.packet(), found, text, case.names, case.moves)
        assert not solver.solve(assumptions=assumptions(bad))
    return dict(n=case.n, label_bits=(case.n-1).bit_length(), truth="SAT", wrong_legal_row="UNSAT",
                changed_letter=letter, first_known_conflict=list(first), reencrypted_messages=len(text),
                cnf=formula.counts(), topology=dict(model.topology))


if __name__ == "__main__":
    mode, output, *args = sys.argv[1:]
    output = Path(output)
    if mode == "hash":
        result = formula_signatures(args)
    elif mode == "toys":
        result = toys(output, load_case(args[0]))
    else:
        assert mode == "known"
        result = known_keys(*args)
    write(output, result)
