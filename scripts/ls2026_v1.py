"""Lazy SAT for the Separator puzzle with a supplied prefix of space decisions."""

from collections import Counter, defaultdict
from itertools import groupby
from resource import RUSAGE_SELF, getrusage
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from ft1578_runtime import awake
from wb2008_model import complete_bank

BACKENDS = ("cadical195", "glucose4")
CONFLICT_SLICE = 4_000
SPACE = 0


def inverse(row):
    result = [0] * len(row)
    for src, dst in enumerate(row):
        result[dst] = src
    return result


def replay(packet, deck_positions, push, readers, active=None):
    """Walk observed glyphs. A restricted set of facts can prove a conflict too."""
    n = len(push)
    forbidden = push[n - 1]
    if active is not None and ("m", n - 1) not in active:
        forbidden = 1  # Already excluded by adjacency to reader zero.
    occupied = {SPACE: frozenset()}
    traces = []
    for body, flags in zip(packet["ciphertext"], packet["flags"], strict=True):
        # Position and clock of the last observation of each glyph in this body.
        positions = {}
        turns = []
        suffix = set()
        trace = []
        traces.append(trace)
        for t, (glyph, flag) in enumerate(zip(body, flags, strict=True)):
            card_fact = ("d", glyph)
            if glyph in positions:
                phase, turn, facts = positions[glyph]
            elif active is None or card_fact in active:
                phase, turn, facts = deck_positions[glyph], 0, frozenset([card_fact])
            else:
                phase, turn, facts = None, 0, frozenset()
            if phase is not None:
                for when in turns[turn:]:
                    source = (phase - when) % n
                    arrow_fact = ("m", source)
                    if active is not None and arrow_fact not in active:
                        phase = None
                        break
                    facts = facts | {arrow_fact}
                    phase = (push[source] + when) % n
            if phase is not None:
                site = (phase - t) % n
                proof = facts | suffix
                if flag >= 0 and (site == SPACE) != bool(flag):
                    return None, (proof, "flag")
                if site not in occupied:
                    occupied[site] = proof
                    if complete_bank(set(occupied), forbidden, readers, n) is None:
                        neighbors = next((p for p in occupied if (p + 1) % n in occupied), None)
                        if neighbors is not None:
                            reason = occupied[neighbors] | occupied[(neighbors + 1) % n]
                        elif forbidden in occupied:
                            reason = occupied[forbidden] | {("m", n - 1)}
                        else:
                            reason = frozenset().union(*occupied.values()) | {("m", n - 1)}
                        return None, (reason, "bank")
                trace.append(site)
                positions[glyph] = (phase, len(turns), facts)
                if flag < 0:
                    suffix.update(facts)
                    flag = int(site == SPACE)
            elif flag < 0:
                break  # The time of the next move is unknown under these facts.
            if flag == 1:
                positions[glyph] = (t % n, len(turns), frozenset()) if flags[t] == 1 else positions[glyph]
                turns.append(t + 1)
    bank = complete_bank(set(occupied), forbidden, readers, n)
    if bank is None:
        return None, (frozenset().union(*occupied.values()) | {("m", n - 1)}, "bank")
    return (traces, bank), None


def minimize_replay(packet, deck, push, readers, facts):
    # A removed fact stays removed only if partial replay still proves impossibility.
    live = set(facts)
    for fact in sorted(facts):
        _, failure = replay(packet, deck, push, readers, live - {fact})
        if failure is not None:
            live.remove(fact)
    return live


def read_prefix(packet, n, readers):
    """Build just the glyph paths that end at observed reads in the known prefix."""
    observations = defaultdict(set)
    paths = {}
    for body, flags in zip(packet["ciphertext"], packet["flags"], strict=True):
        history = ()
        for t, (glyph, flag) in enumerate(zip(body, flags, strict=True)):
            if flag < 0:
                assert all(f < 0 for f in flags[t:])
                break
            paths.setdefault(history, set()).add(glyph)
            observations[history, glyph].add((t % n, flag))
            if flag:
                history += (t + 1,)
    paths.setdefault((), set()).update(range(n))
    for history in sorted(paths, key=len, reverse=True):
        if history:
            paths.setdefault(history[:-1], set()).update(paths[history])
    keys = [(history, glyph) for history in sorted(paths) for glyph in sorted(paths[history])]
    index = {key: i for i, key in enumerate(keys)}
    options = []
    reads = []
    links = []
    for history, glyph in keys:
        checks = observations[history, glyph]
        domains = {}
        for phase in range(n):
            required = {(phase - t) % n for t, _ in checks}
            if any(((phase - t) % n == SPACE) != bool(flag) for t, flag in checks):
                continue
            if checks and complete_bank(required | {SPACE}, 1, readers, n) is None:
                continue
            domains[phase] = sorted(required)
        options.append(tuple(domains))
        reads.append(domains)
        if history:
            links.append((index[history[:-1], glyph], index[history, glyph], history[-1] % n))
    group_sizes = [len(list(members)) for _, members in groupby(keys, key=lambda key: key[0])]
    return options, reads, links, group_sizes


