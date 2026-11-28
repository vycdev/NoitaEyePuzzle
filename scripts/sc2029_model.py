"""Exact fixed space-glyph constraints for the Noita Eye puzzle."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise, product

from ortools.sat.python import cp_model


@dataclass(frozen=True)
class Rule:
    kind: str
    coordinates: tuple


def observed_counts(bodies):
    return Counter(glyph for row in bodies for glyph in row)


def rules_for(bodies, ties, limit, density):
    rules = [Rule("C1", (i, j)) for i, row in enumerate(bodies) for j in range(len(row) - 1)]
    rules.extend(Rule("C2", (i, j)) for i, row in enumerate(bodies)
                 for j in range(1, len(row) - limit - 1))
    rules.extend(Rule("C3", (i, j, k, m)) for (i, j), (k, m) in ties)
    if density:
        cells = sum(map(len, bodies))
        rules.extend([Rule("C4-min", ((cells + 9) // 10,)), Rule("C4-max", (cells // 4,))])
    return rules


def violations(bodies, ties, spaces, limit, density):
    """Literal checker using only the ordered positions of space cells."""
    positions = [[i for i, glyph in enumerate(row) if glyph in spaces] for row in bodies]
    gaps = [b - a - 1 for row in positions for a, b in pairwise(row)]
    total = sum(map(len, positions))
    cells = sum(map(len, bodies))
    return ({"C1"} if 0 in gaps else set()) | (
        {"C2"} if max(gaps, default=0) > limit else set()) | (
        {"C3"} if any((bodies[i][j] in spaces) != (bodies[k][m] in spaces)
                      for (i, j), (k, m) in ties) else set()) | (
        {"C4"} if density and (10 * total < cells or 4 * total > cells) else set())


def components(bodies, ties):
    """Find the forced equivalence components of the observed glyph labels."""
    links = {glyph: set() for glyph in observed_counts(bodies)}
    for (i, j), (k, m) in ties:
        a, b = bodies[i][j], bodies[k][m]
        links[a].add(b)
        links[b].add(a)
    unseen = set(links)
    groups = []
    while unseen:
        stack = [min(unseen)]
        found = set()
        while stack:
            glyph = stack.pop()
            if glyph in unseen:
                unseen.remove(glyph)
                found.add(glyph)
                stack.extend(links[glyph] & unseen)
        groups.append(sorted(found))
    return sorted(groups, key=lambda group: (-len(group), group))


def component_audit(bodies, ties):
    """Attach counts and the first internal adjacency to each component."""
    counts = observed_counts(bodies)
    groups = components(bodies, ties)
    owner = {glyph: idx for idx, group in enumerate(groups) for glyph in group}
    internal = {}
    for i, row in enumerate(bodies):
        for j, (a, b) in enumerate(pairwise(row)):
            if owner[a] == owner[b]:
                internal.setdefault(owner[a], [i, j, a, b])
    return [dict(glyphs=group, cells=sum(counts[glyph] for glyph in group),
                 first_internal_adjacency=internal.get(i))
            for i, group in enumerate(groups)]


def ors(model, variables):
    """Output at index j flags a space strictly before input position j."""
    result = [model.new_constant(0)]
    for value in variables:
        advanced = model.new_bool_var("")
        model.add_max_equality(advanced, [result[-1], value])
        result.append(advanced)
    return result


class Encoding:
    def __init__(self, bodies, ties, limit, density, guarded=False, nonempty=False):
        self.model = model = cp_model.CpModel()
        self.counts = observed_counts(bodies)
        self.glyphs = {glyph: model.new_bool_var(f"S[{glyph}]") for glyph in sorted(self.counts)}
        self.rules = rules_for(bodies, ties, limit, density)
        self.selectors = {}
        rows = [[self.glyphs[glyph] for glyph in line] for line in bodies]
        prefix = [ors(model, row) for row in rows]
        suffix = [ors(model, row[::-1])[::-1] for row in rows]
        weighted = sum(var * self.counts[glyph] for glyph, var in self.glyphs.items())
        if nonempty:
            model.add_bool_or(self.glyphs.values())
        for rule in self.rules:
            i, *rest = rule.coordinates
            if rule.kind == "C1":
                (j,) = rest
                constraint = model.add_bool_or([~rows[i][j], ~rows[i][j + 1]])
            elif rule.kind == "C2":
                (j,) = rest
                end = j + limit + 1
                constraint = model.add_bool_or([~prefix[i][j], ~suffix[i][end], *rows[i][j:end]])
            elif rule.kind == "C3":
                j, k, m = rest
                constraint = model.add(rows[i][j] == rows[k][m])
            elif rule.kind == "C4-min":
                constraint = model.add(weighted >= i)
            else:
                constraint = model.add(weighted <= i)
            if guarded:
                guard = model.new_bool_var("")
                constraint.only_enforce_if(guard)
                self.selectors[rule] = guard

    def select(self, rules):
        self.model.clear_assumptions()
        self.model.add_assumptions([self.selectors[rule] for rule in rules])

    def projection(self, solution):
        return [glyph for glyph, var in self.glyphs.items() if solution.value(var)]


def solver_for(timeout):
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 2029
    solver.parameters.max_time_in_seconds = timeout
    return solver


class Collect(cp_model.CpSolverSolutionCallback):
    def __init__(self, encoding, cap):
        super().__init__()
        self.encoding = encoding
        self.cap = cap
        self.solutions = []

    def on_solution_callback(self):
        self.solutions.append(self.encoding.projection(self))
        if len(self.solutions) == self.cap:
            self.stop_search()


def enumerate_spaces(bodies, ties, limit, density, timeout, cap=65, nonempty=False):
    encoding = Encoding(bodies, ties, limit, density, nonempty=nonempty)
    solver = solver_for(timeout)
    solver.parameters.enumerate_all_solutions = True
    reader = Collect(encoding, cap)
    status = solver.solve(encoding.model, reader)
    solutions = sorted(reader.solutions)
    assert len({tuple(s) for s in solutions}) == len(solutions)
    assert all(not violations(bodies, ties, set(s), limit, density) for s in solutions)
    assert not nonempty or all(solutions)
    if status == cp_model.INFEASIBLE:
        return "UNSAT", True, solutions
    return ("SAT" if solutions else "UNKNOWN"), status == cp_model.OPTIMAL, solutions


def literal_component_check(bodies, ties, limit, density, maximum_groups=17):
    """Exhaust every choice of the components that can stand for spaces."""
    audit = component_audit(bodies, ties)
    eligible = [row["glyphs"] for row in audit if row["first_internal_adjacency"] is None]
    if len(eligible) > maximum_groups:
        return None
    solutions = []
    for choices in product((False, True), repeat=len(eligible)):
        selection = {g for take, group in zip(choices, eligible, strict=True) if take for g in group}
        if not violations(bodies, ties, selection, limit, density):
            solutions.append(sorted(selection))
    return sorted(solutions)


def minimal_core(bodies, ties, limit, density, timeout):
    """Shrink an assumption core and independently prove every single deletion."""
    encoding = Encoding(bodies, ties, limit, density, guarded=True)
    solver = solver_for(timeout())
    encoding.select(encoding.rules)
    assert solver.solve(encoding.model) == cp_model.INFEASIBLE
    inverse = {guard.index: rule for rule, guard in encoding.selectors.items()}
    core = [inverse[i] for i in solver.sufficient_assumptions_for_infeasibility()]
    initial = len(core)
    for rule in core[:]:
        trial = [candidate for candidate in core if candidate != rule]
        encoding.select(trial)
        solver = solver_for(timeout())
        decision = solver.solve(encoding.model)
        if decision == cp_model.INFEASIBLE:
            core = trial
        else:
            assert decision in (cp_model.FEASIBLE, cp_model.OPTIMAL)
    replay = check_core(bodies, core, limit, timeout)
    return dict(initial_size=initial, size=len(core), independent_solver="Z3",
                core=[describe(bodies, rule, limit) | {"deletion_witness": witness}
                      for rule, witness in zip(core, replay, strict=True)])


def describe(bodies, rule, limit):
    i, *rest = rule.coordinates
    data = dict(rule=rule.kind, coordinates=rule.coordinates)
    if rule.kind == "C1":
        (j,) = rest
        data["glyphs"] = bodies[i][j:j + 2]
    elif rule.kind == "C2":
        (j,) = rest
        data["glyphs"] = bodies[i][j:j + limit + 1]
    elif rule.kind == "C3":
        j, k, m = rest
        data["glyphs"] = [bodies[i][j], bodies[k][m]]
    return data


def check_core(bodies, core, limit, timeout):
    import z3

    counts = observed_counts(bodies)
    space = {g: z3.Bool(f"g{g}") for g in sorted(counts)}
    rows = [[space[g] for g in row] for row in bodies]
    weighted = [(space[g], count) for g, count in counts.items()]
    clauses = []
    for rule in core:
        i, *rest = rule.coordinates
        if rule.kind == "C1":
            (j,) = rest
            clause = z3.Not(z3.And(*rows[i][j:j + 2]))
        elif rule.kind == "C2":
            (j,) = rest
            end = j + limit + 1
            line = rows[i]
            clause = z3.Implies(z3.And(z3.Or(line[:j]), z3.Or(line[end:])), z3.Or(line[j:end]))
        elif rule.kind == "C3":
            j, k, m = rest
            clause = rows[i][j] == rows[k][m]
        elif rule.kind == "C4-min":
            clause = z3.PbGe(weighted, i)
        else:
            clause = z3.PbLe(weighted, i)
        clauses.append(clause)
    solver = z3.Solver()
    solver.set(timeout=int(timeout() * 1000))
    assert solver.check(*clauses) == z3.unsat
    witnesses = []
    for index in range(len(clauses)):
        trial = clauses[:index] + clauses[index + 1:]
        solver.set(timeout=int(timeout() * 1000))
        assert solver.check(*trial) == z3.sat
        model = solver.model()
        assert all(z3.is_true(model.eval(clause, model_completion=True)) for clause in trial)
        witnesses.append([g for g, var in space.items() if z3.is_true(model.eval(var, model_completion=True))])
    return witnesses
