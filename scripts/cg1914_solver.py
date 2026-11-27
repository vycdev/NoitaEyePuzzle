"""Failed-assumption widening for the synthetic W4 card puzzle."""
from collections import defaultdict
from contextlib import contextmanager
import ctypes
from pathlib import Path
from time import process_time

import pysolvers
from pysat.solvers import Cadical195

from ft1578_runtime import awake, environment, read, utc, write
from jm1896_solver import Capped, EXTENSION, PREFIX_SWEEPS, initial_prefixes, inspect_candidate
from wr1910_solver import SupportSAT, inputs, propagate
from wr1784_rule import bans, row_legal

SHRINK_CPU = 60
ROUND_LIMIT = 28  # Up to 27 releases of at least one row, then the unrestricted decision.
ROUND_WIDTH = 4
BATCH = 500
PILOT_CPU = 120


@contextmanager
def deadline_timer(solver, bridge):
    """Set a solver-local clock without starting a watchdog thread."""
    pointer = ctypes.c_void_p
    library = ctypes.CDLL(pysolvers.__file__)
    connect = getattr(library, "_ZN10CaDiCaL1956Solver18connect_terminatorEPNS_10TerminatorE")
    disconnect = getattr(library, "_ZN10CaDiCaL1956Solver21disconnect_terminatorEv")
    connect.argtypes, connect.restype = [pointer, pointer], None
    disconnect.argtypes, disconnect.restype = [pointer], None
    capsule = ctypes.pythonapi.PyCapsule_GetPointer
    capsule.argtypes, capsule.restype = [ctypes.py_object, ctypes.c_char_p], pointer
    native = capsule(solver.cadical, None)
    clock = ctypes.CDLL(str(bridge))
    make, delete, reset = clock.cg1914_new_timer, clock.cg1914_delete_timer, clock.cg1914_set_timer
    make.argtypes, make.restype = [], pointer
    delete.argtypes, delete.restype = [pointer], None
    reset.argtypes, reset.restype = [pointer, ctypes.c_double, ctypes.c_double], None
    timer = make()
    connect(native, timer)
    try:
        yield lambda cpu, wall: reset(timer, cpu, wall)
    finally:
        disconnect(native)
        delete(timer)