class Formula:
    def __init__(self, solver, packet, n, readers):
        self.solver = solver
        self.n = n
        self.top = 0
        self.initial = 0
        options, reads, self.links, groups = read_prefix(packet, n, readers)

        self.move = [dict(zip(range(n), self.new(n), strict=True)) for _ in range(n)]
        for src in range(n):
            self.exact(self.move[src].values())
        for dst in range(n):
            self.exact(self.move[src][dst] for src in range(n))
        self.moved = [-self.move[p][p] for p in range(n)]
        bank = self.new(n)
        self.exact(bank, readers)
        self.add([bank[SPACE]])
        for p in range(n):
            self.add([-bank[p], -bank[(p+1) % n]])
            self.add([-bank[p], -self.move[n-1][p]])

        self.options = options
        self.chart = [dict(zip(domain, self.new(len(domain)), strict=True)) for domain in options]
        for cells, sites in zip(self.chart, reads, strict=True):
            self.exact(cells.values())
            for phase, places in sites.items():
                for site in places:
                    self.add([-cells[phase], bank[site]])
        # One glyph per coordinate at every observed deck. Only the reset is complete.
        start = 0
        for size in groups:
            group = self.chart[start:start+size]
            for p in range(n):
                hits = [row[p] for row in group if p in row]
                if len(hits) > 1:
                    self.card(hits, 1, "atmost")
            start += size

        self.lazy = []
        for parent, child, turn in self.links:
            before, after = self.chart[parent], self.chart[child]
            if not before or not after:
                continue
            if min(len(before), len(after)) == 1:
                for p in before:
                    for q in after:
                        self.add(self.connect(parent, child, turn, p, q))
                continue
            self.lazy.append((parent, child, turn))
            # An unmoved source or destination preserves the phase through the turn.
            for p in before.keys() | after.keys():
                diag = self.move[(p-turn) % n][(p-turn) % n]
                if p in before:
                    self.add([-diag, -before[p], *([after[p]] if p in after else [])])
                if p in after:
                    self.add([-diag, -after[p], *([before[p]] if p in before else [])])
        self.initial = self.solver.nof_clauses()

    def new(self, count):
        self.top += count
        return range(self.top-count+1, self.top+1)

    def add(self, clause):
        self.solver.add_clause(list(clause))

    def card(self, literals, count, sense):
        if count < 0 or (sense != "atmost" and count > len(literals)):
            self.add([])
        elif literals:
            spec = getattr(CardEnc, sense)(lits=literals, bound=count, top_id=self.top,
                                           encoding=EncType.seqcounter)
            for clause in spec.clauses:
                self.add(clause)
            self.top = max(self.top, spec.nv)

    def exact(self, literals, count=1):
        literals = list(literals)
        if count == 1:
            self.add(literals)
            if len(literals) > 1:
                self.card(literals, 1, "atmost")
        else:
            self.card(literals, count, "equals")

    @staticmethod
    def conditions(row, coordinate):
        # The one-hot domain entails its only value, so deletion preserves the conflict.
        return [-row[coordinate]] if len(row) > 1 else []

    def connect(self, parent, child, turn, p, q):
        return [*self.conditions(self.chart[parent], p), *self.conditions(self.chart[child], q),
                self.move[(p-turn) % self.n][(q-turn) % self.n]]

    def link_conflicts(self, positions, push):
        for parent, child, turn in self.lazy:
            p, q = positions[parent], positions[child]
            source, target = (p-turn) % self.n, (q-turn) % self.n
            actual = push[source]
            if actual != target:
                yield self.connect(parent, child, turn, p, q)
                # The arrow and incoming entry alone also fix the outgoing entry.
                after = self.chart[child].get((actual+turn) % self.n)
                yield [-self.move[source][actual], *self.conditions(self.chart[parent], p),
                       *([after] if after else [])]

    def proposal(self, model):
        # PySAT returns variables in order. Backends can append internal variables.
        def value(row):
            return next(p for p, var in row.items() if model[var-1] == var)
        return [value(row) for row in self.move], [value(row) for row in self.chart]


