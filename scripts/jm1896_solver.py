"""Exact W4 menu search with prefix propagation and lazy SAT frame extension."""
from collections import defaultdict
from math import prod
from pathlib import Path
import sys
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from ft1578_runtime import awake, environment, read, write
from wr1784_rule import bans, row_legal

PREFIX_SWEEPS = 8
EXTENSION = 8
CONFLICT_BATCH = 20000
TIERS = ((32, 24), (128, 60), (384, 120))


def positions(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def advances(row):
    return tuple((d, s) for d, s in enumerate(row) if d != s)


def initial_prefixes(packet):
    return [next((i for i, x in enumerate(crib) if x is None), len(crib))
            for crib in packet["crib"]]


def filtered(packet, domains):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    assert len(domains) == a and all(len(row) == len({tuple(v) for v in row}) for row in domains)
    observed = bans(packet["crib"], packet["ciphertext"], a)
    fixed = dict(packet["moves"])
    return [[row for row in choices if (x not in fixed or fixed[x] == row)
             and row_legal(row, x, sites, n, observed[x])]
            for x, choices in enumerate(domains)]


def prefix_intervals(packet):
    """Each interval routes one glyph from reset or its previous known read."""
    sites = packet["sites"]
    for m, end in enumerate(initial_prefixes(packet)):
        crib = packet["crib"][m][:end]
        prior_read = {}
        for t, (x, g) in enumerate(zip(crib, packet["ciphertext"][m])):
            at = sites[x]
            previous = prior_read.get(g)
            if previous is None:
                yield g, None, at, crib[:t]
            else:
                p, site = previous
                yield None, site, at, crib[p:t]
            prior_read[g] = (t, at)


def routing(choices, n):
    """Layer relations union the available routes, relaxing shared row choices."""
    options, forward, reverse = [], [], []
    for domain in choices:
        options.append([])
        incoming = [0] * n
        outgoing = [0] * n
        for row in domain:
            moved = advances(row)
            changes = [(1 << dest, 1 << src) for dest, src in moved]
            options[-1].append((sum(d for d, _ in changes), changes))
            for d, s in enumerate(row):
                old = (s + 1) % n
                incoming[d] |= 1 << old
                outgoing[old] |= 1 << d
        forward.append(outgoing)
        reverse.append(incoming)
    return options, forward, reverse


def project(mask, map_by_pos):
    result = 0
    for p in positions(mask):
        result |= map_by_pos[p]
    return result


def propagate_prefix(packet, choices, sweeps=PREFIX_SWEEPS, guard=lambda: None):
    """Filter only supports that no feasible reset or known-prefix route can use."""
    n = packet["n"]
    reset = [(1 << n) - 1] * n
    for s, g in packet["names"]:
        reset[g] &= 1 << s
    intervals = list(prefix_intervals(packet))
    history = []
    for _ in range(sweeps):
        guard()
        before = (tuple(map(len, choices)), tuple(reset))
        singleton = [value for value in reset if value.bit_count() == 1]
        if len(set(singleton)) < len(singleton) or 0 in reset or any(not rows for rows in choices):
            return None, reset, history
        pinned = sum(singleton)
        reset = [value if value.bit_count() == 1 else value & ~pinned for value in reset]
        opts, forward, reverse = routing(choices, n)
        allowed = [(1 << len(row)) - 1 for row in choices]
        for j, (g, start, finish, letters) in enumerate(intervals):
            if j % 32 == 0:
                guard()
            end = 1 << finish
            left = (1 << start) if g is None else reset[g]
            suffix = [end]
            for x in reversed(letters):
                suffix.append(project(suffix[-1], reverse[x]))
            left &= suffix[-1]
            if not left:
                return None, reset, history
            if g is not None:
                reset[g] = left
            for x, right in zip(letters, reversed(suffix[:-1]), strict=True):
                if allowed[x].bit_count() > 1:
                    rotated = (left >> 1) | ((left & 1) << (n - 1))
                    common = rotated & right
                    if common.bit_count() <= 4:
                        keep = 0
                        for r in positions(allowed[x]):
                            moved, edges = opts[x][r]
                            if common & ~moved or any(right & d and rotated & s for d, s in edges):
                                keep |= 1 << r
                        allowed[x] = keep
                        if not keep:
                            return None, reset, history
                left = project(left, forward[x]) & right
        choices = [[rows[i] for i in positions(mask)] for rows, mask in zip(choices, allowed, strict=True)]
        after = (tuple(map(len, choices)), tuple(reset))
        history.append(dict(sizes=list(after[0]), product=prod(after[0]),
                            reset_slot_counts=[value.bit_count() for value in reset]))
        if after == before:
            break
    return choices, reset, history


class FrameSAT:
    """Sparse deck frames in co-rotating coordinates, sharing each reset and row choice."""

    def __init__(self, solver, packet, domains, reset):
        self.solver = solver
        self.packet = packet
        self.domains = domains
        self.n = packet["n"]
        self.bits = (self.n - 1).bit_length()
        self.top = 0
        self.clauses = 0
        self.truth = self.fresh()
        self.add([self.truth])
        self.q = [self.vector() for _ in range(self.n)]
        by_glyph = [[] for _ in range(self.n)]
        self.reset_selectors = []
        for site, vec in enumerate(self.q):
            choices = []
            for glyph, allowed in enumerate(reset):
                if allowed & (1 << site):
                    choice = self.fresh()
                    self.bind(vec, glyph, choice)
                    choices.append((glyph, choice))
                    by_glyph[glyph].append(choice)
            self.one([choice for _, choice in choices])
            self.reset_selectors.append(choices)
        for choices in by_glyph:
            self.one(choices)
        self.row_selectors = []
        for rows in domains:
            selectors = [self.truth] if len(rows) == 1 else [self.fresh() for _ in rows]
            if len(rows) != 1:
                self.one(selectors)
            self.row_selectors.append(selectors)
        self.arcs = []
        for rows, selectors in zip(domains, self.row_selectors, strict=True):
            groups = defaultdict(list)
            for row, selector in zip(rows, selectors, strict=True):
                for edge in advances(row):
                    groups[edge].append(selector)
            self.arcs.append([(dest, src, self.truth if len(uses) == len(rows) else self.either(uses))
                              for (dest, src), uses in groups.items()])
        self.frames = [self.q] * len(packet["crib"])
        self.lengths = [0] * len(self.frames)
        self.previous = [None] * len(self.frames)

    def fresh(self):
        self.top += 1
        return self.top

    def vector(self):
        return tuple(self.fresh() for _ in range(self.bits))

    def add(self, clause):
        self.solver.add_clause(clause)
        self.clauses += 1

    def one(self, selectors):
        self.add(selectors)
        if len(selectors) > 1:
            cnf = CardEnc.atmost(selectors, top_id=self.top, encoding=EncType.seqcounter)
            self.top = cnf.nv
            for clause in cnf.clauses:
                self.add(clause)

    def bind(self, vec, glyph, cond):
        for b, var in enumerate(vec):
            value = var if glyph & (1 << b) else -var
            self.add([value] if cond == self.truth else [-cond, value])

    def equal_if(self, output, source, unless):
        for o, s in zip(output, source, strict=True):
            self.add([*unless, -o, s])
            self.add([*unless, o, -s])

    def either(self, selectors):
        if len(selectors) == 1:
            return selectors[0]
        use = self.fresh()
        self.add([-use, *selectors])
        for lit in selectors:
            self.add([-lit, use])
        return use

    def advance(self, frame, t, selector, letter):
        """Change only the co-rotating coordinates touched by at least one option."""
        groups = defaultdict(lambda: defaultdict(list))
        letters = range(self.packet["a"]) if letter is None else (letter,)
        for x in letters:
            for dest, src, use_arc in self.arcs[x]:
                if selector is None:
                    use = use_arc
                elif use_arc == self.truth:
                    use = selector[x]
                else:
                    use = self.fresh()
                    self.add([-use, selector[x]])
                    self.add([-use, use_arc])
                    self.add([use, -selector[x], -use_arc])
                idx = (dest + t + 1) % self.n
                groups[idx][(src + t + 1) % self.n].append(use)
        next_frame = frame.copy()
        for idx, sources in groups.items():
            unconditional = next((src for src, uses in sources.items() if self.truth in uses), None)
            if unconditional is not None:
                next_frame[idx] = frame[unconditional]
                continue
            output = self.vector()
            no_change = []
            for src, uses in sources.items():
                use = self.either(uses)
                self.equal_if(output, frame[src], [-use])
                no_change.append(use)
            self.equal_if(output, frame[idx], no_change)
            next_frame[idx] = output
        return next_frame

    def extend(self, m, length):
        sites = self.packet["sites"]
        crib, cipher = self.packet["crib"][m], self.packet["ciphertext"][m]
        while self.lengths[m] < length:
            t = self.lengths[m]
            known = crib[t]
            frame = self.frames[m]
            if t:
                selector, previous_letter = self.previous[m]
                frame = self.advance(frame, t - 1, selector, previous_letter)
            if known is None:
                selector = [self.fresh() for _ in sites]
                self.one(selector)
                for x, use in enumerate(selector):
                    self.bind(frame[(sites[x] + t) % self.n], cipher[t], use)
            else:
                selector = None
                self.bind(frame[(sites[known] + t) % self.n], cipher[t], self.truth)
            self.previous[m] = (selector, known)
            self.frames[m] = frame
            self.lengths[m] += 1

    def candidate(self):
        positive = {var for var in self.solver.get_model() if var > 0}
        reset = [next(g for g, selector in choices if selector in positive)
                 for choices in self.reset_selectors]
        moves = [next(row for row, selector in zip(rows, selectors, strict=True)
                      if selector in positive)
                 for rows, selectors in zip(self.domains, self.row_selectors, strict=True)]
        return reset, moves


def inspect_candidate(packet, q, rows):
    """Decode directly, returning one earliest failed observation per message."""
    site_letter = dict(zip(packet["sites"], range(packet["a"]), strict=True))
    text, failed = [], []
    for m, (cipher, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        deck, decoded = q, []
        fail = None
        for i, (glyph, expected) in enumerate(zip(cipher, crib, strict=True)):
            letter = site_letter.get(deck.index(glyph))
            if letter is None or expected is not None and expected != letter:
                fail = i
                break
            decoded.append(letter)
            shifted = deck[1:] + deck[:1]
            deck = [shifted[src] for src in rows[letter]]
        text.append(decoded)
        failed.append(fail)
    return text, failed


class Capped(Exception):
    """The exact search exhausted its allotted computation."""


def solve(packet, domains, report=lambda **_fields: None, guard=lambda: None, sweeps=PREFIX_SWEEPS):
    """Return the first complete legal key or prove that the restricted arm is empty."""
    choices = filtered(packet, domains)
    result = dict(filtered_sizes=list(map(len, choices)), propagation=[], sat_calls=0)
    if any(not row for row in choices):
        return result | {"status": "PROVED_KEYLESS", "reason": "empty legal row domain"}
    choices, reset, history = propagate_prefix(packet, choices, sweeps, guard)
    result["propagation"] = history
    if choices is None:
        return result | {"status": "PROVED_KEYLESS", "reason": "incompatible known-prefix glyph routes"}
    report(status="PREFIX_PROPAGATED", **result)
    with Cadical195(use_timer=True) as solver:
        circuit = FrameSAT(solver, packet, choices, reset)
        for m, length in enumerate(initial_prefixes(packet)):
            guard()
            circuit.extend(m, length)
        attempts = 0
        while True:
            guard()
            solver.conf_budget(CONFLICT_BATCH)
            status = solver.solve_limited()
            result["sat_calls"] += 1
            counts = dict(vars=circuit.top, clauses=circuit.clauses, lengths=circuit.lengths.copy(),
                          candidates=attempts, sat_cpu_seconds=solver.time_accum(), **solver.accum_stats())
            report(status="SEARCHING", **result, **counts)
            if status is None:
                continue
            if status is False:
                return result | counts | {"status": "PROVED_KEYLESS", "reason": "SAT refutation"}
            attempts += 1
            q, rows = circuit.candidate()
            text, failed = inspect_candidate(packet, q, rows)
            if all(i is None for i in failed):
                return result | counts | {"status": "LEGAL_KEY", "candidates": attempts,
                                          "key": dict(q=q, T=rows, plaintext=text)}
            for m, i in enumerate(failed):
                if i is not None:
                    assert i >= circuit.lengths[m], (m, i, circuit.lengths[m])
                    guard()
                    circuit.extend(m, min(len(packet["crib"][m]), i + EXTENSION))


def command(packet_path, menu_path, out_path, deadline, limit):
    out = Path(out_path)
    environment(out.parent.parent / "tmp")
    started = process_time()
    progress = out.with_suffix(".progress.json")
    packet, domains = read(packet_path), read(menu_path)
    partial = []
    outcome = None
    width = None

    def guard():
        if process_time() - started >= limit or awake() >= deadline:
            raise Capped

    def report(**fields):
        write(progress, fields | {"cpu_seconds": process_time() - started,
                                  "partial": partial, "rank_width": width})

    try:
        max_width = max(map(len, domains))
        for width, seconds in TIERS:
            if width >= max_width:
                break
            tier_start = process_time()
            report(status="RANK_TIER_START")

            def tier_guard():
                guard()
                if process_time() - tier_start >= seconds:
                    raise Capped

            try:
                outcome = solve(packet, [rows[:width] for rows in domains], report, tier_guard)
            except Capped:
                outcome = (read(progress) or {}) | {"status": "CAPPED"}
            partial.append(dict(rank_width=width, status=outcome["status"],
                                cpu_seconds=process_time() - tier_start,
                                conflicts=outcome.get("conflicts"), candidates=outcome.get("candidates")))
            if outcome["status"] == "LEGAL_KEY":
                break
        if outcome is None or outcome["status"] != "LEGAL_KEY":
            width = None
            report(status="FULL_ARM_START")
            outcome = solve(packet, domains, report, guard)
    except Capped:
        saved = read(progress) or {}
        outcome = saved | {"status": "CAPPED", "reason": "solver resource limit"}
    write(out, outcome | {"solver_cpu_seconds": process_time() - started,
                          "partial": partial, "rank_width": width})


if __name__ == "__main__":
    command(*sys.argv[1:4], float(sys.argv[4]), float(sys.argv[5]))
