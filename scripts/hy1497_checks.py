"""Count each hybrid formula and check it against finite and archived witnesses."""
from collections import Counter
from contextlib import nullcontext
from dataclasses import replace
from itertools import islice
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from hy1497_pool import ProjectedModel, refine_failures
from hy1497_toyroot import toy_root
from hy1497_case import LayoutCase, load_case
from hy1497_packets import decrypt, encrypt, legal_row, replay
from hy1497_brute import banks, brute, signature
from hy1497_engine import EAGER_MESSAGES, build, search
from hy1497_io import read, text_hash, verify, write
from hy1497_formula import FALSE, TRUE, Formula, awake
from hy1497_sat import CountOnly, FixedValues, SEED


class CounterFormula(Formula):
    def section(self, _name):
        return nullcontext()


def estimate(entries, arm):
    counts = {}
    for label, entry in entries.items():
        case, root = load_case(entry["clause"]["path"]), read(entry["root"]["path"])
        model = build(CountOnly(), case, root, arm, formula_type=CounterFormula)
        initial = model.formula.counts()
        initial_topology = dict(model.topology)
        model.prepare("A")
        counts[label] = dict(initial=initial, full_routes=model.formula.counts(),
                             initial_topology=initial_topology, full_topology=dict(model.topology))
        del model
    return counts


def decode(model, values):
    key, pushes = model.candidate(values)
    text, failures = model.trace(key, pushes, values)
    return dict(key, plaintext=text), pushes, failures


def toys(output, reference, arm):
    rng = Random(1497000)
    results = []
    for n in (7, 9):
        for trial in range(8):
            a = 2 if trial >= 6 or trial % 3 == 0 else 3
            readers = [n * x // a for x in range(a)]
            sites = list(range(n))
            q = rng.sample(sites, n)
            rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
            moves = {0: sites} if a == 2 else {0: sites, 1: rows[1]}
            names = {site: q[site] for site in rng.sample(sites, n - (2 if trial % 4 == 0 else 3))}
            used = a - 1 if trial % 4 == 0 else a
            sizes = [rng.randint(8, 16) for _ in range(9)]
            # Keep several genuinely different lazy tails. The short-text
            # branch also permits unused move rows and duplicate plaintexts.
            if trial == 5:
                moves = {0: sites, 2: rows[2]}
                text = [[1, 2]] * 9
                crib = [[1, None]] * 9
            elif trial >= 6:
                text = [[0] * 4 for _ in range(9)]
                text[0 if trial == 6 else 4] += [1, 1, 0, 1, 1, 0, 0, 1, 0, 1]
                crib = [line[:3] + [None] * (len(line) - 3) for line in text]
            else:
                text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
                crib = [[x if i <= 2 or (trial == 4 and i == 6) else None for i, x in enumerate(line)]
                        for line in text]
            case = LayoutCase(n, a, names, moves, encrypt(text, q, rows, readers), crib,
                              reference.lm, reference.source_model, readers)
            root = toy_root(case)
            expected = brute(case)
            assert signature(q, rows) in expected
            actual = {}
            learned = Counter()
            with Cadical300() as solver:
                solver.configure({"seed": SEED})
                model = build(solver, case, root, arm)
                initially_lazy_tails = sum(path[-1] not in model.letters for i, path in enumerate(model.paths)
                                           if i not in EAGER_MESSAGES[arm])
                while solver.solve():
                    key, pushes, failures = decode(model, set(solver.get_model()))
                    if failures:
                        refine_failures(model, key, pushes, failures, learned)
                        continue
                    replay(case.packet(), key)
                    sig = signature(key["q"], key["T"])
                    assert sig not in actual
                    actual[sig] = tuple(map(tuple, key["plaintext"]))
                    model.block(key, pushes)
            assert actual == expected, (n, trial, arm)
            dest = output.with_name(f"{output.stem}_{n}_{trial}.json")
            start = awake()
            search(case, root, dest, start + 30, 0, start, start, arm)
            result = read(dest)
            texts = {text_hash(value) for value in expected.values()}
            assert result["status"] == "EXHAUSTED"
            assert {row["text_sha256"] for row in result["certificates"]} == texts
            results.append(dict(n=n, trial=trial, keys=len(expected), texts=len(texts),
                                initially_unencoded_lazy_tails=initially_lazy_tails,
                                key_set_refinements=sum(learned.values()),
                                text_set_refinements=sum(result["learned_path_clause_lengths"].values())))
    assert any(row["keys"] > row["texts"] > 0 for row in results)
    assert any(row["texts"] > 1 for row in results)
    assert any(row["initially_unencoded_lazy_tails"] for row in results)
    assert any(row["key_set_refinements"] for row in results)
    assert any(row["text_set_refinements"] for row in results)
    return dict(arm=arm, cases=results)


def assumptions(model, key, given_text):
    lits = [model.names.forward[site].get(glyph, FALSE) for site, glyph in enumerate(key["q"])]
    lits.extend(move.inverse[new].get((old + 1) % model.case.n, FALSE)
                for move, row in zip(model.moves, key["T"], strict=True) for new, old in enumerate(row))
    if given_text:
        for path, line in zip(model.paths, key["plaintext"], strict=True):
            lits.extend(model.letters[edge].get(letter, FALSE) for edge, letter in zip(path[1:], line, strict=True) if edge in model.letters)
    assert FALSE not in lits, "witness outside materialized domains"
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE))