def search(packet, n, readers, widths, backend, cpu_cap, deadline, enumerate_moves=False,
           progress=None, start=None):
    start = process_time() if start is None else start
    histogram = Counter()
    totals = Counter()
    widest = []
    witnesses = []
    stage = "encoding"
    per_size = {}
    results = dict(status="cap")
    with Solver(name=backend) as solver:
        formula = Formula(solver, packet, n, readers)
        results.update(initial_clauses=formula.initial, chart_entries=len(formula.chart),
                       transitions=len(formula.links), lazy_transitions=len(formula.lazy))
        size_vars = {}
        for width in widths:
            # Each bound has its own activation literal and search starts at the smallest size.
            card = CardEnc.equals(lits=formula.moved, bound=width, top_id=formula.top,
                                  encoding=EncType.seqcounter)
            formula.top = max(formula.top, card.nv)
            guard, = formula.new(1)
            size_vars[width] = guard
            for clause in card.clauses:
                formula.add([-guard, *clause])

        def snapshot():
            return dict(results, cpu_s=process_time()-start, stage=stage,
                        rss_bytes=getrusage(RUSAGE_SELF).ru_maxrss, size_status=per_size,
                        iterations=totals["proposals"], counts=dict(totals),
                        clauses=dict(sorted(histogram.items())), witnesses=witnesses,
                        longest_examples=widest, sat_stats=solver.accum_stats())

        def add_learned(clauses, kind):
            for clause in sorted(set(map(tuple, clauses))):
                histogram[len(clause)] += 1
                totals[kind] += 1
                formula.add(clause)
                if not widest or len(clause) > len(widest[-1]["clause"]):
                    widest[:] = [dict(kind=kind, clause=clause)]
        next_report = process_time() + 5
        if progress:
            progress(snapshot())
        for width, guard in size_vars.items():
            assumptions = [guard, *(-other for other in size_vars.values() if other != guard)]
            per_size[width] = "running"
            stage = "SAT proposals"
            while process_time() - start < cpu_cap and awake() < deadline:
                remaining = cpu_cap - (process_time() - start)
                # Shorter slices at the cap let us record the last complete proposal.
                solver.conf_budget(min(CONFLICT_SLICE, max(1, int(100 * remaining))))
                model_exists = solver.solve_limited(assumptions=assumptions)
                if model_exists is False:
                    per_size[width] = "exhausted"
                    break
                if model_exists:
                    totals["proposals"] += 1
                    push, positions = formula.proposal(solver.get_model())
                    deck = positions[:n]
                    links = list(formula.link_conflicts(positions, push))
                    mismatches = len(links)//2
                    previous = totals.get("minimum_bad_chart_links", len(formula.lazy))
                    totals["minimum_bad_chart_links"] = min(previous, mismatches)
                    if not links:
                        totals["prefix_models"] += 1
                    replayed, failure = replay(packet, deck, push, readers)
                    if failure:
                        if links:
                            add_learned(links, "path_clauses")
                        facts, kind = failure
                        if not links or len(facts) <= 16:
                            learn_replay(packet, readers, formula, deck, push, facts, kind, add_learned)
                    else:
                        trace, bank = replayed
                        witnesses.append(dict(physical=inverse(deck), push=push, row=inverse(push),
                                              bank=bank, traces=trace, width=width))
                        if not enumerate_moves:
                            results["status"] = "key"
                            per_size[width] = "key"
                            return snapshot()
                        formula.add([-formula.move[src][dst] for src, dst in enumerate(push)])
                else:
                    totals["sat_slices"] += 1
                if progress and process_time() >= next_report:
                    progress(snapshot())
                    next_report = process_time() + 5
            else:
                per_size[width] = "cap"
                return snapshot()
        results["status"] = "exhausted" if witnesses else "unsat"
        return snapshot()


def learn_replay(packet, readers, formula, deck, push, facts, kind, add_learned):
    assert replay(packet, deck, push, readers, facts)[1] is not None
    smallest = minimize_replay(packet, deck, push, readers, facts)
    # Dropping a singleton deck variable here is equivalent to fixing it from the CNF.
    clause = []
    for source, i in sorted(smallest):
        clause.extend([-formula.move[i][push[i]]] if source == "m"
                      else formula.conditions(formula.chart[i], deck[i]))
    add_learned([clause], f"replay_{kind}_clauses")
