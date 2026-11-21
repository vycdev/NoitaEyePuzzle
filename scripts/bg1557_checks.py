"""Freeze and verify the copy-class subsets for synthetic practice puzzles."""
from array import array
from dataclasses import fields
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import load_case
import ct1544_worker as frozen
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, replay
from kn25_1493_checks import assumptions, extract
import kn25_1493_eager as eager
from sc1409_replay_io import Case, pin, read, text_hash, verify, write
from sc1409_replay_sat import FALSE
from sc1409_sat import SEED

WORK = Path("generated/bg1557")
SNAP = WORK / "inputs"
OUT = Path("results/tiebag360_1557_20261121")
ASSETS = Path("generated/ag1539/assets")
ORDER = ("en1", "en0", "fi1", "fi0")
NULL = "en0-shuffle"


def source(label):
    return SNAP / "inputs" / f"{label}.txt"


def root_path(label):
    return SNAP / "inputs" / f"{label.removesuffix('-shuffle')}.root.json"


def truth_path(label):
    return SNAP / "answers" / f"{label}.json"


def load_local(packet):
    case = load_case(packet)
    case.lm, case.source_model = (str(ASSETS / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def pairs(groups):
    return {tuple(pair) for group in groups for pair in combinations(map(tuple, group), 2)}


def select_groups(groups, background, dropped):
    if not dropped:
        return groups
    retained = [group for i, group in enumerate(groups) if i not in dropped]
    retained_cells = {tuple(cell) for group in retained for cell in group}
    for group in background:
        covered = [tuple(cell) in retained_cells for cell in group]
        assert all(covered) or not any(covered)
        if not any(covered):
            retained.append(group)
    return sorted(retained)


def bag_mask(label, bag, size):
    if bag == 0:
        return None, []
    seed = sha256(f"{label}{bag}".encode("ascii")).hexdigest()
    rng = Random(int(seed, 16))
    return seed, [i for i in range(size) if rng.randrange(3) == 0]


def compare_pin(path, expected):
    actual = pin(path)
    assert (actual["bytes"], actual["sha256"]) == (expected["bytes"], expected["sha256"]), path
    return actual


def prepare():
    prior = SNAP / "receipts"
    cohort, stage2, pins = (read(prior / f"{name}.json") for name in ("COHORT", "STAGE2", "PINS"))
    assert stage2["status"] == "COMPLETE" and stage2["frozen_k"] == 4
    solver = pins["source_pins"]["solver"]
    # Verify the active solver and C1 dependencies against the 1554 pins.
    files = {row["path"]: row for row in solver["dependencies"] + solver["historical"]}
    files.update({row["path"]: row for row in pins["verified"]
                  if row["path"] in {"scripts/ag1539_grade.py", "scripts/cg1426_pool.py",
                                    "results/guard38_1404_20261118/GUARD_THRESHOLDS.json",
                                    sys.executable}
                  or Path(row["path"]).name.startswith("pysolvers.")})
    files = {path: verify(row) for path, row in files.items()}
    assets = [compare_pin(ASSETS / Path(row["path"]).name, row) for row in solver["assets"]]
    assert SEED == pins["seed"] == 1409
    background = read(SNAP / "ties" / f"{NULL}.json")["nonsingleton_classes"]
    assert (background == read("results/softclass360_1556_20261121/PINS.json")["hard_background"]
            and len(pairs(background)) == 257)
    inputs, masks = {}, {}
    for label in (*ORDER, NULL):
        tag = label.removesuffix("-shuffle")
        is_null = label != tag
        spec = cohort["plants"][tag]
        row = stage2["shuffles" if is_null else "plants"][tag]
        ties = SNAP / "ties" / f"{label}.json"
        if tag == "fi0" and not all(p.is_file() for p in (source(label), root_path(label), ties, truth_path(label))):
            continue
        case = load_local(source(label))
        cipher = SNAP / "inputs" / f"{label}.cipher.json"
        tie_data = read(ties)
        assert case.ciphertext == read(cipher)
        assert text_hash(case.ciphertext) == row["ciphertext_sha256"] == tie_data["ciphertext_sha256"]
        assert tie_data["trim_k"] == 4 and case.n == 29 and case.a == 27
        assert case.readers == cohort["readers"] and not case.names and case.moves == {0: list(range(29))}
        assert sum(x is not None for body in case.crib for x in body) == 360
        assert list(map(len, case.ciphertext)) == tie_data["lengths"]
        prefix = SNAP / "inputs" / f"{label}.prefix.txt"
        groups = tie_data["nonsingleton_classes"]
        assert groups == sorted(groups) and pairs(background) <= pairs(groups)
        inputs[label] = dict(packet=compare_pin(source(label), spec["null_packet" if is_null else "packet"]),
                             root=compare_pin(root_path(label), spec["root"]),
                             prefix=compare_pin(prefix, spec["prefix"]), cipher=pin(cipher),
                             ties=compare_pin(ties, row["trimmed_tie_file"]))
        if is_null:
            original = load_local(source(tag))
            assert all(getattr(case, k.name) == getattr(original, k.name)
                       for k in fields(Case) if k.name != "ciphertext")
            assert groups == background
        else:
            inputs[label]["answer"] = compare_pin(truth_path(label), spec["answer"])
        masks[label] = []
        for bag in range(4):
            seed, dropped = bag_mask(label, bag, len(groups))
            reduced = select_groups(groups, background, set(dropped))
            masks[label].append(dict(bag=bag, seed_sha256=seed, dropped=dropped,
                                     active_full_classes=len(groups) - len(dropped),
                                     effective_classes=len(reduced), effective_pairs=len(pairs(reduced))))
    write(OUT / "MASKS.json", dict(background=background, cases=masks))
    write(OUT / "PINS.json", dict(prior=[pin(prior / f"{name}.json") for name in ("PINS", "COHORT", "STAGE2")],
                                prior_plan=pin(prior / "PLAN.md"), dependencies=files,
                                assets=assets, inputs=inputs, native_seed=SEED))


def groups_for(label, arm):
    spec = read(OUT / "MASKS.json")
    background = spec["background"]
    groups = read(SNAP / "ties" / f"{label}.json")["nonsingleton_classes"]
    if arm == "background":
        return select_groups(groups, background, set(range(len(groups))))
    mask = spec["cases"][label][0 if arm == "hard" else int(arm)]
    return select_groups(groups, background, set(mask["dropped"]))


class Fanout:
    def __init__(self, digest, solver):
        self.digest, self.solver = digest, solver

    def add_clause(self, clause):
        self.digest.add_clause(clause)
        self.solver.add_clause(clause)

    def set_phases(self, phases):
        self.solver.set_phases(phases)


def specialize(model, base, groups):
    """Measure the ordered formula produced by appending the frozen tie clauses."""
    sink = frozen.ClauseDigest()
    sink.hash, sink.buffer = base.hash.copy(), array("i", base.buffer)
    formula = model.formula
    old_sink = formula.solver
    counts = formula.variables, formula.clauses, formula.literals
    formula.solver = sink
    try:
        frozen.add_equalities(model, groups)
        return dict(sha256=sink.digest(), counts=formula.counts())
    finally:
        formula.solver = old_sink
        formula.variables, formula.clauses, formula.literals = counts
        formula.by_family.pop("copy_ties", None)


def formula(label):
    expected = read(SNAP / "receipts" / "STAGE2.json")
    groups = read(SNAP / "ties" / f"{label}.json")["nonsingleton_classes"]
    background = read(OUT / "MASKS.json")["background"]
    case, root = load_local(source(label)), read(root_path(label))
    assert sys.byteorder == "little"
    base = frozen.ClauseDigest()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(Fanout(base, solver), case, root, frozen.ARM)
        hard = specialize(model, base, groups)
        hard_path = SNAP / "receipts" / f"{label.upper()}_DECODE.json"
        archived_counts = None
        if hard_path.is_file():
            archived_counts = read(hard_path)["initial_cnf"]
            assert hard["counts"] == archived_counts
        all_on = specialize(model, base, groups_for(label, "hard"))
        all_off = specialize(model, base, groups_for(label, "background"))
        assert all_on == hard and all_off == specialize(model, base, background)
        bags = [specialize(model, base, groups_for(label, str(bag))) for bag in range(4)]
        assert bags[0] == all_on
        result = dict(label=label, hard_1554_rebuilt=hard, hard_1554_archived_counts=archived_counts,
                      all_on=all_on, all_off=all_off, bags=bags, background_pairs=len(pairs(background)))
        if label != NULL:
            truth = read(truth_path(label))
            assert len(replay(case.packet(), truth)) == 1027
            if label == "en0":
                from lf1458_family import make_context
                assert make_context(case.readers)["encrypt"](truth["plaintext"], truth, case.n) == case.ciphertext
                result["roundtrip"] = dict(exact_messages=9, characters=1027, independent_encrypt=True)
            given = assumptions(model, truth)
            assert FALSE not in given and solver.solve(assumptions=given)
            assert extract(model, solver, "eager")[0] == truth
        frozen.add_equalities(model, groups)
        assert base.digest() == hard["sha256"] and model.formula.counts() == hard["counts"]
        if label != NULL:
            sat = solver.solve(assumptions=given)
            if sat:
                assert extract(model, solver, "eager")[0] == truth
            result["planted_key_all_on"] = "SAT" if sat else "UNSAT"
            assert result["planted_key_all_on"] == expected["plants"][label]["planted_key"]
    return result


def toy():
    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    background = [[[0, 0], [1, 0]]]
    groups = [[[0, 0], [1, 0], [1, 3]], [[0, 1], [1, 2]]]
    masks = [set(i for i, drop in enumerate(bits) if drop) for bits in product((False, True), repeat=2)]
    for attempt in range(100):
        moves = [list(rng.choice(rows)) for rows in banks(n, readers)]
        q = rng.sample(slots, n)
        names = {slot: q[slot] for slot in rng.sample(slots, 4)}
        text, known = [[1, 0], [1, 1, 0, 1]], [[1, None], [1, None, None, None]]
        case = Case(n, a, names, {0: slots}, encrypt(text, q, moves, readers), known, "-", "-")
        keys = brute(case)
        want = [{key: plain for key, plain in keys.items()
                 if frozen.matches(plain, background + [g for i, g in enumerate(groups) if i not in mask])}
                for mask in masks]
        if len({len(rows) for rows in want}) >= 3:
            break
    else:
        raise AssertionError("No informative seven-card toy")
    results = []
    for mask, expected in zip(masks, want, strict=True):
        actual = {}
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            selected = select_groups(groups, background, mask)
            model = frozen.tied_builder(eager.build, selected)(solver, case, toy_root(case), frozen.ARM)
            while solver.solve():
                key, pushes = extract(model, solver, "eager")
                sig = signature(key["q"], key["T"])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key["plaintext"]))
                model.block(key, pushes)
        assert actual == expected
        results.append(dict(dropped=sorted(mask), exact_keys=len(actual)))
    return dict(status="PASS", card_count=n, attempt=attempt, masks=results, mixed_background_class=True)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "prepare":
        prepare()
    elif action == "formula":
        label, out = args
        write(out, formula(label))
    elif action == "toy":
        write(args[0], toy())
    elif action == "solve":
        packet, root, out, stop, invoked, ties = args
        with patch.object(frozen, "load_case", load_local):
            frozen.solve(packet, root, out, float(stop), float(invoked), ties)
    else:
        raise ValueError(action)
