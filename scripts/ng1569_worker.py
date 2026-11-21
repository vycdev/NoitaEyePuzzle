"""Append zero-count letter constraints to the frozen E+P puzzle formula."""
from dataclasses import replace
from itertools import product
from pathlib import Path
from random import Random
from unittest.mock import patch
import os
import sys

from pysat.solvers import Cadical300

import ct1544_worker as frozen
import kn25_1493_eager as eager
from kn25_1493_checks import assumptions
from nm1399_run import physical
from ng1569_runtime import OUT, WORK, read, write
from sc1409_replay_sat import FALSE, awake
from tw1550_checks import formula_signature

BASE_BUILD = eager.build
ALPHABET = "abcdefghijklmnopqrstuvwxyz "


def local_case(path):
    case = frozen.load_case(path)
    return replace(case, lm=str((WORK / "assets" / Path(case.lm).name).resolve()),
                   source_model=str((WORK / "assets" / Path(case.source_model).name).resolve()))


def candidates(path, language, order):
    if order == 0:
        return {}
    lists = read(path)[language]
    return {width: tuple(tuple(ALPHABET.index(c) for c in gram) for gram in lists[str(width)])
            for width in range(2, order + 1)}


def count_hits(text, forbidden):
    return {width: sum(tuple(row[i:i + width]) in grams for row in text
                       for i in range(len(row) - width + 1))
            for width, grams in forbidden.items()}


def add_layer(model, forbidden):
    if model.names is None:
        return
    formula = model.formula
    for width, grams in forbidden.items():
        # A shared ciphertext-trie edge has a unique run of preceding edges.
        # Its ending window is therefore only needed once, even across messages.
        seen = set()
        with formula.section(f"forbidden_{width}gram"):
            for path in model.paths:
                for end in range(width, len(path)):
                    edge = path[end]
                    if edge in seen:
                        continue
                    seen.add(edge)
                    choices = [model.letters[e] for e in path[end - width + 1:end + 1]]
                    for gram in grams:
                        formula.add(*(-domain.get(letter, FALSE)
                                      for domain, letter in zip(choices, gram, strict=True)))


def layered_builder(forbidden):
    def build(solver, case, root, arm):
        model = BASE_BUILD(solver, case, root, arm)
        add_layer(model, forbidden)
        return model
    return build


def language(case):
    return Path(case.lm).stem.removeprefix("lm_")