def archive(out, label, entry, arm):
    case, root = load_case(entry["clause"]["path"]), read(entry["root"]["path"])
    truth = read(entry["answer"]["path"]) if entry.get("answer") else None
    archives = entry.get("archived_outputs", [])
    tested = {str(item["step"]): 0 for item in archives}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, arm)
        values = ProjectedModel(FixedValues(solver))

        def check(key, given_text):
            flat = replay(case.packet(), key)
            assert solver.solve(assumptions=assumptions(model, key, given_text)), label
            found, _, failures = decode(model, values)
            assert not failures
            assert found == {field: key[field] for field in found}
            return flat

        if truth:
            check(truth, False)
        for item in archives:
            path = Path(verify(item["path"])["path"])
            if item["step"] == 1485:
                with path.open() as stream:
                    rows = [json.loads(line) for line in islice(stream, item["sample"])]
                meta = Path(verify(item["metadata"])["path"])
                with meta.open() as stream:
                    hashes = [json.loads(line)["text_sha256"] for line in islice(stream, item["sample"])]
            else:
                rows = read(path)["certificates"][:item["sample"]]
                hashes = [row["text_sha256"] for row in rows]
            assert len(rows) == item["sample"]
            for row, digest in zip(rows, hashes, strict=True):
                key = row["witness"]
                assert text_hash(key["plaintext"]) == digest
                check(key, True)
                tested[str(item["step"])] += 1
                if tested[str(item["step"])] % 10 == 0:
                    write(out, dict(status="RUNNING", label=label, samples=tested, planted="SAT"))
    total = sum(tested.values()) + bool(truth)
    return dict(status="PASS", label=label, planted="SAT" if truth else None, samples=tested,
                exact_messages=total * 9, replay_rejections=0, cnf=model.formula.counts())


def find_wrong(case, truth, donor):
    """Find a legal replacement row that still decrypts all 385 opening reads."""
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
        key, _, failures = decode(model, set(solver.get_model()))
        assert not failures and key["plaintext"] == truth["plaintext"]
        learned = Counter()
        while solver.solve(assumptions=assumptions(model, bad, False)):
            wrong_key, pushes, failures = decode(model, set(solver.get_model()))
            assert failures, "A contradictory move row was accepted"
            refine_failures(model, wrong_key, pushes, failures, learned)
    return dict(truth="SAT", wrong_legal_row="UNSAT", prefix_compatible=True,
                replacement_attempt=attempt, changed_letter=letter, exact_messages=9,
                lazy_refinements=sum(learned.values()),
                replay_rejections=0, cnf=model.formula.counts())


if __name__ == "__main__":
    kind, output, manifest, *extra = sys.argv[1:]
    out = Path(output)
    settings = read(manifest)
    entries = settings["cases"]
    if kind == "estimate":
        result = estimate({label: entries[label] for label in settings["count_order"]}, *extra)
    elif kind == "toys":
        result = toys(out, load_case(entries["opened_en0"]["clause"]["path"]), *extra)
    elif kind == "archive":
        label, arm = extra
        result = archive(out, label, entries[label], arm)
    else:
        assert kind == "wrong"
        result = wrong(entries["opened_en0"], entries["opened_en1"], *extra)
    write(out, result)
