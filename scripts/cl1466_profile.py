"""Collect constraint counts and live resident memory from the original clauses."""
from contextlib import contextmanager
import json
import os

from cg1426_pool import MeteredFormula
from cn1420_run import resident
from sc1409_replay_sat import FALSE, Permutation, awake, members

import cs1464_engine as baseline
import sc1409_sat

OLD_LAYOUT = baseline.layout
KEY_VARIABLES = sc1409_sat.key_variables


class ProfileFormula(MeteredFormula):
    @contextmanager
    def section(self, name):
        if name == "emissions" and self.family == "known_letters":
            name = self.family
        with super().section(name):
            yield

    def amo(self, choices):
        with self.section("at_most_one"):
            super().amo(choices)

    def exactly_one(self, choices):
        with self.section("at_least_one"):
            self.add(*choices)
        self.amo(choices)


class KnownLetters:
    def emit(self, edge):
        if edge in self.known:
            with self.formula.section("known_letters"):
                return super().emit(edge)
        return super().emit(edge)


def profile_layout(mode, case, root):
    encoding, *other = OLD_LAYOUT(mode, case, root)

    class ProfilePool(KnownLetters, encoding):
        pass

    return ProfilePool, *other


def run(case, root, output, deadline, limit, started, invoked):
    baseline.layout = profile_layout
    baseline.MeteredFormula = ProfileFormula
    sc1409_sat.key_variables = metered_key_variables
    stream = output.with_suffix(".profile.jsonl")
    loaded = {}

    class LoadingSolver(baseline.Cadical300):
        def set_phases(self, phases):
            super().set_phases(phases)
            if not loaded:
                loaded.update(elapsed=awake() - started, rss_bytes=resident(os.getpid()))

    baseline.Cadical300 = LoadingSolver

    def observe(path, snapshot):
        event = {k: snapshot.get(k) for k in (
            "elapsed", "status", "current_cnf", "native_clauses", "sat",
            "build_and_root_seconds", "complete_sat_models", "rejected_partial_models",
        )}
        event.update(rss_bytes=resident(os.getpid()), certificates=len(snapshot["certificates"]))
        with stream.open("a") as handle:
            handle.write(json.dumps(event, separators=(",", ":")) + "\n")
        write(path, snapshot | {"just_loaded": loaded})

    from sc1409_replay_io import write
    baseline.write = observe
    baseline.solve(case, root, output, deadline, limit, started, invoked, "adaptive")


def metered_key_variables(formula, case, root):
    if not isinstance(formula, ProfileFormula):
        return KEY_VARIABLES(formula, case, root)
    size = case.n
    with formula.section("names_and_root"):
        names = Permutation(formula, root[case.a * size:(case.a + 1) * size])
    moves = []
    with formula.section("move_row_choice"):
        for x in range(case.a):
            offset = x * size
            masks = [0] * size
            for new, mask in enumerate(root[offset:offset + size]):
                for old in members(mask):
                    masks[old] |= 1 << new
            move = Permutation(formula, masks)
            moves.append(move)
            if all(mask.bit_count() == 1 for mask in masks):
                continue
            # A nonbaseline arc is in the unadvanced permutation. Exactly 3 moved
            # sites force a directed triangle. On 4 moved sites enforce reciprocity.
            diagonal = [move.forward[(new + 1) % size].get(new, FALSE) for new in range(size)]
            formula.phases += [lit for lit in diagonal if lit > 1]
            identity, triangle, swaps = [formula.fresh() for _ in range(3)]
            formula.exactly_one([identity, triangle, swaps])
            formula.phases.append(identity)
            for lit in diagonal:
                formula.add(-identity, lit)
            formula.guarded_count([-lit for lit in diagonal], 3, triangle)
            formula.guarded_count([-lit for lit in diagonal], 4, swaps)
            for old, row in enumerate(move.forward):
                for new, lit in row.items():
                    src = (old - 1) % size
                    if new == src:
                        continue
                    reverse = move.forward[(new + 1) % size].get(src, FALSE)
                    formula.add(-swaps, -lit, reverse)
                    formula.add(-triangle, -lit, -reverse)
    return names, moves
