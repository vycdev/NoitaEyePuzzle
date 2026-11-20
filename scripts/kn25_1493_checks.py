"""Exercise both frozen puzzle formulas against brute force and known witnesses."""
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

import kn25_1493_eager as eager
import kn25_1493_lazy as lazy
from cl1466_checks import toy_root
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from kn25_1493_inputs import TYPEPROBE, historical, reframe
from kn25_1493_watch import WORK
from nm1399_run import physical
from sc1409_replay_io import Case, parse, read, text_hash, verify, write
from sc1409_replay_sat import FALSE, TRUE, Formula, awake
from sc1409_sat import CountOnly, FixedValues, SEED

ARM = "E+P"
ENGINES = ("lazy", "eager")


def build(solver, case, root, engine, *, expand=True):
    if engine == "eager":
        return eager.build(solver, case, root, ARM)
    kind, args, _, _, _ = lazy.layout("adaptive", case, root)
    model = kind(lazy.MeteredFormula(solver), case, root, *args)
    model.prepare("A" if expand else "B")
    return model


def extract(model, solver, engine):
    values = lazy.ProjectedModel(FixedValues(solver))
    if engine == "eager":
        return eager.decode(model, values)
    key, pushes = model.candidate(values)
    text, failures = model.trace(key, pushes, values)
    assert not failures
    key["plaintext"] = text
    physical(model.case.packet(), key, text, model.case.names, model.case.moves)
    return key, pushes


class CountingFormula(Formula):
    """Measure the same initial clauses without per-family counters or SAT storage."""

    def section(self, name):
        return nullcontext()

    def add(self, *literals):
        if TRUE not in literals:
            self.clauses += 1
            self.literals += len(literals) - literals.count(FALSE)

    def equality(self, guard, left, right):
        if guard == FALSE or left == right:
            return
        guard_width = int(guard != TRUE)
        value_width = int(abs(left) != 1) + int(abs(right) != 1)
        count = 2 if value_width == 2 else 1
        self.clauses += count
        self.literals += count * (guard_width + value_width)


def formula_counts(case, root, engine):
    if engine == "lazy":
        with patch.object(lazy, "Formula", CountingFormula):
            kind, args, _, _, _ = lazy.layout("adaptive", case, root)
        model = kind(CountingFormula(CountOnly()), case, root, *args)
        model.prepare("B")
    else:
        with patch.object(eager, "MeteredFormula", CountingFormula):
            model = eager.build(CountOnly(), case, root, ARM)
    result = dict(initial=model.formula.counts())
    if engine == "lazy":
        model.prepare("A")
        result.update(full=model.formula.counts(),
                      layout="sparse" if isinstance(model, lazy.SparsePrefixPool) else "thin")
    return result


def estimate(spec, *, prior):
    case, root = load(spec)
    counts = formula_counts(case, root, "lazy")
    if prior:
        raw = read(historical(spec["output"]))
        assert counts["initial"] == raw["initial_cnf"]
        return dict(counts, final=raw["current_cnf"], search_peak=spec["search_peak"],
                    full_clause_price=spec["search_peak"] / counts["full"]["clauses"])
    return dict(lazy=counts, eager=formula_counts(case, root, "eager"))


def load(spec):
    return parse(verify(spec["packet"])["path"]), read(verify(spec["root"])["path"])


def assumptions(model, key):
    lits = [model.names.forward[slot].get(glyph, FALSE) for slot, glyph in enumerate(key["q"])]
    lits.extend(move.inverse[new].get((old + 1) % model.case.n, FALSE)
                for move, row in zip(model.moves, key["T"], strict=True) for new, old in enumerate(row))
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE))


def check_key(model, solver, key, engine):
    replay(model.case.packet(), key)
    given = assumptions(model, key)
    assert FALSE not in given
    assert solver.solve(assumptions=given)
    found, _ = extract(model, solver, engine)
    assert found == key


def singleton_root(case, root, key):
    """Specialize the same supplied-key check before allocating clauses."""
    matrix = [1 << ((old + 1) % case.n) for row in key["T"] for old in row]
    states = {(): key["q"]}
    for crib in case.crib:
        prefix = ()
        for letter in crib[:crib.index(None)-1]:
            state = states[prefix]
            prefix += (letter,)
            states.setdefault(prefix, [state[(old + 1) % case.n] for old in key["T"][letter]])
    matrix.extend(1 << glyph for state in states.values() for glyph in state)
    assert all(one & mask == one for one, mask in zip(matrix, root["root_domains"], strict=True))
    return dict(root, root_domains=matrix)


def check_plant(spec, truth, engine, *, specialize):
    case, root = load(spec)
    key = read(verify(truth["answer"])["path"])
    if specialize:
        root = singleton_root(case, root, key)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, engine, expand=False)
        check_key(model, solver, key, engine)
        return dict(status="SAT", messages=9, cnf=model.formula.counts(), singleton_key_root=specialize)


