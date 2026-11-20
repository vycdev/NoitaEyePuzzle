"""Count the eager formula and check it against finite and archived witnesses."""
from dataclasses import replace
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel
from cl1466_engine import LayoutCase, load_case
from cl1466_checks import toy_root
from ds1484_packets import decrypt, encrypt
from w4c1471_grade import w4_physical
from w4ep1491_engine import FULL, build, decode, replay_inputs, solve
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import CountOnly, FixedValues, SEED


def legal_row(row, letter, readers, n):
    return (sorted(row) == list(range(n))
            and sum(i != j for i, j in enumerate(row)) <= (4 if letter else 0)
            and all((row[r] + 1) % n != readers[letter] for r in readers))


@cache
def banks(n, readers):
    # Enumerate every permutation of the moved sites. Keeping only
    # derangements on those sites makes each full row occur exactly once.
    sites = tuple(range(n))
    rows = [sites]
    for size in (2, 3, 4):
        for support in combinations(sites, size):
            for order in permutations(support):
                if all(i != j for i, j in zip(support, order, strict=True)):
                    row = list(sites)
                    for i, j in zip(support, order, strict=True):
                        row[i] = j
                    rows.append(tuple(row))
    return [[row for row in rows if legal_row(row, x, readers, n)]
            for x in range(len(readers))]


def signature(q, moves):
    return tuple(q), tuple(map(tuple, moves))


def brute(case):
    observed = {}
    unused = sorted(set(range(case.n)) - set(case.names.values()))
    slots = sorted(set(range(case.n)) - set(case.names))
    moves = [([case.moves[x]] if x in case.moves else bank)
             for x, bank in enumerate(banks(case.n, tuple(case.readers)))]
    for rest in permutations(unused):
        mapping = case.names | dict(zip(slots, rest, strict=True))
        q = [mapping[i] for i in range(case.n)]
        for rows in product(*moves):
            text = decrypt(case.ciphertext, q, rows, case.readers, case.crib)
            if text is not None:
                observed[signature(q, rows)] = tuple(map(tuple, text))
    return observed


def estimate(entries, arm):
    counts = {}
    for label, entry in entries.items():
        case, root = replay_inputs(entry["packet"]["path"], entry["root"]["path"])
        full = build(CountOnly(), case, root, arm)
        counts[label] = dict(cnf=full.formula.counts(), families=full.formula.family_counts(),
                             topology=dict(full.topology))
    return counts


def toys(output, reference, arm):
    rng = Random(14910007)
    results = []
    for n in (7, 9):
        for trial in range(6):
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
                    key, pushes = decode(model, set(solver.get_model()), arm)
                    if key is None:
                        continue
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
            lits.extend(model.letters[edge].get(letter, FALSE)
                        for edge, letter in zip(path[1:], line, strict=True) if edge in model.letters)
    assert FALSE not in lits, "witness outside materialized domains"
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE))


def archive(out, label, entry, arm, cap_per_pool=25):
    case, root = replay_inputs(entry["packet"]["path"], entry["root"]["path"])
    truth = read(entry["answer"]["path"])
    counts = {}
    tested = 0
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, arm)
        values = ProjectedModel(FixedValues(solver))

        def check(key, given_text):
            w4_physical(case.packet(), key, key["plaintext"], case.names, case.moves)
            assert solver.solve(assumptions=assumptions(model, key, given_text)), (label, tested)
            found, _ = decode(model, values, arm)
            assert found == {field: key[field] for field in found}

        check(truth, False)
        for spec in entry["archive_checks"]:
            path = Path(spec["path"])
            if path.suffix == ".jsonl":
                with path.open() as stream:
                    rows = [json.loads(line) for line in stream if line.strip()]
            else:
                rows = read(path)["certificates"]
            rows = rows[:cap_per_pool]
            for row in rows:
                assert text_hash(row["witness"]["plaintext"]) == row["text_sha256"]
                check(row["witness"], True)
                tested += 1
            counts[str(path)] = len(rows)
        write(out, dict(status="PASS", label=label, planted="SAT", archive_sat=tested, pools=counts,
                        exact_messages=(tested + 1) * 9, replay_rejections=0,
                        cnf=model.formula.counts()))


def find_wrong(case, truth, donor, arm):
    """Find a legal replacement row that still decrypts all 449 opening reads."""
    lengths = [line.index(None) for line in case.crib]
    cipher = [line[:end] for line, end in zip(case.ciphertext, lengths, strict=True)]
    crib = [line[:end] for line, end in zip(case.crib, lengths, strict=True)]
    sites = list(range(case.n))
    rng = Random(1487030)
    for attempt in range(24_000):
        letter = 1 + attempt % (case.a - 1)
        row = list(donor["T"][letter]) if attempt < case.a - 1 else sites.copy()
        if attempt >= case.a - 1:
            a, b, c, d = rng.sample(sites, 4)
            shape = attempt % 4
            row[a], row[b] = row[b], row[a]
            if shape:
                c = b if shape in (1, 3) else c
                row[c], row[d] = row[d], row[c]
            if shape == 3:
                row[b], row[d] = row[d], row[b]
        if row == truth["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        moves = list(truth["T"])
        moves[letter] = row
        start = 0 if arm == FULL else 4
        if decrypt(cipher, truth["q"], moves, case.readers, crib) == crib and decrypt(
                case.ciphertext[start:], truth["q"], moves, case.readers, case.crib[start:]) is None:
            return dict(q=truth["q"], T=moves), letter, attempt
    raise AssertionError("No legal prefix-compatible replacement found")


def wrong(entry, donor_entry, arm):
    case = load_case(entry["packet"]["path"])
    truth, donor = read(entry["answer"]["path"]), read(donor_entry["answer"]["path"])
    bad, letter, attempt = find_wrong(case, truth, donor, arm)
    # Pin every other row and the deck. Broad root domains let the trial
    # row reach the formula even when the native root would prune an arc.
    partial = replace(case, names=dict(enumerate(truth["q"])),
                      moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
    root = toy_root(partial)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, partial, root, arm)
        assert solver.solve(assumptions=assumptions(model, truth, False))
        key, _ = decode(model, set(solver.get_model()), arm)
        assert key["plaintext"] == truth["plaintext"]
        # A needed arc may already be pruned at root. Choose a replacement
        # whose arcs remain represented so CaDiCaL tests the full key.
        assert not solver.solve(assumptions=assumptions(model, bad, False))
    return dict(truth="SAT", wrong_legal_row="UNSAT", prefix_compatible=True,
                replacement_attempt=attempt, changed_letter=letter, exact_messages=9,
                original_row=truth["T"][letter], replacement_row=bad["T"][letter],
                replay_rejections=0, cnf=model.formula.counts())


if __name__ == "__main__":
    kind, output, manifest, *extra = sys.argv[1:]
    out = Path(output)
    entries = read(manifest)["cases"]
    if kind == "estimate":
        result = estimate(entries, *extra)
    elif kind == "toys":
        result = toys(out, load_case(entries["A_en"]["packet"]["path"]), *extra)
    elif kind == "archive":
        label, arm = extra
        archive(out, label, entries[label], arm)
        sys.exit(0)
    else:
        assert kind == "wrong"
        result = wrong(entries[extra[1]], entries[extra[2]], extra[0])
    write(out, result)
