"""Count the eager formula and check it against finite and archived witnesses."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from ds1484_packets import decrypt, encrypt, legal_row, replay
from ds1484_checks import banks, brute, signature
from epf1495_engine_frozen import build, decode, solve
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import CountOnly, FixedValues, SEED


def estimate(entries):
    counts = {}
    for label, entry in entries.items():
        case, root = load_case(entry["clause"]["path"]), read(entry["root"]["path"])
        full = build(CountOnly(), case, root, "E")
        counts[label] = dict(cnf=full.formula.counts(), families=full.formula.family_counts(),
                             topology=dict(full.topology))
    return counts


def toys(output, reference, arm, sizes=(7, 9)):
    rng = Random(1483007)
    results = []
    for n in sizes:
        for trial in range(12 // len(sizes)):
            a = 2 if trial % 3 == 0 else 3
            readers = [n * x // a for x in range(a)]
            sites = list(range(n))
            q = rng.sample(sites, n)
            rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
            moves = {0: sites} if a == 2 else {0: sites, 1: rows[1]}
            names = {site: q[site] for site in rng.sample(sites, n - (2 if trial % 4 == 0 else 3))}
            used = a - 1 if trial % 4 == 0 else a
            sizes = [rng.randint(15, 25) for _ in range(1 + trial % 2)]
            text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
            crib = [[x if i in (0, 1, 2, 7, len(line) - 3) else None for i, x in enumerate(line)]
                    for line in text]
            if trial == 5:
                assert a == 3
                moves = {0: sites, 2: rows[2]}
                text, crib = [[1, 2]], [[1, None]]
            case = LayoutCase(n, a, names, moves, encrypt(text, q, rows, readers), crib,
                              reference.lm, reference.source_model, readers)
            root = toy_root(case)
            expected = brute(case)
            assert signature(q, rows) in expected
            actual = {}
            with Cadical300() as solver:
                solver.configure({"seed": SEED})
                model = build(solver, case, root, arm)
                while solver.solve():
                    key, pushes = decode(model, set(solver.get_model()))
                    sig = signature(key["q"], key["T"])
                    assert sig not in actual
                    actual[sig] = tuple(map(tuple, key["plaintext"]))
                    model.block(key, pushes)
            assert actual == expected, (n, trial, arm)
            # Exercise production text blocking separately from the key-set test.
            dest = output.with_name(f"{output.stem}_{n}_{trial}.json")
            start = awake()
            solve(case, root, dest, start + 20, 0, start, start, arm)
            result = read(dest)
            texts = {text_hash(value) for value in expected.values()}
            assert result["status"] == "EXHAUSTED" and result["replay_rejections"] == 0
            assert {row["text_sha256"] for row in result["certificates"]} == texts
            results.append(dict(n=n, trial=trial, keys=len(expected), texts=len(texts)))
    assert any(row["keys"] > row["texts"] > 0 for row in results)
    assert any(row["texts"] > 1 for row in results)
    return dict(arm=arm, replay_rejections=0, cases=results)


def assumptions(model, key, given_text):
    lits = [model.names.forward[site].get(glyph, FALSE) for site, glyph in enumerate(key["q"])]
    lits.extend(move.inverse[new].get((old + 1) % model.case.n, FALSE)
                for move, row in zip(model.moves, key["T"], strict=True) for new, old in enumerate(row))
    if given_text:
        for path, line in zip(model.paths, key["plaintext"], strict=True):
            lits.extend(model.letters[edge].get(letter, FALSE) for edge, letter in zip(path[1:], line, strict=True))
    assert FALSE not in lits, "witness outside materialized domains"
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE))


def archive(out, label, entry, arm, start_at=0):
    case, root = load_case(entry["clause"]["path"]), read(entry["root"]["path"])
    truth = read(entry["answer"]["path"])
    records = read(entry["archived_output"]["path"])["certificates"]
    assert len(records) in (346, 400)
    keys = [truth, *(row["witness"] for row in records)]
    assert 0 <= start_at < len(keys)
    tested = start_at
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, arm)
        values = ProjectedModel(FixedValues(solver))
        for j in range(start_at, len(keys)):
            key = keys[j]
            replay(case.packet(), key)
            # The planted check uses only key assumptions. Archived checks
            # also supply the text to test the entire archived assignment.
            assert solver.solve(assumptions=assumptions(model, key, bool(j))), (label, j)
            found, _ = decode(model, values)
            assert found == {field: key[field] for field in found}
            tested += 1
            if j % 25 == 0:
                write(out, dict(status="RUNNING", label=label, tested=tested))
    return dict(status="PASS", label=label, resumed_after=start_at, planted="SAT", archive_sat=tested - 1,
                exact_messages=tested * 9, replay_rejections=0, cnf=model.formula.counts())


def find_wrong(case, truth, donor):
    """Find a legal replacement row that still decrypts all 449 opening reads."""
    lengths = [line.index(None) for line in case.crib]
    cipher = [line[:end] for line, end in zip(case.ciphertext, lengths, strict=True)]
    crib = [line[:end] for line, end in zip(case.crib, lengths, strict=True)]
    sites = list(range(case.n))
    rng = Random(1487030)
    for attempt in range(6000):
        letter = 1 + attempt % (case.a - 1)
        row = list(donor["T"][letter]) if attempt < case.a - 1 else sites.copy()
        if attempt >= case.a - 1:
            a, b, c, d = rng.sample(sites, 4)
            if attempt % 2:
                c = b
            row[a], row[b] = row[b], row[a]
            row[c], row[d] = row[d], row[c]
        if row == truth["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        moves = list(truth["T"])
        moves[letter] = row
        if decrypt(cipher, truth["q"], moves, case.readers, crib) == crib and decrypt(
                case.ciphertext, truth["q"], moves, case.readers, case.crib) is None:
            return dict(q=truth["q"], T=moves), letter, attempt
    raise AssertionError("No legal prefix-compatible replacement found")


def wrong(entry, donor_entry, arm):
    case = load_case(entry["clause"]["path"])
    truth, donor = read(entry["answer"]["path"]), read(donor_entry["answer"]["path"])
    bad, letter, attempt = find_wrong(case, truth, donor)
    partial = replace(case, names=dict(enumerate(truth["q"])),
                      moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
    root = toy_root(partial)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, partial, root, arm)
        assert solver.solve(assumptions=assumptions(model, truth, False))
        key, _ = decode(model, set(solver.get_model()))
        assert key["plaintext"] == truth["plaintext"]
        assert not solver.solve(assumptions=assumptions(model, bad, False))
    return dict(truth="SAT", wrong_legal_row="UNSAT", prefix_compatible=True,
                replacement_attempt=attempt, changed_letter=letter, exact_messages=9,
                replay_rejections=0, cnf=model.formula.counts())


if __name__ == "__main__":
    kind, output, manifest, *extra = sys.argv[1:]
    out = Path(output)
    entries = read(manifest)["cases"]
    if kind == "estimate":
        result = estimate(entries)
    elif kind == "toys":
        result = toys(out, load_case(entries["en0"]["clause"]["path"]), *extra)
    elif kind == "archive":
        label, arm, *restart = extra
        result = archive(out, label, entries[label], arm, int(restart[0]) if restart else 0)
    else:
        assert kind == "wrong"
        result = wrong(entries["en0"], entries["en1"], *extra)
    write(out, result)
