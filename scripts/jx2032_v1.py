"""Joint lazy SAT for the scaled Separator practice puzzle."""

from collections import Counter
from statistics import median
from time import process_time

from pysat.solvers import Solver

from ft1578_runtime import awake
from jx2032_model import extend_bank, inverse, physical_scan
from ls2026_v1 import Formula as ChartSAT

BACKEND = "cadical195"
CONFLICT_SLICE = 4000


class Formula(ChartSAT):
    def __init__(self, solver, packet, widths):
        self.solver = solver
        self.n = n = packet["n"]
        self.top = 0
        self.move = [{p: v for p,v in enumerate(self.new(n))} for _ in range(n)]
        for src in range(n):
            self.exact(self.move[src].values())
        for dst in range(n):
            self.exact(self.move[src][dst] for src in range(n))
        if "row" in packet:
            for dst, src in enumerate(packet["row"]):
                self.add([self.move[src][dst]])

        self.moved = [-self.move[p][p] for p in range(n)]
        self.size_guards = []
        if len(widths) == 1:
            self.exact(self.moved, widths[0])
        else:
            # Exactly one size holds. A single SAT search shares the cap over the union.
            self.size_guards = list(self.new(len(widths)))
            self.exact(self.size_guards)
            for width, guard in zip(widths, self.size_guards, strict=True):
                self.guarded_size(width, guard)
        self.bank = list(self.new(n))
        self.exact(self.bank, packet["readers"])
        self.add([self.bank[0]])
        if packet["separated"]:
            for p in range(n):
                self.add([-self.bank[p], -self.bank[(p+1) % n]])
                self.add([-self.bank[p], -self.move[p][n-1]])

        self.reset = [{p: v for p,v in enumerate(self.new(n))} for _ in range(n)]
        for row in self.reset:
            self.exact(row.values())
        for p in range(n):
            self.exact(row[p] for row in self.reset)

        # Equal ciphertext prefixes from the reset have the same state and flags.
        children = {}
        self.paths, self.nodes = [], []
        self.cells, self.spaces, self.gaps = [], [], []
        for b, body in enumerate(packet["ciphertext"]):
            path, last = [], {}
            for t, glyph in enumerate(body):
                key = (path[-1] if path else -1, glyph)
                if key not in children:
                    node = children[key] = len(self.nodes)
                    origin = last.get(glyph)
                    gap = tuple(path[(self.nodes[origin][1] if origin is not None else 0):t])
                    self.add_cell(b, t, glyph, origin, gap)
                node = children[key]
                path.append(node)
                last[glyph] = node
                if "flags" in packet and (flag := packet["flags"][b][t]) >= 0:
                    s = self.spaces[node]
                    self.add([s if flag else -s])
            self.paths.append(path)

        for b, t, _ in self.nodes:
            path = self.paths[b]
            if t:
                self.add([-self.spaces[path[t-1]], -self.spaces[path[t]]])
            if t >= packet["word_cap"]:
                self.add([self.spaces[j] for j in path[t-packet["word_cap"]:t+1]])
        self.initial = self.solver.nof_clauses()

    def guarded_size(self, width, guard):
        from pysat.card import CardEnc, EncType
        spec = CardEnc.equals(lits=self.moved, bound=width, top_id=self.top,
                              encoding=EncType.seqcounter)
        self.top = max(self.top, spec.nv)
        for clause in spec.clauses:
            self.add([-guard, *clause])

    def add_cell(self, b, t, glyph, origin, gap):
        n = self.n
        self.nodes.append((b, t, glyph))
        before = self.reset[glyph] if origin is None else self.cells[origin]
        after = {p: v for p,v in enumerate(self.new(n))} if gap else before
        if gap:
            self.exact(after.values())
        self.cells.append(after)
        space = after[t % n]
        self.spaces.append(space)
        for p, var in after.items():
            self.add([-var, self.bank[(p-t) % n]])
        if not gap:
            self.gaps.append(None)
            return
        bits = list(dict.fromkeys(self.spaces[k] for k in gap))
        if len(bits) == 1:
            active = bits[0]
        else:
            active, = self.new(1)
            self.add([-active, *bits])
            for s in bits:
                self.add([-s, active])
        # Idle intervals preserve the carried phase. All other links are checked on demand.
        for p in range(n):
            self.add([active, -before[p], after[p]])
        self.gaps.append((origin, gap, active))

    def values(self, model):
        def value(row):
            return next(p for p, var in row.items() if model[var-1] == var)
        return ([value(row) for row in self.move], [value(row) for row in self.reset],
                [value(row) for row in self.cells])

    def links(self, push, reset, phases):
        pull = inverse(push)
        flags = [(phase-t) % self.n == 0 for phase, (_,t,_) in zip(phases, self.nodes, strict=True)]
        for node, interval in enumerate(self.gaps):
            if interval is None:
                continue
            origin, gap, active = interval
            glyph = self.nodes[node][2]
            before = self.reset[glyph] if origin is None else self.cells[origin]
            p = reset[glyph] if origin is None else phases[origin]
            q = phases[node]
            # Eager no-space links already proved these equal.
            turns = [self.nodes[k][1]+1 for k in gap if flags[k]]
            if not turns:
                assert p == q
                continue
            expected = p
            for turn in turns:
                expected = (push[(expected-turn) % self.n]+turn) % self.n
            if expected == q:
                continue
            yield self.link(before, self.cells[node], p, expected, gap, flags, push, origin)
            yield self.link(self.cells[node], before, q, None, gap[::-1], flags, pull, origin,
                            reverse=True)

    def link(self, before, after, start, expected, gap, flags, move, origin, reverse=False):
        """A chart entry plus relevant flags and arrows implies the next entry."""
        n = self.n
        phase = start
        arrows, flags_needed = set(), []
        for k in gap:
            turn = self.nodes[k][1]+1
            source = (phase-turn) % n
            target = move[source]
            arrow = self.move[target][source] if reverse else self.move[source][target]
            if flags[k]:
                arrows.add(arrow)
                phase = (target+turn) % n
                if reverse or k != origin:
                    flags_needed.append((self.spaces[k], None))
            elif reverse or k != origin:
                flags_needed.append((-self.spaces[k], arrow if target == source else None))
        if expected is not None:
            assert expected == phase
        # An included identity arrow makes an idle bit redundant at that phase.
        facts = {before[start], *arrows, *(s for s, diag in flags_needed if diag not in arrows)}
        return tuple(sorted({*(-fact for fact in facts), after[phase]}))

    def projection(self, push, reset, traces):
        """Truth values required for a physical replay's SAT extension."""
        phases = [(traces[b][t]+t) % self.n for b,t,_ in self.nodes]
        positive = {self.move[p][q] for p,q in enumerate(push)}
        positive.update(row[p] for p,row in zip(reset, self.reset, strict=True))
        positive.update(row[p] for p,row in zip(phases, self.cells, strict=True))
        return positive


