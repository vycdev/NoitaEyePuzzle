"""Independent seven-card oracles, full-size pinned SAT and replay controls."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from ds1484_packets import replay as independent_replay
from hy1497_brute import banks, brute, signature
from hy1497_case import LayoutCase, load_case
from hy1497_checks import assumptions, decode, estimate, find_wrong
from hy1497_engine import EAGER_MESSAGES, build, search
from hy1497_formula import awake
from hy1497_io import read, text_hash, verify, write
from hy1497_packets import encrypt, replay
from hy1497_pool import ProjectedModel, refine_failures
from hy1497_sat import FixedValues, SEED
from hy1497_toyroot import toy_root
from hy3025_inputs import PLANTS, TOTAL, answer


def toys(out, arm):
    rng = Random(1497000)
    results = []
    n = 7
    for trial in range(16):
        variant = trial % 8
        a = 2 if variant >= 6 or variant % 3 == 0 else 3
        readers = [n * x // a for x in range(a)]
        sites = list(range(n))
        q = rng.sample(sites, n)
        rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        moves = {0: sites} if a == 2 else {0: sites, 1: rows[1]}
        names = {site: q[site] for site in rng.sample(sites, n - (2 if variant % 4 == 0 else 3))}
        used = a - 1 if variant % 4 == 0 else a
        sizes = [rng.randint(8, 16) for _ in range(9)]
        if variant == 5:
            moves = {0: sites, 2: rows[2]}
            text, crib = [[1, 2]] * 9, [[1, None]] * 9
        elif variant >= 6:
            text = [[0] * 4 for _ in range(9)]
            text[0 if variant == 6 else 4] += [1, 1, 0, 1, 1, 0, 0, 1, 0, 1]
            crib = [line[:3] + [None] * (len(line) - 3) for line in text]
        else:
            text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
            crib = [[x if i <= 2 or (variant == 4 and i == 6) else None for i, x in enumerate(line)]
                    for line in text]
        case = LayoutCase(n, a, names, moves, encrypt(text, q, rows, readers), crib, "-", "-", readers)
        root = toy_root(case)
        expected = brute(case)
        assert signature(q, rows) in expected
        actual, learned = {}, Counter()
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, case, root, arm)
            absent = sum(path[-1] not in model.letters for i, path in enumerate(model.paths)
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
        dest = out.with_name(f"{out.stem}_{trial}.json")
        start = awake()
        search(case, root, dest, start + 30, 0, start, start, arm)
        result = read(dest)
        texts = {text_hash(value) for value in expected.values()}
        assert result["status"] == "EXHAUSTED", (trial, arm, result["status"])
        assert {row["text_sha256"] for row in result["certificates"]} == texts
        results.append(dict(n=n, trial=trial, keys=len(expected), texts=len(texts), lazy_tails=absent,
                            key_refinements=sum(learned.values()),
                            text_refinements=sum(result["learned_path_clause_lengths"].values())))
    for metric in ("lazy_tails", "key_refinements", "text_refinements"):
        assert any(row[metric] for row in results)
    assert any(row["keys"] > row["texts"] > 0 for row in results)
    return results


def planted(entry, arm, donor=None):
    case = load_case(entry["clause"]["path"])
    truth = answer(entry["answer"])
    assert len(replay(case.packet(), truth)) == TOTAL
    assert independent_replay(case.packet(), truth) == replay(case.packet(), truth)
    if donor:
        bad, letter, attempt = find_wrong(case, truth, answer(donor["answer"]))
        # Preserve the input formula and root. If the root already excludes
        # a bad-key literal, its FALSE domain value proves the contradiction.
        case_for_control = replace(case, names=dict(enumerate(truth["q"])),
                                   moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
        root = toy_root(case_for_control)
    else:
        case_for_control, root = case, read(entry["root"]["path"])
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case_for_control, root, arm)
        values = ProjectedModel(FixedValues(solver))
        assert solver.solve(assumptions=assumptions(model, truth, True))
        found, _, failures = decode(model, values)
        assert not failures and found == truth
        result = dict(planted="SAT", exact_messages=9, cnf=model.formula.counts())
        if donor:
            learned = Counter()
            while solver.solve(assumptions=assumptions(model, bad, False)):
                wrong, pushes, failures = decode(model, values)
                assert failures, "Contradictory legal row was accepted"
                refine_failures(model, wrong, pushes, failures, learned)
            result.update(wrong_legal_row="UNSAT", prefix_reads=410, changed_letter=letter,
                          replacement_attempt=attempt, lazy_refinements=sum(learned.values()))
    return result


def archive_replay(manifest):
    checked = {}
    for label, arms in manifest["archives"].items():
        case = load_case(manifest["cases"][label]["clause"]["path"])
        checked[label] = {}
        for arm, seal in arms.items():
            raw = read(verify(seal["output"])["path"]) if seal["output"] else {}
            rows = raw.get("certificates", [])
            for row in rows:
                key = row["witness"]
                flat = replay(case.packet(), key)
                assert len(flat) == TOTAL and independent_replay(case.packet(), key) == flat
                assert text_hash(key["plaintext"]) == row["text_sha256"]
            checked[label][arm] = len(rows)
    count = sum(sum(row.values()) for row in checked.values())
    return dict(certificates=count, exact_messages=count * 9, by_case_and_arm=checked)


if __name__ == "__main__":
    mode, out, manifest, *args = sys.argv[1:]
    out = Path(out)
    data = read(manifest)
    entries = data["cases"]
    if mode == "estimate":
        result = estimate({k: entries[k] for k in data["count_order"]}, *args)
    elif mode == "toys":
        result = toys(out, *args)
    elif mode == "replay":
        result = archive_replay(data)
    elif mode == "wrong":
        result = planted(entries["en0"], *args, donor=entries["en1"])
    else:
        assert mode == "plant"
        label, arm = args
        assert label in PLANTS
        result = planted(entries[label], arm)
    write(out, result)
