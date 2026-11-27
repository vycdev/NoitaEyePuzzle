"""Step 1910 W4 puzzle search with symbolic rows and the 1896 deck replay."""
from collections import defaultdict
from itertools import permutations
from math import comb
from pathlib import Path
import sys
from time import process_time

from pysat.solvers import Cadical195

from ft1578_runtime import awake, environment, read, utc, write
from jm1896_solver import (Capped, CONFLICT_BATCH, EXTENSION, FrameSAT, PREFIX_SWEEPS, TIERS,
                           filtered, initial_prefixes, inspect_candidate, positions,
                           prefix_intervals, project, routing)
from wr1784_rule import bans, row_legal

# Patterns on at most four anonymous support slots, independent of deck size.
PATTERNS = tuple(p for k in (0, 2, 3, 4) for p in permutations(range(k))
                 if all(i != j for i, j in enumerate(p)))
DERANGEMENTS = (1, 0, 1, 2, 9)


class Routes:
    """A relaxation of the legal source masks for each destination in one W4 row."""

    def __init__(self, n, forbidden, pin):
        self.n = n
        self.incoming = [(1 << n) - 1] * n if pin is None else [1 << s for s in pin]
        for d, s in forbidden:
            self.incoming[d] &= ~(1 << s)
        self.requirements = set()

    def before_rotation(self):
        reverse = [((mask << 1) | (mask >> (self.n - 1))) & ((1 << self.n) - 1)
                   for mask in self.incoming]
        forward = [0] * self.n
        for d, sources in enumerate(reverse):
            for s in positions(sources):
                forward[s] |= 1 << d
        return forward, reverse

    def observe(self, left, right):
        # Both masks are in post-advance coordinates.
        if left.bit_count() == 1:
            for d in positions(((1 << self.n) - 1) ^ right):
                self.incoming[d] &= ~left
        if right.bit_count() == 1:
            self.incoming[right.bit_length() - 1] &= left
        if not left & right:
            self.requirements.update((left, right))

    def support(self):
        sources, targets = 0, 0
        required = []
        for d, incoming in enumerate(self.incoming):
            diagonal = 1 << d
            if not incoming & diagonal:
                required.append(d)
            off = incoming & ~diagonal
            if off:
                sources |= off
                targets |= diagonal
        return list(positions(sources & targets)), required

    def counts(self):
        sites, required = self.support()
        optional = len(sites) - len(required)
        upper = 0
        if set(required) <= set(sites):
            upper = sum(comb(optional, size - len(required)) * DERANGEMENTS[size]
                        for size in range(len(required), min(4, len(sites)) + 1))
        return dict(allowed_sites=len(sites), forced_sites=required, move_upper_bound=upper,
                    destination_source_arcs=sum(mask.bit_count() for mask in self.incoming),
                    necessary_support_sets=len(self.requirements))


def inputs(packet, domains, widened):
    identity = list(range(packet["n"]))
    fixed = dict(packet["moves"])
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    placeholders = []
    native = {}
    for x, rows in enumerate(domains):
        if x not in widened:
            placeholders.append(rows)
            continue
        pin = fixed.get(x, identity if x == 0 else None)
        if pin is not None and not row_legal(pin, x, packet["sites"], packet["n"], observed[x]):
            return None, {}
        forbidden = [(packet["sites"][y], (packet["sites"][x] - 1) % packet["n"]) for y in observed[x]]
        native[x] = Routes(packet["n"], forbidden, pin)
        placeholders.append([])
    return filtered(packet, placeholders), native