class CoreSAT(SupportSAT):
    """Every move is native. A positive assumption additionally enables list membership."""

    def __init__(self, solver, packet, menus, reset, native):
        super().__init__(solver, packet, [[] for _ in menus], reset, native)
        self.assumptions = [self.fresh() for _ in menus]
        self.menu_options = []
        self.coordinates = {}
        for x, (selector, menu) in enumerate(zip(self.assumptions, menus, strict=True)):
            slots, patterns, _ = self.native[x]
            pattern_vars = dict(patterns)
            options = []
            for row in menu:
                support = [d for d, s in enumerate(row) if d != s]
                pattern = tuple(support.index(row[d]) for d in support)
                if pattern not in pattern_vars or any(d not in slots[k] for k, d in enumerate(support)):
                    options.append(-self.truth)
                    continue
                use = self.fresh()
                self.add([-use, selector])
                self.add([-use, pattern_vars[pattern]])
                for k, d in enumerate(support):
                    self.add([-use, slots[k][d]])
                options.append(use)
            self.add([-selector, *(use for use in options if use != -self.truth)])
            self.menu_options.append(options)
        # Share the binary support coordinates across all hidden reads.
        for x, (slots, _, edges) in self.native.items():
            if not edges:
                continue
            self.coordinates[x] = [(self.vector(), self.either(list(slot.values()))) for slot in slots]
            for slot, (location, _) in zip(slots, self.coordinates[x], strict=True):
                for site, at in slot.items():
                    self.bind(location, site, at)
        self.contexts = set()

    def advance(self, frame, t, selector, letter):
        if letter is not None:
            return super().advance(frame, t, selector, letter)
        # Dispatch the four selected locations before routing card values. The
        # number of deck-wide card-value muxes at a hidden read stays constant.
        sites = range(self.n)
        locations = [self.vector() for _ in range(4)]
        active_terms = [[] for _ in locations]
        edge_terms = defaultdict(list)
        for x, coordinates in self.coordinates.items():
            choose = selector[x]
            for k, (location, active) in enumerate(coordinates):
                self.equal_if(locations[k], location, [-choose])
                active_terms[k].append(self.both(active, choose))
            for d, s, edge in self.native[x][2]:
                edge_terms[d, s].append(self.both(edge, choose))
        incoming = [defaultdict(list) for _ in sites]
        gathered = [self.vector() for _ in locations]
        scattered = [self.vector() for _ in locations]
        offset = t + 1
        for k, (location, terms) in enumerate(zip(locations, active_terms, strict=True)):
            active = self.either(terms)
            for site in sites:
                at = self.fresh()
                bits = [v if site & (1 << b) else -v for b, v in enumerate(location)]
                self.add([-at, active])
                self.bind(location, site, at)
                self.add([at, -active, *(-v for v in bits)])
                pos = (site + offset) % self.n
                self.equal_if(gathered[k], frame[pos], [-at])
                incoming[pos][scattered[k]].append(at)
        for (d, s), terms in sorted(edge_terms.items()):
            self.equal_if(scattered[d], gathered[s], [-self.either(terms)])
        next_frame = []
        for coord, sources in enumerate(incoming):
            dest = self.vector()
            covered = []
            for source, terms in sources.items():
                at = self.either(terms)
                covered.append(at)
                self.equal_if(dest, source, [-at])
            self.equal_if(dest, frame[coord], covered)
            next_frame.append(dest)
        return next_frame

    def strengthen(self, packet, menus, held, guard):
        """Install sound implications from the 1910 prefix pass, guarded by its full context."""
        held = frozenset(held)
        if held in self.contexts:
            return
        unless = [-self.assumptions[x] for x in sorted(held)]
        free = set(range(packet["a"])) - held
        choices, native = inputs(packet, [[] for _ in menus], free)
        self.contexts.add(held)
        if choices is None or any(not menus[x] for x in held):
            self.add(unless)
            return
        try:
            choices, reset, _ = propagate(packet, [menus[x] if x in held else [] for x in range(len(menus))],
                                          native, guard, PREFIX_SWEEPS)
        except Capped:
            self.contexts.remove(held)
            raise
        if choices is None or any(not row.counts()["move_upper_bound"] for row in native.values()):
            self.add(unless)
            return
        for site, glyphs in enumerate(self.reset_selectors):
            for glyph, lit in glyphs:
                if not ((reset[glyph] >> site) & 1):
                    self.add([*unless, -lit])
        for x in sorted(held):
            valid = {tuple(row) for row in choices[x]}
            for row, var in zip(menus[x], self.menu_options[x], strict=True):
                if var != -self.truth and tuple(row) not in valid:
                    self.add([*unless, -var])
        for x, routes in native.items():
            slots, patterns, edges = self.native[x]
            sites, required = routes.support()
            sites = set(sites)
            for pattern, var in patterns:
                if not len(required) <= len(pattern) <= len(sites):
                    self.add([*unless, -var])
            for slot in slots:
                for site in slot.keys() - sites:
                    self.add([*unless, -slot[site]])
            for site in required:
                self.add([*unless, *(slot[site] for slot in slots if site in slot)])
            for group in sorted(routes.requirements):
                self.add([*unless, *(v for slot in slots for site, v in slot.items() if group & (1 << site))])
            for d, s, edge in edges:
                for dest, at in slots[d].items():
                    if dest in sites:
                        sources = [v for src, v in slots[s].items() if routes.incoming[dest] & (1 << src)]
                        if len(sources) < len(slots[s]):
                            self.add([*unless, -edge, -at, *sources])


def distinct_pairs(packet, mask):
    counts = [set() for _ in range(packet["a"])]
    for crib, cipher, codes in zip(packet["crib"], packet["ciphertext"], mask, strict=True):
        for i in range(len(crib) - 1):
            if codes[i] == codes[i + 1] == 1 and cipher[i] != cipher[i + 1]:
                counts[crib[i]].add((cipher[i], cipher[i + 1]))
    return list(map(len, counts))


