"""Fresh native-row controls and exhaustive small charts before Eye search."""

import tempfile
from collections import Counter
from itertools import combinations, pairwise, product
from random import Random

from certify import (
    CHECKER, GEN, RESULTS, Meter, compile_checker, cpu, metadata, native_check, query, write_proof,
)
from controls import positive
from decision import binary_witness, projection
from framing import native_layout, read, save
from histogram import matched
from onehot import ANCHOR, clause_set, decode, encode, independent_base, literal_possible, replay, tapes
from pysat.solvers import Minisat22
from rup_replay import check as w203_check


def finite(packet, labels, phases, cutoffs, totals, *, encoder=encode,
           rebuild=independent_base, decoder=decode):
    charts = [dict(zip(labels, (0, *tail), strict=True))
              for tail in product(range(3), repeat=len(labels) - 1)]
    for phase in phases:
        last_sat = set()
        for cutoff in cutoffs:
            rows = tapes(packet, phase, cutoff)
            physical = tapes(packet, phase, cutoff, independent=True)
            assert rows == physical
            clauses, top, flags, states = encoder(rows, labels)
            independent, other_top = rebuild(physical, labels)
            assert top == other_top and clause_set(clauses) == clause_set(independent)
            this_sat = set()
            with Minisat22(bootstrap_with=clauses) as solver:
                for i, chart in enumerate(charts):
                    holds = literal_possible(physical, chart)
                    assumptions = [flags[g][c] for g, c in chart.items()]
                    assert solver.solve(assumptions=assumptions) == holds
                    if holds:
                        this_sat.add(i)
                        witness = decoder(solver.get_model(), flags, states)
                        assert witness["chart"] == chart
                        replay(physical, chart, witness["states"], labels)
                    totals["fixed_chart_checks"] += 1
                assert solver.solve() == bool(this_sat)
            assert last_sat <= this_sat
            last_sat = this_sat
            totals["scope_checks"] += 1


def tiny_scopes(**formulation):
    small = (ANCHOR, 0, 1)
    extended = (*small, 2)
    counts = Counter()
    for length in (3, 6):
        for word in product(small, repeat=length):
            if any(a == b for a, b in pairwise(word)):
                continue
            shapes = [(word,)]
            if length == 6:
                shapes.append((word[:3], word[3:]))
            for shape in shapes:
                finite((shape,), small, range(3), range(3), counts, **formulation)
    for word in product(extended, repeat=3):
        finite(((word,),), extended, (0,), (0,), counts, **formulation)
    return counts


def tiny(meter):
    start = cpu()
    extended = (ANCHOR, 0, 1, 2)
    with meter.charge("audit"):
        counts = tiny_scopes()
        compile_checker()
        # Independently corroborate the watcher and exercise rejected evidence.
        base = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
        known = write_proof("tiny_checker_accept", ["2 0", "d 2 0", "-2 0", "0"])
        early = write_proof("tiny_checker_reject", ["0"])
        checked = native_check(base, 2, known, "tiny_checker_accept", 5)
        invalid = native_check(base, 2, early, "tiny_checker_reject", 5)
        assert checked["status"] == "UNSAT" and checked["additions"] == 3
        assert invalid["status"] != "UNSAT" and "RUP failure at addition 1" in invalid["reason"]
        assert w203_check(base, 2, known, cap=3)["verified_additions"] == 3
        try:
            w203_check(base, 2, early, cap=3)
        except ValueError as error:
            assert "not RUP" in str(error)
        else:
            raise ValueError("the W203 checker accepted the premature empty clause")
    # Independent free rows on the six edges of a four-label clique.
    packet = (tuple((a, b, a) for a, b in combinations(extended, 2)),)
    rows = tapes(packet, 0, 0)
    physical = tapes(packet, 0, 0, independent=True)
    with meter.charge("audit"):
        cnf, _, flags, states = projection(physical, extended)
        with Minisat22(bootstrap_with=cnf) as solver:
            assert solver.solve()
            shadow = binary_witness(physical, solver.get_model(), flags, states)
        assert not any(literal_possible(physical, dict(zip(extended, (0, *tail), strict=True)))
                       for tail in product(range(3), repeat=3))
    full = query(rows, physical, "tiny_clique", 3, meter, extended)
    assert full["status"] == "UNSAT"
    result = {**counts, "clique_edges": list(combinations(extended, 2)),
              "clique_binary": shadow, "clique_full": full, "proof_mutation_rejected": True,
              "checker": metadata(CHECKER), "cpu_seconds": cpu() - start, "passed": True}
    save(RESULTS / "tiny.json", result)
    print("tiny", dict(counts), "binary SAT/full UNSAT", flush=True)


def controls(meter):
    receipt = RESULTS / "controls.json"
    outcomes = read(receipt)["packets"] if receipt.exists() else []
    assert [row["seed"] for row in outcomes] == list(range(374000, 374000 + len(outcomes)))
    with meter.charge("audit"):
        layout = native_layout()
        tempfile.tempdir = str(GEN)
    for i in range(len(outcomes), 12):
        start = cpu()
        seed = 374000 + i
        phase = i % 3
        rng = Random(seed)
        with meter.charge("audit"):
            for attempt in range(1, 1025):
                planted = positive(layout, rng, phase, "restart")
                if planted is not None:
                    break
            else:
                raise ValueError(f"fresh plant generation exhausted at {seed}")
            packet, truth = planted
            shadow, changed = matched(packet, Random(374100 + i))
            all_tapes = {p: tapes(packet, p, 25, independent=True) for p in range(3)}
            all_shadows = {p: tapes(shadow, p, 25, independent=True) for p in range(3)}
            for p in range(3):
                assert set(all_tapes[p]) == set(all_shadows[p])
                for key in all_tapes[p]:
                    old, new = all_tapes[p][key], all_shadows[p][key]
                    assert [pos for pos, _ in old] == [pos for pos, _ in new]
                    assert Counter(g for _, triple in old for g in triple) == Counter(
                        g for _, triple in new for g in triple)
            planted_profiles = replay(all_tapes[phase], truth["chart"], truth["row_states"])
            path = GEN / f"controls_{seed}.json"
            save(path, {"plant": packet, "truth": truth, "shuffle": shadow})
            packet_record = metadata(path)
        outcome = {"seed": seed, "phase": phase, "attempt": attempt, "control": packet_record,
                   "shuffle_seed": 374100 + i, "changed_cells": changed,
                   "forced_discontinuities": truth["forced_discontinuities"],
                   "generating_profile_counts": planted_profiles}
        outcome["plant"] = query(tapes(packet, phase, 25), all_tapes[phase], f"plant_{seed}", 35, meter)
        outcome["shuffles"] = [
            query(tapes(shadow, p, 25), all_shadows[p], f"shuffle_{374100 + i}_phase{p}", 9, meter)
            for p in range(3)
        ]
        outcome["cpu_seconds"] = cpu() - start
        outcomes.append(outcome)
        save(receipt, {"packets": outcomes,
                       "passed": len(outcomes) == 12 and all(row["plant"]["status"] == "SAT" for row in outcomes)})
        print(seed, "plant", outcome["plant"]["status"], "shuffles",
              [row["status"] for row in outcome["shuffles"]], round(outcome["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "controls"))
    stage = parser.parse_args().stage
    meter = Meter()
    if stage == "tiny":
        tiny(meter)
    else:
        assert read(RESULTS / "tiny.json")["passed"]
        controls(meter)