def propagate(packet, choices, native, guard, sweeps):
    """Use the 1896 glyph intervals, allowing every surviving native routing arc."""
    n = packet["n"]
    reset = [(1 << n) - 1] * n
    for slot, glyph in packet["names"]:
        reset[glyph] &= 1 << slot
    history = []
    intervals = list(prefix_intervals(packet))
    for _ in range(sweeps):
        guard()
        before = (tuple(map(len, choices)), tuple(reset), tuple(tuple(r.incoming) for r in native.values()))
        singleton = [mask for mask in reset if mask.bit_count() == 1]
        if len(singleton) != len(set(singleton)) or 0 in reset:
            return None, reset, history
        pinned = sum(singleton)
        reset = [mask if mask.bit_count() == 1 else mask & ~pinned for mask in reset]
        options, outgoing, incoming = routing(choices, n)
        for x, routes in native.items():
            outgoing[x], incoming[x] = routes.before_rotation()
        allowed = [(1 << len(rows)) - 1 for rows in choices]
        for j, (glyph, start, finish, letters) in enumerate(intervals):
            if j % 32 == 0:
                guard()
            suffix = [1 << finish]
            for x in reversed(letters):
                suffix.append(project(suffix[-1], incoming[x]))
            left = ((1 << start) if glyph is None else reset[glyph]) & suffix[-1]
            if not left:
                return None, reset, history
            if glyph is not None:
                reset[glyph] = left
            for x, right in zip(letters, reversed(suffix[:-1]), strict=True):
                rotated = (left >> 1) | ((left & 1) << (n - 1))
                if x in native:
                    native[x].observe(rotated, right)
                elif allowed[x].bit_count() > 1:
                    common = rotated & right
                    if common.bit_count() <= 4:
                        keep = 0
                        for r in positions(allowed[x]):
                            moved, edges = options[x][r]
                            if common & ~moved or any(right & d and rotated & s for d, s in edges):
                                keep |= 1 << r
                        allowed[x] = keep
                        if not keep:
                            return None, reset, history
                left = project(left, outgoing[x]) & right
        choices = [[rows[i] for i in positions(mask)] for rows, mask in zip(choices, allowed, strict=True)]
        after = (tuple(map(len, choices)), tuple(reset), tuple(tuple(r.incoming) for r in native.values()))
        history.append(dict(menu_sizes=list(after[0]), reset_slots_named=sum(x.bit_count() == 1 for x in reset),
                            native={x: routes.counts() for x, routes in native.items()}))
        if after == before:
            break
    return choices, reset, history


