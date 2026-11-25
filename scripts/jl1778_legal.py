"""Exact sparse-row rules for the natural-zero-doubles practice decks."""

import ast
from contextlib import contextmanager
from inspect import getsource
from math import comb
import shutil
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, free_disk, pin
from jl1778_data import WORK
from lr1776_width import replace_once


def moved_count(row):
    return sum(site != old for site, old in enumerate(row))


def legal(row, letter, n, law):
    if sorted(row) != list(range(n)):
        return False
    size = moved_count(row)
    if letter == 0:
        return size == 0
    if law == "W4":
        return size == 4
    assert law == "L1249"
    return size in (0, 3) or (size == 4 and all(row[row[site]] == site for site in range(n)))


def menu_count(n, _readers, letter, _width, law):
    if letter == 0:
        return 1
    if law == "W4":
        return 9 * comb(n, 4)
    return 1 + 2 * comb(n, 3) + 3 * comb(n, 4)


def constrain_shape(formula, move, n, letter, law):
    from sc1409_replay_sat import FALSE, TRUE

    moved = [-row.get((site + 1) % n, FALSE) for site, row in enumerate(move.inverse)]
    if letter == 0:
        formula.guarded_count(moved, 0, TRUE)
        return
    if law == "W4":
        formula.guarded_count(moved, 4, TRUE)
        return
    neutral, cycle, swaps = (formula.fresh() for _ in range(3))
    formula.exactly_one([neutral, cycle, swaps])
    for size, guard in ((0, neutral), (3, cycle), (4, swaps)):
        formula.guarded_count(moved, size, guard)
    for site, choices in enumerate(move.inverse):
        for advanced, arc in choices.items():
            source = (advanced - 1) % n
            if site != source:
                reciprocal = move.inverse[source].get((site + 1) % n, FALSE)
                formula.add(-swaps, -arc, reciprocal)


@contextmanager
def natural_rules(law):
    import w83_1758_common as common
    import w83_1758_sat as sat

    source = replace_once(getsource(sat.key_variables),
                          "                if new in case.readers and old == case.readers[letter]:\n"
                          "                    continue\n", "")
    scope = vars(sat).copy()
    exec(compile(source, sat.__file__, "exec"), scope)

    def variables(formula, case, root, width):
        names, moves = scope["key_variables"](formula, case, root, width)
        for letter, move in enumerate(moves):
            constrain_shape(formula, move, case.n, letter, law)
        return names, moves

    def row_is_legal(row, letter, _readers, n, width):
        assert width == 4
        return legal(row, letter, n, law)

    def count(n, readers, letter, width):
        return menu_count(n, readers, letter, width, law)

    with patch.multiple(common, legal_row=row_is_legal, menu_count=count), \
            patch.multiple(sat, legal_row=row_is_legal, key_variables=variables):
        yield


@contextmanager
def natural_proposal():
    """Remove the universal no-double mask from the frozen soft initializer."""
    import ms1705_moves

    initializer = ROOT / "scripts/rx1254_soft.py"
    node = next(item for item in ast.parse(initializer.read_text()).body
                if isinstance(item, ast.FunctionDef) and item.name == "initialise")
    source = replace_once(ast.unparse(node), "        mask[j, rs, rs[j]] = 0\n", "")
    code = compile(source, str(initializer), "exec")
    original = ms1705_moves.warm_start

    def warm_start(case, packet, root, spec, scope):
        relaxed = scope.copy()
        exec(code, relaxed)
        return original(case, packet, root, spec, relaxed)

    with patch.object(ms1705_moves, "warm_start", warm_start):
        yield