def toy_panel(output):
    rng = Random(1493_000_000)
    results = []
    n = 7
    for trial in range(10):
        a = 2 if trial % 2 == 0 else 3
        readers = [n * x // a for x in range(a)]
        sites = list(range(n))
        move_rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        fixed = {0: sites} if a == 2 else {0: sites, 1: move_rows[1]}
        q = rng.sample(sites, n)
        names = {site: q[site] for site in rng.sample(sites, 3 + trial % 2)}
        sizes = (5, 10) if trial < 6 else (10, 15)
        text = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        crib = [line[:len(line)*2//5] + [None] * (len(line)*3//5) for line in text]
        case = Case(n, a, names, fixed, encrypt(text, q, move_rows, readers), crib, "-", "-")
        root = toy_root(case)
        expected = brute(case)
        texts = {text_hash(value) for value in expected.values()}
        assert signature(q, move_rows) in expected
        for engine in ENGINES:
            with Cadical300() as solver:
                solver.configure({"seed": SEED})
                model = build(solver, case, root, engine)
                actual = {}
                while solver.solve():
                    key, pushes = extract(model, solver, engine)
                    sig = signature(key["q"], key["T"])
                    assert sig not in actual
                    actual[sig] = tuple(map(tuple, key["plaintext"]))
                    model.block(key, pushes)
                assert actual == expected, (trial, engine)
            dest = output.with_name(f"toy_{trial}_{engine}.json")
            start = awake()
            solve = lazy.solve if engine == "lazy" else eager.solve
            solve(case, root, dest, start + 20, 0, start, start, "adaptive" if engine == "lazy" else ARM)
            raw = read(dest)
            assert raw["status"] == "EXHAUSTED", (trial, engine, raw["status"])
            assert {row["text_sha256"] for row in raw["certificates"]} == texts
        results.append(dict(trial=trial, lengths=sizes, prefixes=[n*2//5 for n in sizes],
                            keys=len(expected), texts=len(texts)))
    assert any(row["texts"] > 1 for row in results)
    return dict(status="PASS", engines=ENGINES, cases=results)


def wrong_row(entries, answers):
    # Hold all other rows fixed. Verify the chosen alternative by physical
    # prefix replay first, then ask the full formula under explicit row literals.
    rng = Random(1493_7030)
    keys = {tag: read(verify(row["answer"])["path"]) for tag, row in answers.items()}
    for label, key in keys.items():
        case, _ = load(entries[label])
        sizes = [row.index(None) for row in case.crib]
        prefix = [row[:n] for row, n in zip(case.crib, sizes, strict=True)]
        cipher = [row[:n] for row, n in zip(case.ciphertext, sizes, strict=True)]
        sites = list(range(case.n))
        for attempt in range(6000):
            letter = 1 + attempt % (case.a - 1)
            if attempt < (case.a - 1) * len(keys):
                donor = list(keys.values())[attempt // (case.a - 1)]
                row = donor["T"][letter]
            else:
                row = sites.copy()
                a, b, c, d = rng.sample(sites, 4)
                if attempt % 2:
                    c = b
                row[a], row[b] = row[b], row[a]
                row[c], row[d] = row[d], row[c]
            if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                continue
            moves = key["T"].copy()
            moves[letter] = row
            if (decrypt(cipher, key["q"], moves, case.readers, prefix) != prefix
                    or decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib) is not None):
                continue
            partial = replace(case, names=dict(enumerate(key["q"])),
                              moves={i: r for i, r in enumerate(key["T"]) if i != letter})
            with Cadical300() as solver:
                solver.configure({"seed": SEED})
                model = build(solver, partial, toy_root(partial), "eager")
                check_key(model, solver, key, "eager")
                given = assumptions(model, dict(q=key["q"], T=moves))
                assert FALSE not in given
                assert not solver.solve(assumptions=given)
                return dict(status="PASS", label=label, letter=letter, attempt=attempt,
                            keeps_all_known_reads=True, planted="SAT", wrong_legal_row="UNSAT",
                            alternative_row=row, exact_messages=9, cnf=model.formula.counts())
    raise AssertionError("No prefix-preserving wrong move row found")


def archive(spec, limit):
    case, root = load(spec)
    rows = read(historical(spec["output"]))["certificates"][:limit]
    assert len(rows) == limit
    receipts = []
    for row in rows:
        key = row["witness"]
        assert text_hash(key["plaintext"]) == row["text_sha256"]
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        assert len(replay(case.packet(), key)) == sum(map(len, case.ciphertext))
        receipts.append(row["text_sha256"])
    return dict(status="PASS", certificates=limit, exact_messages=9 * limit, hashes=receipts)


if __name__ == "__main__":
    action, dest, manifest, *args = sys.argv[1:]
    out = Path(dest)
    spec = read(manifest)
    entries, truth = spec["cases"], spec.get("answers", {})
    if action == "estimate":
        group, label = args
        result = estimate(spec[group][label], prior=group == "historical")
    elif action == "toys":
        result = toy_panel(out)
    elif action == "plant":
        label, engine, *flags = args
        result = check_plant(entries[label], truth[label], engine, specialize=flags == ["singleton"])
    elif action == "wrong":
        result = wrong_row(entries, truth)
    else:
        assert action == "archive"
        result = archive(spec["historical"]["dev_EN_a"], int(args[0]))
    write(out, result)