def preflight(label):
    packet = WORK / "inputs" / label / "full.txt"
    case, root = local_case(packet), read(packet.with_name("root.json"))
    truth = read(WORK / "answers" / f"{label}.json")
    archived = read("results/muddleescape_1566_20261121/STAGE0.json")["cases"][label]
    assert frozen.SEED == 1409 and sys.byteorder == "little"
    assert (case.n, case.a, case.readers) == (29, 27, [29 * i // 27 for i in range(27)])
    assert sum(c is not None for row in case.crib for c in row) == 330
    assert not case.names and case.moves == {0: list(range(29))}
    assert len(frozen.replay(case.packet(), truth)) == 1027
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    digest = frozen.ClauseDigest()

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            digest.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    with MeteredSolver() as solver:
        solver.configure({"seed": frozen.SEED})
        model = layered_builder({})(solver, case, root, frozen.ARM)
        signature = formula_signature(model, digest)
        assert signature == archived["formula"]
        solver.set_phases(model.formula.phases)
        frozen.check_key(model, solver, truth, "eager")
        conflicts = solver.accum_stats()["conflicts"]
        assert conflicts == archived["solver_conflicts"]
    return dict(formula=signature, solver_conflicts=conflicts, planted_key="SAT", exact_messages=9)


def toys():
    rng = Random(1544007)
    n, a, readers = 7, 2, (0, 3)
    slots = list(range(n))
    pairs, triples = list(product(range(a), repeat=2)), list(product(range(a), repeat=3))
    panels = [({}, "baseline"), ({2: [(0, 0)]}, "one_pair"),
              ({2: [(1, 0)]}, "known_to_hidden"),
              ({3: [(1, 1, 0)]}, "one_triple"),
              ({2: [(0, 1)], 3: [(1, 1, 0)]}, "both"),
              ({2: pairs, 3: triples}, "all")]
    rows = []
    for _ in range(10):
        moves = [list(rng.choice(bank)) for bank in frozen.banks(n, readers)]
        deck = rng.sample(slots, n)
        names = {slot: deck[slot] for slot in rng.sample(slots, 4)}
        text, crib = [[1, 0], [1, 1, 0]], [[1, None], [1, None, None]]
        cipher = frozen.encrypt(text, deck, moves, readers)
        case = frozen.Case(n, a, names, {0: slots}, cipher, crib, "-", "-")
        expected_keys = frozen.brute(case)
        legal = set(expected_keys.values())
        assert frozen.signature(deck, moves) in expected_keys
        variants = {}
        for forbidden, name in panels:
            sets = {width: set(grams) for width, grams in forbidden.items()}
            expected = {t for t in legal if not any(count_hits(t, sets).values())}
            with Cadical300() as solver:
                solver.configure({"seed": frozen.SEED})
                model = layered_builder(forbidden)(solver, case, frozen.toy_root(case), frozen.ARM)
                actual = set()
                while solver.solve():
                    key, _ = frozen.extract(model, solver, "eager")
                    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
                    returned = tuple(map(tuple, key["plaintext"]))
                    assert returned in expected and returned not in actual
                    actual.add(returned)
                    model.block_text(returned)
            assert actual == expected
            variants[name] = len(actual)
        rows.append(dict(legal_keys=len(expected_keys), legal_texts=len(legal), filtered=variants))
    assert any(0 < r["filtered"]["both"] < r["legal_texts"] for r in rows)
    assert all(r["filtered"]["all"] == 0 for r in rows)
    return dict(seed=1544007, cards=n, cases=rows, exhaustive_matches=len(rows) * len(panels))


def size(order, lists):
    packet = WORK / "inputs/en0/full.txt"
    case = local_case(packet)
    with Cadical300() as solver:
        solver.configure({"seed": frozen.SEED})
        model = layered_builder(candidates(lists, "en", order))(
            solver, case, read(packet.with_name("root.json")), frozen.ARM)
        solver.set_phases(model.formula.phases)
        formula = model.formula
        return dict(order=order, counts=formula.counts(), families=formula.family_counts())


def keyed(label, order, lists):
    packet = WORK / "inputs" / label / "full.txt"
    case = local_case(packet)
    truth = read(WORK / "answers" / f"{label}.json")
    assert len(frozen.replay(case.packet(), truth)) == 1027
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    grams = candidates(lists, language(case), order)
    hits = count_hits(truth["plaintext"], {width: set(g) for width, g in grams.items()})
    with Cadical300() as solver:
        solver.configure({"seed": frozen.SEED})
        model = layered_builder(grams)(solver, case, read(packet.with_name("root.json")), frozen.ARM)
        solver.set_phases(model.formula.phases)
        given = assumptions(model, truth)
        assert FALSE not in given
        sat = solver.solve(assumptions=given)
        assert sat == (not any(hits.values()))
        if sat:
            key, _ = frozen.extract(model, solver, "eager")
            assert key == truth
        return dict(planted_key="SAT" if sat else "UNSAT", exact_messages=9, hits=hits,
                    solver_conflicts=solver.accum_stats()["conflicts"])


def solve(packet, root, output, stop, launched, order, lists):
    started = awake()
    packet, root, output, lists = map(Path, (packet, root, output, lists))
    allowed = {p.resolve() for p in (packet, root, output, output.with_suffix(".json.tmp"), lists)}
    asset_paths = (WORK / "assets").resolve()

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        path = Path(os.fsdecode(args[0])).resolve()
        if (("generated" in path.parts and path not in allowed and not path.is_relative_to(asset_paths))
                or "scratch" in path.parts or "raw" in path.parts):
            raise PermissionError(f"Puzzle worker attempted to open an unexported file: {path}")

    sys.addaudithook(guard)
    case = local_case(packet)
    forbidden = candidates(lists, language(case), int(order))
    with patch.object(eager, "build", layered_builder(forbidden)):
        eager.solve(case, read(root), output, float(stop), 400, started, float(launched), frozen.ARM)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "solve":
        solve(*args)
    elif action == "preflight":
        label, output = args
        write(output, preflight(label))
    elif action == "toys":
        write(args[0], toys())
    elif action == "size":
        order, lists, output = args
        write(output, size(int(order), lists))
    elif action == "keyed":
        label, order, lists, output = args
        write(output, keyed(label, int(order), lists))
    else:
        raise ValueError(action)
