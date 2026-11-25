"""Implicit moved-site transport for the frozen exact puzzle formula."""
from contextlib import contextmanager, ExitStack
from inspect import getsource
from unittest.mock import patch

from ck1571_transport import CompactCopyPool, DeferredCopy
from dc1483_lean import Endpoint
from sc1409_replay_sat import FALSE, TRUE, Permutation, members
import sc1409_sat

from w83_1758_common import legal_row, replay


class WidePool(CompactCopyPool):
    width_limit = None

    def endpoint(self, choices):
        return Endpoint(choices, self.formula.bits(choices, self.label_width))

    def site_choices(self, sites):
        choices = {site: self.formula.fresh() for site in sites}
        self.formula.exactly_one(list(choices.values()))
        return choices

    def factor(self, move):
        """An ordered list of moved sites, with the trailing slots inactive."""
        if move in self.factors:
            return self.factors[move]
        formula, n = self.formula, self.n
        diagonals = [row.get((i + 1) % n, FALSE) for i, row in enumerate(move.inverse)]
        variable = [i for i, diag in enumerate(diagonals) if diag != TRUE]
        if all(len(row) == 1 for row in move.inverse):
            factors = []
            route = move.selected(set(), inverse=True)
            inactive = self.constant_endpoint(n)
            for site in variable:
                factors.append((self.constant_endpoint(site), self.constant_endpoint(route[site])))
            factors.extend([(inactive, inactive)] * (self.width_limit - len(factors)))
        else:
            factors, previous = [], None
            with formula.section("move_factorization"):
                for _ in range(self.width_limit):
                    dest = self.site_choices([*variable, n])
                    origins = sorted({old for site in variable for old in move.inverse[site]
                                      if old != (site + 1) % n})
                    source = self.site_choices([*origins, n])
                    formula.equality(TRUE, dest[n], source[n])
                    for site in variable:
                        formula.add(-dest[site], -diagonals[site])
                        for old, arc in move.inverse[site].items():
                            if old != (site + 1) % n:
                                formula.add(-dest[site], -arc, source[old])
                    if previous is not None:
                        smaller = FALSE
                        for site in variable:
                            formula.add(-dest[site], smaller)
                            last = previous[site]
                            if smaller == FALSE:
                                smaller = last
                            else:
                                prefix = formula.fresh()
                                formula.add(-last, prefix)
                                formula.add(-smaller, prefix)
                                formula.add(-prefix, last, smaller)
                                smaller = prefix
                    previous = dest
                    factors.append((self.endpoint(dest), self.endpoint(source)))
                for site in variable:
                    formula.add(diagonals[site], *(dest.guards[site] for dest, _ in factors))
        self.factors[move] = factors
        return factors

    def select_factors(self, choices):
        if len(choices) == 1:
            return self.factor(self.moves[next(iter(choices))])
        formula = self.formula
        selected = [(guard, self.factor(self.moves[letter])) for letter, guard in choices.items()]
        factors = []
        with formula.section("suffix_route"):
            for index in range(self.width_limit):
                pair = []
                for direction in (0, 1):
                    endpoints = [row[index][direction] for _, row in selected]
                    bits = []
                    for column in zip(*(end.bits for end in endpoints), strict=True):
                        if len(set(column)) == 1:
                            bits.append(column[0])
                        else:
                            bit = formula.fresh()
                            for (guard, _), value in zip(selected, column, strict=True):
                                formula.equality(guard, bit, value)
                            bits.append(bit)
                    sites = sorted(set().union(*(end.guards for end in endpoints)))
                    guards = dict(self.route_guards(bits, sites, TRUE, len(bits)-1))
                    pair.append(Endpoint(guards, bits))
                factors.append(tuple(pair))
        return factors

    def transfer(self, before, after, factors):
        """Transport the selected glyphs simultaneously, leaving all others fixed."""
        formula, n = self.formula, self.n
        for destinations, sources in factors:
            if len(destinations.guards) == 1:
                site, = destinations.guards
                if site == n:
                    continue
            value = [formula.fresh() for _ in before[0]]
            for old, guard in sources.guards.items():
                if old != n:
                    for bit, selected in zip(before[(old - 1) % n], value, strict=True):
                        formula.equality(guard, bit, selected)
            for dest, guard in destinations.guards.items():
                if dest != n:
                    for bit, selected in zip(after[dest], value, strict=True):
                        formula.equality(guard, bit, selected)
        for site, (source, target) in enumerate(zip(before, after, strict=True)):
            changed = [dest.guards.get(site, FALSE) for dest, _ in factors]
            for left, right in zip(source, target, strict=True):
                if left != right:
                    formula.add(*changed, -left, right)
                    formula.add(*changed, left, -right)

    def sparse_transfer(self, before, after, factors, choices, move):
        width = self.eager_width
        self.transfer([row[:width] for row in before], [row[:width] for row in after], factors)
        formula = self.formula
        for site, (source, target) in enumerate(zip(before, after, strict=True)):
            if move is not None:
                guard = move.inverse[site].get((site + 1) % self.n, FALSE)
                for left, right in zip(source[width:], target[width:], strict=True):
                    formula.equality(guard, left, right)
            else:
                changed = [dest.guards.get(site, FALSE) for dest, _ in factors]
                for left, right in zip(source[width:], target[width:], strict=True):
                    if left != right:
                        formula.add(*changed, -left, right)
                        formula.add(*changed, left, -right)
        self.deferred_copies.append(DeferredCopy(before, after, choices, move, formula.family))
        self.topology["compact_support_links"] += 1


