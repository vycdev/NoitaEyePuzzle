"""Sparse W4 replay rounds with exact, rebuilt deletion checks."""
from pathlib import Path
import sys
from time import process_time

from pysat.solvers import Cadical195

from cg1914_solver import BATCH, ROUND_LIMIT, ROUND_WIDTH, SHRINK_CPU, deadline_timer, distinct_pairs
from ft1578_runtime import awake, environment, read, utc, write
from jm1896_solver import Capped, EXTENSION, PREFIX_SWEEPS, initial_prefixes, inspect_candidate
from wr1784_rule import row_legal, bans
from wr1910_solver import SupportSAT, inputs, propagate


class ScopedClauses:
    """A sparse encoding is valid under the menu scope used to compile it."""

    def __init__(self, solver, scope):
        self.solver = solver
        self.scope = scope

    def add_clause(self, clause):
        self.solver.add_clause([-self.scope, *clause])

    def get_model(self):
        return self.solver.get_model()


def resets_and_rows(packet, menus, held, guard):
    released = set(range(packet["a"])) - set(held)
    choices, native = inputs(packet, menus, released)
    if choices is None or any(not choices[x] for x in held):
        return None, {}, None
    choices, reset, _ = propagate(packet, choices, native, guard, PREFIX_SWEEPS)
    if choices is None or any(not row.counts()["move_upper_bound"] for row in native.values()):
        return None, native, reset
    return choices, native, reset


def compile_round(solver, packet, menus, held, guard, stats):
    # A missing assumption cannot turn a menu-only frame into a native W4
    # frame. Disable the scoped constraints on omission, and rebuild exactly
    # for deletion trials. Pins whose legal move is in the menu need no guard.
    legal, _ = inputs(packet, menus, set())
    pins = dict(packet["moves"])
    pins.setdefault(0, list(range(packet["n"])))
    named = [x for x in held if x not in pins or pins[x] not in legal[x]]
    excluded = [x for x in named if not legal[x]]
    assumptions = {x: i + 1 for i, x in enumerate(named)}
    scope = len(assumptions) + 1
    choices, native, reset = (None, {}, None) if excluded else resets_and_rows(packet, menus, held, guard)

    # Reserve the names before allocating FrameSAT's first variable.
    if excluded:
        for x in excluded:
            solver.add_clause([-assumptions[x]])
        stats.update(vars=len(assumptions), clauses=len(excluded), compile_refutation="empty legal menu")
        return None, assumptions
    if named:
        solver.add_clause([-lit for lit in assumptions.values()] + [scope])
    if choices is None:
        solver.add_clause([-scope] if named else [])
        stats.update(vars=scope if named else 0, clauses=1 + bool(named),
                     compile_refutation="incompatible known-prefix routes or pins")
        return None, assumptions

    class SparseSAT(SupportSAT):
        def fresh(self):
            if self.top == 0 and named:
                self.top = scope
            return super().fresh()

    scoped_solver = ScopedClauses(solver, scope) if named else solver
    circuit = SparseSAT(scoped_solver, packet, choices, reset, native)
    stats.update(held_rows=len(held), scoped_rows=named, native_rows=sorted(native),
                 menu_sizes=list(map(len, choices)), reset_slots_named=sum(m.bit_count() == 1 for m in reset))
    return circuit, assumptions


def decide(packet, menus, held, cap, deadline, bridge, stats, pulse=lambda: None):
    """One exact scoped decision, including lazy replay and construction time."""
    started = process_time()
    stats.update(status="BUILDING", conflicts=0, sat_calls=0, candidates=0)
    circuit = None
    initial = None
    assumptions = {}

    def guard():
        if process_time() >= cap or awake() >= deadline:
            raise Capped

    with Cadical195(use_timer=True) as solver, deadline_timer(solver, bridge) as set_deadline:
        try:
            guard()
            circuit, assumptions = compile_round(solver, packet, menus, held, guard, stats)
            for m, end in enumerate(initial_prefixes(packet)):
                if circuit is not None:
                    for stop in range(EXTENSION, end + EXTENSION, EXTENSION):
                        guard()
                        circuit.extend(m, min(stop, end))
            initial = (dict(vars=circuit.top, clauses=circuit.clauses + bool(assumptions))
                       if circuit else {k: stats[k] for k in ("vars", "clauses")})
            stats.update(initial=initial, status="SEARCHING")
            pulse()
            set_deadline(cap, deadline)
            inverse = {lit: x for x, lit in assumptions.items()}
            while True:
                guard()
                solver.conf_budget(BATCH)
                verdict = solver.solve_limited(assumptions=list(inverse))
                stats["sat_calls"] += 1
                stats["conflicts"] = solver.accum_stats()["conflicts"]
                pulse()
                if verdict is None:
                    continue
                if not verdict:
                    failed = solver.get_core() or []
                    assert len(set(failed)) == len(failed) and set(failed) <= set(inverse)
                    stats.update(status="UNSAT", raw_core=sorted(inverse[lit] for lit in failed))
                    return None
                assert circuit is not None
                stats["candidates"] += 1
                q, rows = circuit.candidate()
                text, failed = inspect_candidate(packet, q, rows)
                if all(i is None for i in failed):
                    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
                    assert all(rows[x] in menus[x] for x in held)
                    assert all(row_legal(row, x, packet["sites"], packet["n"], observed[x])
                               for x, row in enumerate(rows))
                    stats["status"] = "LEGAL_KEY"
                    return dict(q=q, T=rows, plaintext=text)
                for m, i in enumerate(failed):
                    if i is not None:
                        assert i >= circuit.lengths[m]
                        guard()
                        circuit.extend(m, min(len(packet["crib"][m]), i + EXTENSION))
        except Capped:
            stats.update(status="CAPPED", reason="CPU budget" if process_time() >= cap else "awake deadline")
            return None
        finally:
            stats.update(cpu_s=process_time() - started, sat_cpu_s=solver.time_accum(), **solver.accum_stats())
            if circuit is not None:
                stats.update(vars=circuit.top, clauses=circuit.clauses + bool(assumptions),
                             lengths=circuit.lengths.copy())