class SupportSAT(FrameSAT):
    """Each native row has sorted support slots and a derangement of occupied slots."""

    def __init__(self, solver, packet, choices, reset, native):
        identity = list(range(packet["n"]))
        super().__init__(solver, packet, [rows or [identity] for rows in choices], reset)
        self.native = {x: self.install(routes) for x, routes in native.items()}

    def install(self, routes):
        sites, required = routes.support()
        patterns = [(pattern, self.fresh()) for pattern in PATTERNS
                    if len(required) <= len(pattern) <= len(sites)]
        self.one([use for _, use in patterns])
        active = [self.either([use for p, use in patterns if len(p) > k]) for k in range(4)]
        slots = [{site: self.fresh() for site in sites} for _ in active]
        for k, slot in enumerate(slots):
            self.one([-active[k], *slot.values()])
            if k:
                smaller = -self.truth
                for site in sites:
                    self.add([-slot[site], smaller])
                    smaller = self.either([smaller, slots[k - 1][site]])
        for site in required:
            self.add([slot[site] for slot in slots if site in slot])
        for required_set in sorted(routes.requirements):
            self.add([slot[site] for slot in slots for site in positions(required_set) if site in slot])
        connections = defaultdict(list)
        for pattern, use in patterns:
            for d, s in enumerate(pattern):
                connections[d, s].append(use)
        edges = [(d, s, self.either(uses)) for (d, s), uses in sorted(connections.items())]
        for d, s, use in edges:
            for dest in sites:
                allowed = routes.incoming[dest]
                if sum(bool(allowed & (1 << p)) for p in sites) < len(sites):
                    self.add([-use, -slots[d][dest],
                              *(slots[s][p] for p in sites if allowed & (1 << p))])
        return slots, patterns, edges

    def both(self, a, b):
        if b == self.truth:
            return a
        use = self.fresh()
        self.add([-use, a])
        self.add([-use, b])
        self.add([use, -a, -b])
        return use

    def advance(self, frame, t, selector, letter):
        if letter is not None and letter not in self.native:
            return super().advance(frame, t, selector, letter)
        groups = defaultdict(lambda: defaultdict(list))
        offset = t + 1
        letters = range(self.packet["a"]) if letter is None else (letter,)
        for x in letters:
            choose = self.truth if selector is None else selector[x]
            if x not in self.native:
                for d, s, arc in self.arcs[x]:
                    groups[(d + offset) % self.n][frame[(s + offset) % self.n]].append(
                        self.both(arc, choose) if arc != self.truth else choose)
                continue
            slots, _, edges = self.native[x]
            live = set(d for d, _, _ in edges)
            gathered = {k: self.vector() for k in sorted(live)}
            scattered = {k: self.vector() for k in sorted(live)}
            for k, data in gathered.items():
                for s, at in slots[k].items():
                    self.equal_if(data, frame[(s + offset) % self.n], [-at])
                for d, at in slots[k].items():
                    groups[(d + offset) % self.n][scattered[k]].append(self.both(at, choose))
            for d, s, use in edges:
                self.equal_if(scattered[d], gathered[s], [-use])
        next_frame = frame.copy()
        for idx, sources in groups.items():
            unconditional = next((source for source, uses in sources.items() if self.truth in uses), None)
            if unconditional is not None:
                next_frame[idx] = unconditional
                continue
            output = self.vector()
            no_change = []
            for source, uses in sources.items():
                use = self.either(uses)
                self.equal_if(output, source, [-use])
                no_change.append(use)
            self.equal_if(output, frame[idx], no_change)
            next_frame[idx] = output
        return next_frame

    def candidate(self):
        reset, rows = super().candidate()
        positive = {var for var in self.solver.get_model() if var > 0}
        for x, (slots, patterns, _) in self.native.items():
            pattern = next(p for p, use in patterns if use in positive)
            support = [next(pos for pos, at in slot.items() if at in positive)
                       for slot in slots[:len(pattern)]]
            row = list(range(self.n))
            for d, s in enumerate(pattern):
                row[support[d]] = support[s]
            rows[x] = row
        return reset, rows

    def key_block(self, q, rows):
        """Block one decoded reset and schedule, excluding auxiliary assignments."""
        clause = [-next(lit for g, lit in self.reset_selectors[s] if g == glyph)
                  for s, glyph in enumerate(q)]
        for x, (row, domain, selectors) in enumerate(zip(rows, self.domains, self.row_selectors, strict=True)):
            if x not in self.native:
                clause.append(-selectors[domain.index(row)])
                continue
            slots, patterns, _ = self.native[x]
            support = [d for d, s in enumerate(row) if d != s]
            pattern = tuple(support.index(row[d]) for d in support)
            clause.append(-next(use for p, use in patterns if p == pattern))
            clause.extend(-slots[k][d] for k, d in enumerate(support))
        return clause