def checked_proposal(packet, push, reset):
    deck, row = inverse(reset), inverse(push)
    walked = physical_scan(packet["ciphertext"], deck, row, packet["word_cap"], packet.get("flags"))
    if walked is None:
        return None
    _, required = walked
    sites = extend_bank(required, row, packet["n"], packet["readers"], packet["separated"])
    if sites is not None:
        return dict(deck=deck, row=row, sites=sites[1:]+sites[:1])


def first_fix(formula, model, iteration, elapsed, record):
    """Find early assignments forced by unit propagation of an opposite literal."""
    if "space" not in record:
        for node, lit in enumerate(formula.spaces):
            chosen = lit if model[lit-1] == lit else -lit
            if not formula.solver.propagate(assumptions=[-chosen])[0]:
                b,t,_ = formula.nodes[node]
                record["space"] = dict(body=b, cell=t, space=chosen > 0,
                                       proposal=iteration, cpu_s=elapsed)
                break
    if "move" not in record:
        for source, row in enumerate(formula.move):
            target, lit = next((q,v) for q,v in row.items() if model[v-1] == v)
            if not formula.solver.propagate(assumptions=[-lit])[0]:
                record["move"] = dict(source=source, target=target, proposal=iteration,
                                      cpu_s=elapsed)
                break


def histogram_median(histogram):
    if not histogram:
        return None
    count = sum(histogram.values())
    ranks = [(count-1)//2, count//2]
    result, used = [], 0
    for size, frequency in sorted(histogram.items()):
        result.extend(size for rank in ranks if used <= rank < used+frequency)
        used += frequency
    return median(result)


def search(packet, widths, cpu_cap, deadline, progress, start):
    histogram, fixed = Counter(), {}
    proposals = slices = 0
    report_at = fix_at = start
    with Solver(name=BACKEND) as solver:
        formula = Formula(solver, packet, widths)

        def snapshot(status, witness=None):
            return dict(status=status, witness=witness, cpu_s=process_time()-start,
                        proposals=proposals, slices=slices, fixed=fixed,
                        chart_nodes=len(formula.nodes), initial_clauses=formula.initial,
                        clause_histogram=dict(sorted(histogram.items())),
                        clause_median=histogram_median(histogram),
                        clause_max=max(histogram, default=None), sat=solver.accum_stats())

        progress(snapshot("progress"))
        while (remaining := cpu_cap-(process_time()-start)) > 0 and awake() < deadline:
            solver.conf_budget(min(CONFLICT_SLICE, max(1, int(100*remaining))))
            found = solver.solve_limited()
            if found is False:
                return snapshot("unsat")
            if found:
                model = solver.get_model()
                push, reset, phases = formula.values(model)
                proposals += 1
                now = process_time()
                if now >= fix_at and len(fixed) < 2:
                    first_fix(formula, model, proposals, now-start, fixed)
                    fix_at = now+25
                witness = checked_proposal(packet, push, reset)
                if witness:
                    return snapshot("key", witness)
                clauses = sorted(set(formula.links(push, reset, phases)))
                if not clauses:
                    raise AssertionError("A coherent chart with a legal bank must replay")
                for clause in clauses:
                    formula.add(clause)
                    histogram[len(clause)] += 1
            else:
                slices += 1
            if process_time() >= report_at:
                progress(snapshot("progress"))
                report_at = process_time()+5
        return snapshot("cap")
