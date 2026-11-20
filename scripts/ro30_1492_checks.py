"""Count the eager formula and validate the puzzle model with independent witnesses."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from lf1458_refute import clause_child
from ro30_1492_engine import build, decode
from ro30_1492_family import family
from ro30_1492_pipeline import ASSETS, ARM, prefix_case
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import CountOnly, SEED


def estimate(packet, root):
    model = build(CountOnly(), load_case(packet), read(root), ARM)
    return dict(cnf=model.formula.counts(), families=model.formula.family_counts(),
                topology=dict(model.topology))


def assumptions(model, key, given_text=False):
    lits = [model.names.forward[site].get(glyph, FALSE) for site, glyph in enumerate(key["q"])]
    lits.extend(move.inverse[new].get((old + 1) % model.case.n, FALSE)
                for move, row in zip(model.moves, key["T"], strict=True) for new, old in enumerate(row))
    if given_text:
        for path, line in zip(model.paths, key["plaintext"], strict=True):
            lits.extend(model.letters[edge].get(letter, FALSE)
                        for edge, letter in zip(path[1:], line, strict=True))
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE))


def witnesses(packet, roots, answer, wrong=False):
    case, root, truth = load_case(packet), read(roots), read(answer)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, ARM)
        if wrong:
            assert not solver.solve()
            return dict(status="UNSAT", assumptions=0, cnf=model.formula.counts())
        assert model.names is not None
        literals = assumptions(model, truth)
        assert FALSE not in literals and solver.solve(assumptions=literals)
        key, _ = decode(model, set(solver.get_model()))
        assert key["plaintext"] == truth["plaintext"] and key["q"] == truth["q"] and key["T"] == truth["T"]
    return dict(status="SAT", messages=9, cnf=model.formula.counts(),
                text_sha256=text_hash(truth["plaintext"]))


def replacement(case, truth):
    prefix = prefix_case(case)
    sites = list(range(case.n))
    rng = Random(1487030)
    for attempt in range(6000):
        letter = 1 + attempt % (case.a - 1)
        row = sites.copy()
        a, b, c, d = rng.sample(sites, 4)
        row[a], row[b], row[c], row[d] = b, a, d, c
        if row == truth["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        moves = truth["T"].copy()
        moves[letter] = row
        if (decrypt(prefix.ciphertext, truth["q"], moves, case.readers, prefix.crib) == prefix.crib
                and decrypt(case.ciphertext, truth["q"], moves, case.readers, case.crib) is None):
            return dict(q=truth["q"], T=moves), letter, attempt
    raise AssertionError("No legal prefix-compatible replacement found")


def wrong_row(packet, answer):
    case, truth = load_case(packet), read(answer)
    bad, letter, attempt = replacement(case, truth)
    partial = replace(case, names=dict(enumerate(truth["q"])),
                      moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, partial, toy_root(partial), ARM)
        assert solver.solve(assumptions=assumptions(model, truth))
        found, _ = decode(model, set(solver.get_model()))
        assert found == truth
        assert not solver.solve(assumptions=assumptions(model, bad))
    return dict(truth="SAT", wrong_legal_row="UNSAT", prefix_compatible=True, attempts=attempt+1,
                changed_letter=letter, exact_messages=9, cnf=model.formula.counts())


def toy_fixture(n, trial):
    options = [row for row in family(n, 3)[0] if row["row_zero_legal"]]
    rng = Random(14920700 + n*10 + trial)
    layout = options[trial % len(options)]
    readers = layout["readers"]
    sites = list(range(n))
    q = rng.sample(sites, n)
    rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
    declarations = {0: sites, 2: rows[2]}
    names = {slot: q[slot] for slot in rng.sample(sites, n-3)}
    text = [[rng.randrange(3) for _ in range(rng.randint(4, 10))] for _ in range(1+trial%2)]
    if trial == 5:
        text = [[1, 2]]
    crib = [[x if i < (1 if trial == 5 else 3) else None for i, x in enumerate(line)] for line in text]
    cipher = encrypt(text, q, rows, readers)
    reference = LayoutCase(n, 3, names, declarations, cipher, crib, str(ASSETS/"lm_en.bin"),
                           str(ASSETS/"S_en.bin"), readers)
    return reference, options, layout, signature(q, rows)


def toy(out, n, trial):
    reference, options, layout, planted = toy_fixture(n, trial)
    actual, expected = {}, {}
    counts = {}
    for candidate in options:
        case = replace(reference, sites=candidate["readers"])
        name = candidate["id"]
        if not all(legal_row(row, x, case.readers, n) for x, row in case.moves.items()):
            continue
        expected.update({(name, key): letters for key, letters in brute(case).items()})
        prefix = prefix_case(case)
        root = out.with_name(f"{out.stem}_{name}_prefix.json")
        write(root, toy_root(prefix))
        receipt = out.with_name(f"{out.stem}_{name}_clause.json")
        clause_child(prefix, root, receipt)
        if read(receipt)["status"] == "UNSAT":
            counts[name] = "REFUTED"
            continue
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, case, toy_root(case), ARM)
            total = 0
            while solver.solve():
                key, pushes = decode(model, set(solver.get_model()))
                sig = name, signature(key["q"], key["T"])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key["plaintext"]))
                model.block(key, pushes)
                total += 1
            counts[name] = total
    assert (layout["id"], planted) in expected
    assert actual == expected, (n, trial, len(actual), len(expected))
    return dict(cards=n, toy=trial, examined_layouts=len(options), keys=len(expected),
                texts=len(set(expected.values())), layouts=counts,
                valid_layouts=sorted({key[0] for key in expected}))


def archive(packet, root_path, corpus, sample):
    """Verify 29-card clauses against keys from the deterministic historical replay."""
    import rs1455_solve as clamped
    from sc1409_replay_io import pin

    case = load_case(packet)
    root = read(root_path)
    values = read(corpus)["certificates"][:sample]
    assert len(values) == sample
    prefix = prefix_case(case)
    encoding, options, knobs, _, _ = clamped.dispatch("readers_clamped", prefix, root)
    hashes = []
    with Cadical300() as solver:
        solver.configure({"seed": clamped.engine.SEED, **knobs})
        model = encoding(MeteredFormula(solver), prefix, root, *options)
        for path in model.paths:
            model.extend(path, len(path)-1)
        for row in values:
            key = row["witness"]
            assert len(replay(case.packet(), key)) == 1027
            literals = assumptions(model, key)
            assert FALSE not in literals and solver.solve(assumptions=literals)
            assert text_hash(key["plaintext"]) == row["text_sha256"]
            hashes.append(row["text_sha256"])
    return dict(status="PASS", cards=case.n, checked=len(hashes), messages=9*len(hashes),
                hashes=hashes, source=pin(corpus))


if __name__ == "__main__":
    kind, output, *arguments = sys.argv[1:]
    out = Path(output)
    if kind == "estimate":
        result = estimate(*arguments)
    elif kind in ("witness", "wrong_layout"):
        result = witnesses(*arguments, wrong=kind == "wrong_layout")
    elif kind == "wrong_row":
        result = wrong_row(*arguments)
    elif kind == "toy_input":
        case, _, _, _ = toy_fixture(*map(int, arguments))
        result = {key: value for key, value in vars(case).items() if key != "sites"}
    elif kind == "archive":
        packet, root, source, count = arguments
        result = archive(packet, root, source, int(count))
    else:
        assert kind == "toy"
        result = toy(out, *map(int, arguments))
    write(out, result)