def run(packet, menus, mask, budget, deadline, bridge, *, pilot_free=None, report=lambda **_row: None):
    started = process_time()
    cap = started + budget
    held = set(range(packet["a"])) - set(pilot_free or ())
    rank = distinct_pairs(packet, mask)
    releases, rounds = [], []
    status = "CAPPED"
    reason = "round limit"
    key = None
    last = started - 30

    def progress(event, row):
        nonlocal last
        if event == "pulse" and process_time() - last < 30:
            return
        last = process_time()
        report(event=event, cpu_s=last - started, rounds=rounds.copy(),
               released=releases.copy(), current=row.copy())

    for number in range(1, ROUND_LIMIT + 1):
        round_start = process_time()
        row = dict(round=number, assumed=sorted(held), native_before=sorted(set(range(packet["a"])) - held),
                   released=[], main={})
        progress("round_start", row)
        key = decide(packet, menus, sorted(held), cap, deadline, bridge,
                     row["main"], lambda: progress("pulse", row))
        status = row["main"]["status"]
        row["status"] = status
        if status == "UNSAT":
            raw = row["main"]["raw_core"]
            core = raw.copy()
            row.update(raw_core=raw, raw_core_size=len(raw), core=core, core_size=len(core))
            progress("core", row)
            if pilot_free is None:
                shrink_start = process_time()
                shrink_cap = min(cap, shrink_start + SHRINK_CPU)
                checks = []
                for i, x in enumerate(raw):
                    if x not in core:
                        continue
                    now = process_time()
                    if now >= shrink_cap or awake() >= deadline:
                        break
                    trial = [other for other in core if other != x]
                    slot = now + (shrink_cap - now) / (len(raw) - i)
                    details = {}
                    decide(packet, menus, trial, slot, deadline, bridge, details)
                    verdict = details["status"]
                    checks.append(dict(row=x, result=verdict, cpu_s=details["cpu_s"],
                                       conflicts=details["conflicts"]))
                    if verdict == "UNSAT":
                        core = details["raw_core"]
                        checks[-1]["proof_core"] = core
                widened = sorted(core, key=lambda x: (rank[x], x))[:ROUND_WIDTH]
                row.update(core=core, core_size=len(core), released=widened, deletion=checks,
                           shrink_cpu_s=process_time() - shrink_start)
                releases.extend(widened)
                held.difference_update(widened)
        row.update(cpu_s=process_time() - round_start,
                   conflicts=row["main"]["conflicts"] + sum(check["conflicts"] for check in row.get("deletion", [])))
        rounds.append(row)
        progress("round_done", {})
        if status != "UNSAT" or pilot_free is not None or not row["core"]:
            reason = row["main"].get("reason")
            break
    else:
        status = "CAPPED"
    if status == "UNSAT" and not rounds[-1]["core"]:
        status = "PROVED_KEYLESS"
    outcome = dict(status=status, reason=reason, rounds=rounds, released=releases,
                   supplied_distinct_pairs=rank, cpu_s=process_time() - started)
    if key is not None:
        outcome["key"] = key
    return outcome


def command(packet, menu, mask, mode, output, deadline, budget, library):
    out = Path(output)
    environment(out.parent.parent / "tmp")

    def report(**row):
        current = row["current"] or row["rounds"][-1]
        print(utc(), row["event"], round(row["cpu_s"], 3), "CPU s", "round", current["round"],
              current["main"].get("status"), current["main"].get("conflicts"),
              current.get("core"), current["released"], flush=True)
        write(out.with_suffix(".progress.json"), row)

    free = None if mode == "run" else [int(x) for x in mode.split(",") if x]
    result = run(read(packet), read(menu), read(mask)["mask"], float(budget), float(deadline),
                 Path(library), pilot_free=free, report=report)
    write(out, result)


if __name__ == "__main__":
    command(*sys.argv[1:])
