"""Independent Boolean encoding of W432's palette and physical equations."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
import resource
import subprocess
import sys
from time import monotonic, process_time

from bank import CAP, GENERATED, PRIME, RESULTS, ROOT, load, save, words_from_audit
from qualify_bank import plant, rejects
from run_bank import check_witness, setup_case

sys.path.insert(0, str(ROOT / "scripts/work/W371"))
from literal import Formula, bits, load as decode, negate, store
from rup import verify
from z3_engine import Engine


def at_most(formula, flags, limit):
    """Track whether each prefix has at least j true flags."""
    at_least = [True] + [False] * (limit + 1)
    for flag in flags:
        at_least = [True] + [
            formula.or_(at_least[j], formula.and_(flag, at_least[j - 1]))
            for j in range(1, limit + 2)]
    formula.clause(negate(at_least[-1]))


def modular_add(formula, left, right, prime):
    width = len(left) + 1
    raw, _ = formula.add((*left, False), (*right, False))
    wrapped, overflow = formula.add(raw, bits((1 << width) - prime, width))
    # Carry from adding 2**width - prime is exactly the test raw >= prime.
    return tuple(formula.xor(a, formula.and_(overflow, formula.xor(a, b)))
                 for a, b in zip(raw[:-1], wrapped[:-1]))


class PhysicalBank:
    def __init__(self, rows, words, prime, cap):
        self.formula = formula = Formula()
        self.prime, self.width, self.cap = prime, (prime - 1).bit_length(), cap
        self.rows, self.words = rows, words
        self.differences = []

        def slot():
            return tuple(formula.variable() for _ in range(self.width))

        def mismatches(row, v):
            return tuple(negate(b) if one else b for b, one in zip(row, bits(v, self.width)))

        self.glyphs = {(p, g): bits(0, self.width) if g == row[0] else slot()
                       for p, row in enumerate(rows) for g in sorted(set(row))}
        self.actions = {a: slot() for a in sorted(set().union(*words))}
        self.palette = [formula.variable() for _ in range(prime)]
        for row in (*self.glyphs.values(), *self.actions.values()):
            for extra in range(prime, 1 << self.width):
                formula.clause(*mismatches(row, extra))
        at_most(formula, self.palette, cap)
        for row in self.actions.values():
            for residue, active in enumerate(self.palette):
                formula.clause(*mismatches(row, residue), active)
        for p, row in enumerate(rows):
            for a, b in combinations(sorted(set(row)), 2):
                different = []
                for x, y in zip(self.glyphs[p, a], self.glyphs[p, b]):
                    if type(x) is bool or type(y) is bool:
                        different.append(formula.xor(x, y))
                    else:
                        # Existential witness of one differing bit.
                        z = formula.variable()
                        formula.clause(-z, x, y)
                        formula.clause(-z, -x, -y)
                        different.append(z)
                        self.differences.append((z, x, y))
                formula.clause(*different)
        transition = {(p, left, right, action)
                      for p, (row, word) in enumerate(zip(rows, words))
                      for left, right, action in zip(row, row[1:], word[1:])}
        for p, left, right, action in sorted(transition):
            expected = modular_add(formula, self.glyphs[p, left], self.actions[action], prime)
            formula.bits_equal(self.glyphs[p, right], expected)

    def to_witness(self, assignment, alphabet):
        assert self.formula.accepts(assignment)
        deltas = {key: decode(assignment, row) for key, row in self.actions.items()}
        decks = []
        for p, (row, word) in enumerate(zip(self.rows, self.words)):
            step = deltas[word[0]]
            slots = {(step + decode(assignment, self.glyphs[p, glyph])) % self.prime: glyph
                     for glyph in set(row)}
            assert len(slots) == len(set(row))
            remaining = iter(sorted(set(alphabet) - set(row)))
            decks.append(tuple(slots[i] if i in slots else next(remaining) for i in range(len(alphabet))))
        return {"orbit_size": self.prime, "action_scalars": sorted(deltas.items()), "reset_decks": decks}

    def phases(self, witness):
        phases = {}
        scalars = dict(witness["action_scalars"])
        for p, (row, deck) in enumerate(zip(self.rows, witness["reset_decks"])):
            offsets = {glyph: i for i, glyph in enumerate(deck)}
            start = offsets[row[0]]
            for g in set(row):
                store(phases, self.glyphs[p, g], (offsets[g] - start) % self.prime)
        for action, row in self.actions.items():
            store(phases, row, scalars[action])
        present = set(scalars.values())
        phases.update({v: residue in present for residue, v in enumerate(self.palette)})
        return phases


def digest(path):
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return {"size": path.stat().st_size, "sha256": digest.hexdigest()}


def write_cnf(formula, path):
    with path.open("w") as out:
        out.write(f"p cnf {formula.size} {len(formula.clauses)}\n")
        for row in formula.clauses:
            out.write(" ".join([*map(str, row), "0"]) + "\n")


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def controls():
    from qualify_bank import Independent
    from random import Random
    began = process_time()
    engine = Engine()
    checked = []
    archive = load(RESULTS / "controls.json")
    for tag, example in sorted(archive["tiny"]["extra_tie_examples"].items()):
        p, rows = example["prime"], tuple(map(tuple, example["rows"]))
        columns = {i: tuple(map(tuple, pair)) for i, pair in enumerate(example["ties"])}
        audit = Independent(rows, columns, ())
        for arm, expected in enumerate(example["counts"]):
            kept = set(range(len(columns) - 1 + arm))
            words = words_from_audit(audit, kept)
            for c in range(1, p + 1):
                model = PhysicalBank(rows, words, p, c)
                path = GENERATED / f"sat_control_{tag}_{arm}_{c}.drat"
                run = engine.solve(model.formula, 4, path)
                if any(size <= c for size in expected):
                    assert run["status"] == "SAT"
                    candidate = model.to_witness(run["assignment"], range(p))
                    assert len({d for _, d in candidate["action_scalars"]}) in expected
                    for row, word, deck in zip(rows, words, candidate["reset_decks"]):
                        shifts = dict(candidate["action_scalars"])
                        current = 0
                        for observed, action in zip(row, word):
                            current = (current + shifts[action]) % p
                            assert deck[current] == observed
                    record = {}
                else:
                    assert run["status"] == "UNSAT"
                    record = verify(model.formula, path, process_time() + 4)
                checked.append({"pair": tag, "arm": arm, "prime": p, "cap": c,
                                "decision": run["status"], "proof": record})
    formula = Formula()
    left = tuple(formula.variable() for _ in range(7))
    right = tuple(formula.variable() for _ in range(7))
    total = modular_add(formula, left, right, PRIME)
    for a in range(PRIME):
        for b in range(PRIME):
            start = {}
            store(start, left, a)
            store(start, right, b)
            assignment = formula.evaluate(start)
            assert decode(assignment, total) == (a + b) % PRIME
    corrupted = (*total[:-1], negate(total[-1]))
    rejects(lambda: assert_zero(formula, left, right, corrupted))

    plants = []
    rng = Random(20261203432)
    for ordinal, size in enumerate((1, 16, 26, 29) * 2 + (30, 31, 40, 50) * 2):
        audit, witness_record, _ = plant(rng, size)
        words = words_from_audit(audit, set(audit.columns))
        model = PhysicalBank(audit.rows, words, PRIME, CAP)
        phases = model.phases(witness_record["witness"])
        # Set the existential differing-bit witnesses from the supplied chart.
        phases.update({z: phases[a] != phases[b] for z, a, b in model.differences})
        data = model.formula.evaluate(phases)
        assert model.formula.accepts(data) == (size <= CAP)
        plants.append({"ordinal": ordinal, "repertoire": size, "clauses": len(model.formula.clauses),
                       "assigned_chart_passes": size <= CAP})
    save(RESULTS / "sat_controls.json", {"tiny": checked, "arithmetic_pairs": PRIME ** 2,
                                        "corrupt_arithmetic_rejected": True, "full_size": plants,
                                        "version": engine.version, "cpu": process_time() - began})


def assert_zero(formula, left, right, expression):
    phases = {v: False for v in (*left, *right)}
    assert decode(formula.evaluate(phases), expression) == 0


def run_sat(ordinal, seconds):
    began, wall = process_time(), monotonic()
    load(RESULTS / "sat_controls.json")
    menu, audit, mask, kept, _ = setup_case(ordinal)
    words = menu.partition(kept)
    assert words == words_from_audit(audit, kept)
    model = PhysicalBank(audit.rows, words, PRIME, CAP)
    engine = Engine()
    path = GENERATED / f"sat{ordinal}.drat"
    formula_path = GENERATED / f"sat{ordinal}.cnf"
    write_cnf(model.formula, formula_path)
    receipt = {"ordinal": ordinal, "mask": mask, "variables": model.formula.size,
               "clauses": len(model.formula.clauses), "version": engine.version,
               "cnf": digest(formula_path)}
    chart = RESULTS / f"chart{ordinal}.json"
    hint = load(chart).get("witness") if chart.exists() else None
    phases = model.phases(hint) if hint else None
    run = engine.solve(model.formula, max(1, seconds - (monotonic() - wall)), path, phases)
    receipt["solver_status"] = run["status"]
    receipt["search_cpu"] = process_time() - began
    receipt["search_wall"] = monotonic() - wall
    start = total_cpu()
    if run["status"] == "SAT":
        witness = model.to_witness(run["assignment"], sorted(audit.alphabet))
        assert len({d for _, d in witness["action_scalars"]}) <= CAP
        receipt.update(status="FEASIBLE", witness=witness, replay=check_witness(audit, mask, witness))
    elif run["status"] == "UNSAT":
        try:
            independent = PhysicalBank(audit.rows, words_from_audit(audit, kept), PRIME, CAP)
            assert independent.formula.clauses == model.formula.clauses
            proc = subprocess.run([str(GENERATED / "rup_check"), str(formula_path), str(path)],
                                  check=True, capture_output=True, text=True, timeout=48)
            receipt.update(status="EXCLUDED", proof=json.loads(proc.stdout), trace=digest(path))
        except (AssertionError, subprocess.SubprocessError) as error:
            receipt.update(status="UNKNOWN", reason=str(error))
    else:
        receipt.update(status="UNKNOWN", reason=run["reason"])
    receipt["replay_cpu"] = total_cpu() - start
    if receipt["status"] != "EXCLUDED":
        path.unlink(missing_ok=True)
    target = RESULTS / f"sat{ordinal}.json"
    save(target, receipt)
    print(ordinal, receipt["status"], receipt["search_cpu"], receipt["search_wall"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int)
    parser.add_argument("--seconds", type=int, default=84)
    args = parser.parse_args()
    if args.ordinal is None:
        controls()
    else:
        resource.setrlimit(resource.RLIMIT_CPU, (args.seconds + 54, args.seconds + 54))
        run_sat(args.ordinal, args.seconds)
