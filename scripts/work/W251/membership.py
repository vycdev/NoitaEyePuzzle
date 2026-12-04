"""Incremental membership search and independently checked Boolean closure."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

from pysat.solvers import Glucose4, Minisat22

from origins import prior
from branch_projection import BranchProjection


class Membership(prior.QuartetModel):
    def coefficients(self, key, budgets, audit=False):
        if key[0] == "quint":
            _, group, *labels = key
            return self.columns(group, labels), 1, 4
        return super().coefficients(key, budgets, audit)


class Formula:
    def __init__(self, variables):
        self.top = variables
        self.clauses = []

    def at_most(self, literals, cap):
        count = len(literals)
        if cap < 0:
            self.clauses.append([])
        elif cap == 0:
            self.clauses.extend([-literal] for literal in literals)
        elif cap == count - 1:
            self.clauses.append([-literal for literal in literals])
        elif cap == 1:
            self.clauses.extend([-a, -b] for a, b in combinations(literals, 2))
        elif cap < count:
            # State j after a prefix says it contains at least j true literals.
            previous = []
            for index, literal in enumerate(literals):
                if len(previous) == cap:
                    self.clauses.append([-literal, -previous[-1]])
                if index == count - 1:
                    break
                width = min(cap, index + 1)
                current = list(range(self.top + 1, self.top + width + 1))
                self.top += width
                self.clauses.append([-literal, current[0]])
                for j, state in enumerate(previous):
                    self.clauses.append([-state, current[j]])
                    if j + 1 < width:
                        self.clauses.append([-literal, -state, current[j + 1]])
                previous = current

    def append_row(self, row):
        columns, sign, bound = row
        if sign == -1:
            # -sum(x) <= -k means sum(not x) <= n-k.
            self.at_most([-(column + 1) for column in columns], len(columns) + bound)
        elif sign == 1:
            self.at_most([column + 1 for column in columns], bound)
        else:
            raise ValueError("Membership row has a nonunit coefficient")


def build_formula(model, keys, budgets):
    formula = Formula(2 * model.n)
    for key in keys:
        formula.append_row(model.coefficients(key, budgets))
    return formula


def solve(solver, deadline):
    rounds = 0
    while True:
        prior.guard(deadline, "membership solver CPU reserve")
        # A propagation budget bounds the time between process-CPU checks.
        solver.prop_budget(2_000_000)
        decision = solver.solve_limited()
        rounds += 1
        if decision is not None:
            return decision, rounds


def model_member(solver, count):
    assignment = set(solver.get_model())
    return tuple(tuple(index for index in range(count) if (group * count + index + 1) in assignment)
                 for group in range(2))


def replay_cnf(clauses, lines, variables, deadline):
    """Verify reverse unit propagation, ignoring deletion hints.

    Keeping deleted clauses is sound because they have already been checked
    against the premises, or were premises themselves. No search calls are used.
    """
    steps = ignored = 0
    final = False
    with Minisat22(bootstrap_with=clauses) as kernel:
        for line in lines:
            if (steps + ignored) % 512 == 0:
                prior.guard(deadline, "Boolean proof replay CPU reserve")
            fields = line.split()
            if not fields:
                raise ValueError("Blank Boolean proof record")
            if fields[0] == "d":
                ignored += 1
                continue
            clause = list(map(int, fields[:-1]))
            if (final or fields[-1] != "0"
                    or any(not 1 <= abs(lit) <= variables for lit in clause)
                    or len(set(clause)) != len(clause)):
                raise ValueError("Malformed Boolean proof addition")
            if kernel.propagate(assumptions=[-lit for lit in clause])[0]:
                raise ValueError("Boolean proof addition fails reverse unit propagation")
            kernel.add_clause(clause)
            steps += 1
            final = not clause
        if not final:
            prior.guard(deadline)
            if kernel.propagate()[0]:
                raise ValueError("Boolean proof lacks a closing contradiction")
    return {"rup_additions": steps, "deletion_hints": ignored, "empty_clause": final}


def inspect_member(groups, lengths, ceilings, engines, extra, deadline):
    if (tuple(map(len, groups)) != lengths or len(set(groups[0] + groups[1])) != sum(lengths)
            or any(tuple(sorted(group)) != group for group in groups)):
        raise ValueError("Invalid group sizes, order or disjointness")
    checks = Counter()
    for group, (members, period, ceiling, engine) in enumerate(zip(
            groups, lengths, ceilings, engines, strict=True)):
        occupancy = Counter(residue for label in members for residue in engine.residues[label])
        if max(occupancy.values(), default=0) > ceiling:
            raise ValueError("Membership exceeds a literal clock capacity")
        for arity in range(1, min(4, period) + 1):
            for index, chosen in enumerate(combinations(members, arity), 1):
                if index % 1024 == 0:
                    prior.guard(deadline)
                if not engine.fits(chosen):
                    raise ValueError(f"Membership contains a literal arity-{arity} conflict")
            checks[f"length_{period}_arity_{arity}"] = index
        for row in extra:
            kind, row_group, *labels = row
            if row_group != group:
                continue
            cap = {"quint": 4, "quartet_block": 3, "clique": 1}[kind]
            if len(set(labels).intersection(members)) > cap:
                raise ValueError("Membership violated an independently replayed lifted or quintuplet row")
    return dict(checks)


class Premises(prior.QuartetAccess):
    """Audit the SAT premises or sparse weighted leaves against literal origins."""
    def __init__(self, ticks, labels, budgets, engines, cuts, deadline):
        super().__init__(ticks, labels, budgets, deadline)
        self.engines = engines
        self.cuts = cuts

    @lru_cache(maxsize=None)
    def blocked(self, group, chosen):
        return not self.engines[group].fits(chosen)

    def row(self, key, fixes):
        kind, group, *labels = key
        caps = {"single": 0, "pair": 1, "clique": 1, "triple": 2, "quartet": 3,
                "quartet_block": 3, "quint": 4}
        if kind not in caps:
            return super().row(key, fixes)
        if (group not in (0, 1) or labels != sorted(set(labels))
                or any(not 0 <= label < self.n for label in labels)):
            raise ValueError("Malformed projected origin premise")
        cap = caps[kind]
        if len(labels) <= cap or (kind in ("single", "pair", "triple", "quartet")
                                  and len(labels) != cap + 1):
            raise ValueError("Invalid size for an origin premise")
        if kind == "quint":
            if tuple(key) not in self.cuts:
                raise ValueError("Unregistered quintuplet premise")
        elif any(not self.blocked(group, subset) for subset in combinations(labels, cap + 1)):
            raise ValueError("Projected proof row contains a compatible subset")
        return self.columns(group, labels), cap

    def all_rows(self, keys, model, budgets):
        for index, key in enumerate(keys, 1):
            if index % 128 == 0:
                prior.guard(self.deadline, "literal premise audit CPU reserve")
            coefficients, rhs = self.row(key, {})
            columns, sign, bound = model.coefficients(key, budgets)
            if coefficients != dict.fromkeys(columns, sign) or rhs != bound:
                raise ValueError("SAT and independently reconstructed premises disagree")
        return {"rows": len(keys), "origin_queries": self.blocked.cache_info().currsize}


def try_exact_branch(model, budgets, access, deadline):
    engine = BranchProjection(model, budgets, deadline)
    candidate, proof = engine.solve_node({})
    if candidate is not None or not proof:
        raise ValueError("Weighted branch proof and Boolean membership result disagree")
    counts = Counter()
    access.verify(proof, {}, counts)
    return proof, dict(counts), dict(engine.stats)