def solve(packet, domains, widened, report=lambda **_fields: None, guard=lambda: None,
          sweeps=PREFIX_SWEEPS, collect=None):
    """Seek one exact replay, or prove there is no key in the declared arm."""
    widened = set(widened)
    choices, native = inputs(packet, domains, widened)
    base = dict(sat_calls=0, conflicts=0, vars=0, native={x: row.counts() for x, row in native.items()})
    if choices is None or any(not rows for x, rows in enumerate(choices) if x not in widened):
        return base | dict(status="PROVED_KEYLESS", reason="empty legal row domain")
    choices, reset, history = propagate(packet, choices, native, guard, sweeps)
    base["propagation"] = history
    base["native"] = {x: row.counts() for x, row in native.items()}
    if choices is None or any(not item["move_upper_bound"] for item in base["native"].values()):
        return base | dict(status="PROVED_KEYLESS", reason="incompatible known-prefix glyph routes")
    report(status="BUILDING", **base)
    with Cadical195(use_timer=True) as solver:
        circuit = SupportSAT(solver, packet, choices, reset, native)
        for m, length in enumerate(initial_prefixes(packet)):
            guard()
            circuit.extend(m, length)
        attempts = 0
        while True:
            guard()
            progress = dict(vars=circuit.top, clauses=circuit.clauses, lengths=circuit.lengths.copy(),
                            candidates=attempts, sat_cpu_seconds=solver.time_accum(), **solver.accum_stats())
            report(**(base | progress | dict(status="SEARCHING")))
            solver.conf_budget(CONFLICT_BATCH)
            status = solver.solve_limited()
            base["sat_calls"] += 1
            if status is None:
                continue
            progress.update(solver.accum_stats(), sat_cpu_seconds=solver.time_accum())
            if status is False:
                reason = "SAT refutation" if collect is None else "all legal keys enumerated"
                return base | progress | dict(status="PROVED_KEYLESS", reason=reason)
            attempts += 1
            q, rows = circuit.candidate()
            text, failed = inspect_candidate(packet, q, rows)
            if all(i is None for i in failed):
                key = dict(q=q, T=rows, plaintext=text)
                if collect is None:
                    return base | progress | dict(status="LEGAL_KEY", candidates=attempts, key=key)
                collect.add((tuple(q), tuple(map(tuple, rows))))
                circuit.add(circuit.key_block(q, rows))
                continue
            for m, i in enumerate(failed):
                if i is not None:
                    assert i >= circuit.lengths[m], (m, i, circuit.lengths[m])
                    guard()
                    circuit.extend(m, min(len(packet["crib"][m]), i + EXTENSION))


def command(packet_path, menu_path, width, output, deadline, limit):
    out = Path(output)
    environment(out.parent.parent / "tmp")
    started = process_time()
    progress = out.with_suffix(".progress.json")
    packet, menu = read(packet_path), read(menu_path)
    domains = menu["domains"]
    widened = menu["ranking"][:int(width)]
    last_update = started - 120
    latest = {}
    partial = []
    tier_width = None

    def guard():
        if process_time() - started >= limit or awake() >= deadline:
            raise Capped

    def report(**fields):
        nonlocal last_update, latest
        latest = fields
        now = process_time()
        if now - last_update >= 30 or fields["status"] != "SEARCHING":
            last_update = now
            pulse = {k: fields.get(k) for k in ("status", "vars", "clauses", "sat_calls", "conflicts", "native")}
            sat = fields.get("sat_cpu_seconds", 0)
            pulse["conflicts_per_sat_cpu_s"] = round(fields.get("conflicts", 0) / sat, 3) if sat else None
            record = fields | pulse | dict(cpu_seconds=now - started, utc=utc(),
                                          partial=partial, rank_width=tier_width)
            write(progress, record)
            print(record["utc"], "CPU", round(now - started, 2), "tier", tier_width, pulse, flush=True)

    try:
        outcome = None
        max_width = max(len(rows) for x, rows in enumerate(domains) if x not in widened)
        for tier_width, seconds in TIERS:
            if tier_width >= max_width:
                break
            tier_start = process_time()
            latest = {}

            def tier_guard():
                guard()
                if process_time() - tier_start >= seconds:
                    raise Capped

            try:
                outcome = solve(packet, [r[:tier_width] for r in domains], widened, report, tier_guard)
            except Capped:
                guard()
                outcome = latest | dict(status="CAPPED")
            partial.append({k: outcome.get(k) for k in ("status", "vars", "sat_calls", "conflicts")}
                           | dict(rank_width=tier_width, cpu_seconds=process_time() - tier_start))
            if outcome["status"] == "LEGAL_KEY":
                break
        if outcome is None or outcome["status"] != "LEGAL_KEY":
            tier_width = None
            latest = {}
            outcome = solve(packet, domains, widened, report, guard)
    except Capped:
        outcome = latest | dict(status="CAPPED", reason="solver resource limit")
    write(out, outcome | dict(solver_cpu_seconds=process_time() - started,
                              widened=widened, partial=partial, rank_width=tier_width))


if __name__ == "__main__":
    command(*sys.argv[1:5], float(sys.argv[5]), float(sys.argv[6]))