def solve(packet, domains, mask, budget, deadline, bridge, report=lambda **_: None, pilot=False):
    start = process_time()
    cap = start + budget
    rounds = []
    released = []
    current = {}
    ranking = distinct_pairs(packet, mask)
    active = list(range(packet["a"]))
    sat_calls = candidates = 0
    pilot_end = start + min(PILOT_CPU, budget)
    pilot_logged = not pilot
    phase = "build"
    round_start = start
    previous_conflicts = 0
    last_pulse = start

    def snap():
        build = dict(vars=circuit.top, clauses=circuit.clauses, lengths=circuit.lengths.copy()) if circuit else {}
        return dict(**build,
                    sat_cpu_s=round(solver.time_accum(), 6), sat_calls=sat_calls, candidates=candidates,
                    **solver.accum_stats())

    def progress(event, **fields):
        cpu_s = process_time() - start
        report(event=event, phase=phase, cpu_s=round(cpu_s, 6), released=released.copy(),
               rounds=rounds.copy(), current=current.copy(), supplied_distinct_pairs=ranking,
               conflicts_per_cpu_s=round(solver.accum_stats()["conflicts"] / max(cpu_s, .01), 4),
               **fields)

    def guard(local_cap=cap):
        nonlocal pilot_logged, last_pulse
        now = process_time()
        if not pilot_logged and now >= pilot_end:
            pilot_logged = True
            progress("pilot", status="RUNNING", pilot_finished_round=False, **snap())
        if now - last_pulse >= 30:
            last_pulse = now
            progress("pulse", status="RUNNING", **snap())
        if now >= min(local_cap, cap) or awake() >= deadline:
            raise Capped

    def search(held, local_cap):
        nonlocal sat_calls, candidates
        assumptions = [circuit.assumptions[x] for x in held]
        inverse = dict(zip(assumptions, held, strict=True))
        timer_cap = min(local_cap, pilot_end) if not pilot_logged else local_cap
        set_deadline(timer_cap, deadline)
        while True:
            guard(local_cap)
            if pilot_logged and timer_cap != local_cap:
                timer_cap = local_cap
                set_deadline(timer_cap, deadline)
            solver.conf_budget(BATCH)
            status = solver.solve_limited(assumptions=assumptions)
            sat_calls += 1
            if status is None:
                continue
            if not status:
                failed = solver.get_core() or []
                if len(set(failed)) != len(failed) or not set(failed) <= set(assumptions):
                    raise RuntimeError("Invalid CaDiCaL failed assumptions")
                return status, sorted(inverse[lit] for lit in failed)
            candidates += 1
            q, rows = circuit.candidate()
            text, failed = inspect_candidate(packet, q, rows)
            if all(i is None for i in failed):
                if any(rows[x] not in menus[x] for x in held):
                    raise RuntimeError("A held row escaped its list")
                if any(not row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
                       for x, row in enumerate(rows)):
                    raise RuntimeError("A native row violated the W4 rule")
                return status, dict(q=q, T=rows, plaintext=text)
            for m, col in enumerate(failed):
                if col is not None:
                    if col < circuit.lengths[m]:
                        raise RuntimeError("SAT candidate disagrees with an encoded prefix")
                    guard(local_cap)
                    circuit.extend(m, min(len(packet["crib"][m]), col + EXTENSION))

    known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
    menus, _ = inputs(packet, domains, set())
    free_choices, native = inputs(packet, domains, set(active))
    with Cadical195(use_timer=True) as solver, deadline_timer(solver, bridge) as set_deadline:
        circuit = None
        try:
            if free_choices is None:
                return dict(status="PROVED_KEYLESS", rounds=[], released=[], cpu_s=process_time() - start,
                            reason="hard W4 row pin violates the observed glyph pairs")
            _, reset, _ = propagate(packet, free_choices, native, guard, PREFIX_SWEEPS)
            circuit = CoreSAT(solver, packet, menus, reset, native)
            progress("build", status="BUILDING", native_support=[x.counts() for x in native.values()], **snap())
            # Install the known prefixes once. Further reads are installed only after a replay failure,
            # and those clauses are valid for all possible subsets of held rows.
            for m, length in enumerate(initial_prefixes(packet)):
                for end in range(EXTENSION, length + EXTENSION, EXTENSION):
                    guard()
                    circuit.extend(m, min(end, length))
            for number in range(1, ROUND_LIMIT + 1):
                round_start = process_time()
                previous_conflicts = solver.accum_stats()["conflicts"]
                current = dict(round=number, assumed=active.copy(), conflicts_before=previous_conflicts,
                               start_cpu_s=round(round_start - start, 6))
                phase = "search"
                progress("round_start", status="SEARCHING", **snap())
                guard()
                circuit.strengthen(packet, menus, active, guard)
                sat, value = search(active, cap)
                if sat:
                    current.update(status="LEGAL_KEY", core=None, released=[])
                else:
                    core = value
                    current.update(status="UNSAT", raw_core=core.copy(), raw_core_size=len(core))
                    phase = "shrink"
                    progress("core", status="UNSAT", **snap())
                    shrink_start = process_time()
                    shrink_cap = min(cap, shrink_start + SHRINK_CPU)
                    checks = []
                    targets = core.copy()
                    for i, x in enumerate(targets):
                        trial = [row for row in core if row != x]
                        now = process_time()
                        if now >= shrink_cap or awake() >= deadline:
                            break
                        slot = now + (shrink_cap - now) / (len(targets) - i)
                        try:
                            circuit.strengthen(packet, menus, trial, lambda: guard(slot))
                            satisfiable, _ = search(trial, slot)
                        except Capped:
                            checks.append(dict(row=x, result="CAPPED"))
                            continue
                        checks.append(dict(row=x, result="SAT" if satisfiable else "UNSAT"))
                        if not satisfiable:
                            core = trial
                    widened = sorted(core, key=lambda x: (ranking[x], x))[:ROUND_WIDTH]
                    current.update(core=core, core_size=len(core), released=widened, deletion=checks,
                                   shrink_cpu_s=round(process_time() - shrink_start, 6))
                    released.extend(widened)
                    active = [x for x in active if x not in widened]
                stats = snap()
                current.update(cpu_s=round(process_time() - round_start, 6),
                               conflicts=stats["conflicts"] - previous_conflicts,
                               total_conflicts=stats["conflicts"], lengths=stats["lengths"])
                rounds.append(current)
                progress("round_done", status=current["status"], **stats)
                if not pilot_logged:
                    pilot_logged = True
                    progress("pilot", status=current["status"], pilot_finished_round=True, **stats)
                current = {}
                if sat or not core:
                    status = "LEGAL_KEY" if sat else "PROVED_KEYLESS"
                    return dict(status=status, rounds=rounds, released=released,
                                supplied_distinct_pairs=ranking, cpu_s=process_time() - start, **stats,
                                **({"key": value} if sat else {}))
                # Permanently released selectors only constrained their own menus.
                for x in widened:
                    circuit.add([-circuit.assumptions[x]])
            reason = "round limit"
        except Capped:
            reason = "solver CPU budget" if process_time() >= cap else "awake deadline"
        if current:
            stats = snap() if circuit is not None else solver.accum_stats()
            current.update(status="CAPPED", cpu_s=round(process_time() - round_start, 6),
                           conflicts=stats["conflicts"] - previous_conflicts, released=[])
            rounds.append(current)
        return dict(status="CAPPED", reason=reason, phase=phase, rounds=rounds, released=released,
                    supplied_distinct_pairs=ranking, cpu_s=process_time() - start,
                    **(snap() if circuit is not None else solver.accum_stats()))


def command(packet, menu, mask, pilot, output, deadline, budget):
    out = Path(output)
    environment(out.parent.parent / "tmp")
    pulse = out.with_suffix(".progress.json")
    last = -30

    def report(**row):
        nonlocal last
        if row["event"] != "pulse" or row["cpu_s"] - last >= 30:
            last = row["cpu_s"]
            row["utc"] = utc()
            write(pulse, row)
            if row["event"] == "pilot":
                write(out.with_suffix(".pilot.json"), row)
            here = row["current"]
            print(row["utc"], row["event"], "CPU", row["cpu_s"], "round", here.get("round"),
                  "conflicts/s", row["conflicts_per_cpu_s"], "raw core", here.get("raw_core"),
                  "core", here.get("core"), "release", here.get("released"), flush=True)

    result = solve(read(packet), read(menu)["domains"], read(mask)["mask"], float(budget),
                   float(deadline), out.parent.parent / "cg1914_deadline.dylib", report,
                   pilot=pilot == "pilot")
    write(out, result)


if __name__ == "__main__":
    import sys

    command(*sys.argv[1:])