def rank_source(law):
    code = (ROOT / "scripts/w83_1758_rank.cpp").read_text()
    return replace_all_once(code, (
        ("constexpr int MaxWidth = 8;", "constexpr int MaxWidth = 8;\n"
         f"constexpr bool ExactWidth = {'true' if law == 'W4' else 'false'};"),
        ("            offer(score, size);", """            if (!ExactWidth && size == 4) {
                for (int j = 0; j < size; ++j) {
                    auto image = std::find(perm.begin(), perm.begin() + size, images[j]);
                    if (images[image - perm.begin()] != perm[j]) return;
                }
            }
            offer(score, size);"""),
        ("if (size >= 2 && competitive(score_bound))", "if (size >= 3 && (!ExactWidth || size == 4) && competitive(score_bound))"),
        ("    std::vector<bool> is_reader(n, false);\n"
         "    for (int i = 0; i < reader_count; ++i) is_reader[readers[i]] = true;\n"
         "    const int forbidden = (readers[letter] + n - 1) % n;\n", ""),
        ("if (j == i || (j == forbidden && is_reader[i])) continue;", "if (j == i) continue;"),
        ("    search.offer(0, 0);", "    if (letter == 0 || !ExactWidth) search.offer(0, 0);"),
        ("                std::iota(search.perm.begin(), search.perm.begin() + size, 0);",
         "                if (size < 3 || (ExactWidth && size != 4)) continue;\n"
         "                std::iota(search.perm.begin(), search.perm.begin() + size, 0);"),
    ))


def replace_all_once(code, replacements):
    for old, new in replacements:
        code = replace_once(code, old, new)
    return code


def build():
    """Build separate local libraries. Whole-text emissions enforce observed bigrams."""
    assets = WORK / "assets"
    source = replace_once((assets / "root.cpp").read_text(),
                          "  for(int x=0;x<a;++x)for(int j=0;j<a;++j)"
                          "ok=reduce(ix(x,readers[j]),full&~(Mask(1)<<readers[x]))&&ok;\n", "")
    root = assets / "root-natural.cpp"
    root.write_text(source)
    commands = []
    output = assets / "root-natural.dylib"
    command = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-dynamiclib",
               "-I", str(ROOT / "scripts"), str(root), "-o", str(output)]
    free_disk()
    subprocess.run(command, check=True)
    commands.append(command)
    products = [pin(root), pin(output)]
    for law in ("L1249", "W4"):
        directory = assets / law
        directory.mkdir(exist_ok=True)
        for name in ("footprint", "footprint.dylib"):
            shutil.copy2(assets / name, directory / name)
        shutil.copy2(output, directory / "root.dylib")
        rank = directory / "rank.cpp"
        rank.write_text(rank_source(law))
        command = ["clang++", "-O3", "-std=c++17", "-dynamiclib", str(rank), "-o", str(directory / "rank.dylib")]
        free_disk()
        subprocess.run(command, check=True)
        commands.append(command)
        products.extend(pin(directory / name) for name in ("footprint", "footprint.dylib", "root.dylib", "rank.cpp", "rank.dylib"))
    return dict(commands=commands, products=products)


def finite_checks():
    """Compare every six-site permutation and a non-flat native row ranking."""
    from itertools import permutations
    from types import SimpleNamespace

    import numpy as np
    from pysat.solvers import Cadical300

    import w83_1758_worker as worker
    from sc1409_replay_sat import Formula, Permutation

    n = 6
    rows = list(permutations(range(n)))
    result = {}
    rng = np.random.default_rng(1778)
    scores = rng.uniform(.1, 1, (n, n))
    for law in ("L1249", "W4"):
        direct = [row for row in rows if legal(row, 1, n, law)]
        assert len(direct) == menu_count(n, (), 1, 4, law)
        with Cadical300() as solver:
            formula = Formula(solver)
            move = Permutation(formula, [(1 << n) - 1] * n)
            constrain_shape(formula, move, n, 1, law)
            for row in rows:
                literals = [move.inverse[d][(s + 1) % n] for d, s in enumerate(row)]
                assert solver.solve(assumptions=literals) == legal(row, 1, n, law)
        with natural_rules(law), patch.object(worker, "ASSETS", WORK / "assets" / law):
            ranker = worker.Ranking(4)
            case = SimpleNamespace(n=n, a=3, readers=[0, 2, 4], moves={})
            def weight(row):
                return sum(np.log(scores[d, s]) - np.log(scores[d, d]) for d, s in enumerate(row))
            picks, count = ranker.row(scores, case, 1, 32)
            assert count == len(direct)
            assert np.allclose([weight(row) for row in picks], sorted(map(weight, direct), reverse=True)[:32])
        result[law] = dict(all_permutations=len(rows), legal=len(direct), ranked=32)
    return result