def key_variables(formula, case, root, width):
    from pysat.card import CardEnc, EncType

    n = case.n
    names = Permutation(formula, root[case.a * n:(case.a + 1) * n])
    moves = []
    for letter in range(case.a):
        masks = [0] * n
        for new, allowed in enumerate(root[letter*n:(letter+1)*n]):
            for old in members(allowed):
                if letter == 0 and old != (new + 1) % n:
                    continue
                if new in case.readers and old == case.readers[letter]:
                    continue
                masks[old] |= 1 << new
        move = Permutation(formula, masks)
        moves.append(move)
        diagonal = [move.inverse[new].get((new + 1) % n, FALSE) for new in range(n)]
        fixed_moved = diagonal.count(FALSE)
        bound = (width if letter else 0) - fixed_moved
        variables = [-lit for lit in diagonal if abs(lit) != TRUE]
        formula.phases.extend(-lit for lit in variables)
        if bound < 0:
            formula.add()
        elif bound < len(variables):
            cnf = CardEnc.atmost(variables, bound=bound, top_id=formula.variables,
                                encoding=EncType.seqcounter)
            formula.variables = max(formula.variables, cnf.nv)
            for clause in cnf.clauses:
                formula.raw(clause)
    return names, moves


@contextmanager
def activate(width):
    import ch1704_solver
    import ds1484_packets
    import kn25_1493_eager as eager
    import nm1399_run
    import rr1702_solver
    from wt1694_solver import stock

    def legal(row, letter, readers, n):
        return legal_row(row, letter, readers, n, width)

    def physical(packet, key, text, names=None, moves=None):
        standard = dict(packet, sites=list(packet["readers"]),
                        names=sorted((names or {}).items()), moves=sorted((moves or {}).items()))
        return replay(standard, dict(key, plaintext=text), width)

    def decode(packet, key):
        replay(dict(packet, sites=list(packet["readers"]), names=[], moves=[]), key, width)
        return bytes(x for line in key["plaintext"] for x in line)

    def build(sink, case, root, variant):
        # Keep the frozen prefix topology, transport refinement and SAT engine.
        with stock_scope(case, variant), patch.object(eager, "compact_layout", layout):
            model = eager.build(sink, case, root, "E+P")
        if isinstance(sink, stock.CheckedCadical):
            sink.attach(model)
        return model

    class WidthPool(WidePool):
        width_limit = width

    def layout(mode, case, root):
        return WidthPool, (0,), {}, True, {}

    narrowing = getsource(rr1702_solver.restrict_root)
    old = '> 4:\n            return None, "more than four forced move endpoints"'
    assert narrowing.count(old) == 1
    scope = dict(vars(rr1702_solver), legal_row=legal)
    exec(compile(narrowing.replace(old, f'> {width}:\n            return None, "too many forced moved sites"'),
                 rr1702_solver.__file__, "exec"), scope)
    restrict_root = scope["restrict_root"]
    stock_scope = stock.formula_scope
    with ExitStack() as stack:
        for module in (ds1484_packets, ch1704_solver, rr1702_solver):
            stack.enter_context(patch.object(module, "legal_row", legal))
        for module in (ch1704_solver, rr1702_solver):
            stack.enter_context(patch.object(module, "restrict_root", restrict_root))
        stack.enter_context(patch.object(rr1702_solver, "physical", physical))
        stack.enter_context(patch.object(nm1399_run, "legal_row",
                                        lambda row, n, readers, x: legal(row, x, readers, n)))
        stack.enter_context(patch.object(eager, "replay", decode))
        stack.enter_context(patch.object(stock, "replay", decode))
        stack.enter_context(patch.object(stock, "build", build))
        stack.enter_context(patch.object(sc1409_sat, "key_variables",
                                        lambda formula, case, root: key_variables(formula, case, root, width)))
        yield
