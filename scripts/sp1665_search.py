"""Split the stock L1249 known-prefix formula and test full practice-message replay."""

from collections import Counter, deque
from dataclasses import asdict, dataclass
from itertools import product
from math import log1p
from unittest.mock import patch

import sc1409_sat
from cg1426_pool import ProjectedModel
from fm1577_common import decrypt
from ft1578_worker import initialize
from sc1409_replay_sat import FALSE, TRUE

POLICY = {
    "top_letters": 4,
    "root_type_groups": 2,
    "root_support_groups": 2,
    "root_support_groups_without_types": 4,
    "max_root_support_per_letter": 2,
    "resplit_depth": 1,
    "root_conflicts": [256, 1024, 4096],
    "terminal_conflicts": [512, 2048, 4096],
    "decision_floor": 12000,
    "decision_factor": 2,
    "pilot_sample_s": 450,
    "pilot_cap_s": 900,
    "main_cap_s": 5400,
}


def prefix_case(case):
    from dataclasses import replace

    cuts = [body.index(None) if None in body else len(body) for body in case.crib]
    assert all(cut > 0 and all(x is None for x in body[cut:])
               for cut, body in zip(cuts, case.crib, strict=True))
    return replace(case, crib=[body[:cut] for cut, body in zip(cuts, case.crib, strict=True)],
                   ciphertext=[body[:cut] for body, cut in zip(case.ciphertext, cuts, strict=True)])


def stock(solver, case, root):
    """Read the stock type selectors without changing its clauses or variable order."""
    frozen = initialize()
    types = {}
    original = sc1409_sat.key_variables

    def collect(formula, instance, domains):
        guards = []
        count = formula.guarded_count

        def observe(choices, width, guard):
            guards.append((tuple(choices), width, guard))
            count(choices, width, guard)

        with patch.object(formula, "guarded_count", new=observe):
            names, moves = original(formula, instance, domains)
        pairs = iter(guards)
        for letter, move in enumerate(moves):
            if all(len(row) == 1 for row in move.forward):
                continue
            diagonal = tuple(-move.inverse[site].get((site + 1) % case.n, FALSE)
                             for site in range(case.n))
            a, b = next(pairs), next(pairs)
            assert a[:2] == (diagonal, 3) and b[:2] == (diagonal, 4)
            # Identity is the third arm of the stock exactly-one constraint.
            types[letter] = ((-a[2], -b[2]), (a[2],), (b[2],))
        assert next(pairs, None) is None
        return names, moves

    solver.configure({"seed": frozen.SEED})
    with patch.object(sc1409_sat, "key_variables", new=collect):
        pool = frozen.build(solver, case, root, "stock")
    solver.set_phases(pool.formula.phases)
    return pool, types


def extract(pool, packet, values):
    from kn25_1493_eager import decode

    key, pushes = decode(pool, values)
    solver_text = key.pop("plaintext")
    assert solver_text == pool.case.crib
    text = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    return key, pushes, text


@dataclass(frozen=True)
class Group:
    kind: str
    letter: int
    site: int | None
    arms: tuple
    gains: tuple


@dataclass
class Piece:
    path: tuple
    literals: tuple
    visits: int = 0
    status: str = "open"
    children: tuple = ()


class Partition:
    """Disjoint cubes over stock type selectors and moved-site arc literals."""

    def __init__(self, solver, pool, types, policy, guard):
        self.solver, self.pool, self.types = solver, pool, types
        self.policy, self.guard = policy, guard
        frequency = Counter(x for body in pool.case.crib for x in body)
        self.letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:policy["top_letters"]]
        self.pieces = {}
        self.plans = {}
        self.queue = deque()
        self.roots = []
        self.proofs = Counter()
        self.conflicts_by_depth = Counter()
        self.partition_seconds = None
        self.model_count = 0
        self.unreadable = 0
        self.active = None

    def propagate(self, assumptions):
        self.guard()
        result = self.solver.propagate(assumptions=list(assumptions))
        self.guard()
        return result

    def score(self, prefix, assigned, kind, letter, site, arms):
        gains = []
        for arm in arms:
            assert all(lit != FALSE for lit in arm)
            clean = tuple(lit for lit in arm if abs(lit) != TRUE)
            ok, trail = self.propagate(prefix + clean)
            gains.append(sum(abs(lit) not in assigned for lit in trail) if ok else None)
        if sum(gain is not None for gain in gains) < 2:
            return None
        return Group(kind, letter, site, arms, tuple(gains))

    def supports(self, prefix, assigned):
        scored = []
        for letter, site in product(self.letters, range(self.pool.n)):
            lit = self.pool.moves[letter].inverse[site].get((site + 1) % self.pool.n, FALSE)
            if abs(lit) == TRUE or abs(lit) in assigned:
                continue
            row = self.score(prefix, assigned, "support", letter, site, ((lit,), (-lit,)))
            if row is not None:
                scored.append(row)
        # Prefer branches that both propagate strongly. Ties follow observed
        # letter frequency, numeric letter and physical site.
        return sorted(scored, key=lambda row: (-sum(map(log1p, row.gains)),
                                              self.letters.index(row.letter), row.site))

    def plan(self, prefix, root):
        ok, trail = self.propagate(prefix)
        if not ok:
            return None
        assigned = {abs(lit) for lit in (*prefix, *trail)}
        if not root:
            return self.supports(prefix, assigned)[:1]
        types = []
        for letter in self.letters:
            arms = self.types.get(letter)
            if arms is None:
                continue
            row = self.score(prefix, assigned, "type", letter, None, arms)
            if row is not None:
                types.append(row)
            if len(types) == self.policy["root_type_groups"]:
                break
        limit = self.policy["root_support_groups" if types else "root_support_groups_without_types"]
        count, supports = Counter(), []
        for row in self.supports(prefix, assigned):
            if count[row.letter] < self.policy["max_root_support_per_letter"]:
                supports.append(row)
                count[row.letter] += 1
            if len(supports) == limit:
                break
        return types + supports

    def partition(self, parent=None):
        prefix = () if parent is None else parent.literals
        path = () if parent is None else parent.path
        plan = self.plan(prefix, parent is None)
        if plan is None:
            if parent is None:
                self.pieces[(0,)] = Piece((0,), (), status="propagation")
                self.roots = [(0,)]
            else:
                parent.status = "propagation"
            self.proofs["propagation"] += 1
            return
        if not plan and parent is not None:
            parent.status = "terminal"
            self.queue.append(parent.path)
            return

        def order(bits):
            gains = [row.gains[arm] for row, arm in zip(plan, bits, strict=True)]
            return -sum(log1p(gain or 0) for gain in gains), bits

        # Build all children before replacing the parent, so an interrupted
        # probe leaves an intact, resumable covering partition.
        children = []
        for index, bits in enumerate(sorted(product(*(range(len(row.arms)) for row in plan)), key=order)):
            literals = prefix + tuple(lit for row, arm in zip(plan, bits, strict=True) for lit in row.arms[arm])
            ok, _ = self.propagate(literals)
            children.append(Piece(path + (index,), literals, status="open" if ok else "propagation"))
        self.plans[path] = list(map(asdict, plan))
        for child in children:
            self.pieces[child.path] = child
            if child.status == "open":
                self.queue.append(child.path)
            else:
                self.proofs["propagation"] += 1
        paths = tuple(child.path for child in children)
        if parent is None:
            self.roots = list(paths)
        else:
            parent.status, parent.children = "split", paths

    def close(self, piece):
        core = set(self.solver.get_core() or ())
        assert core <= set(piece.literals)
        piece.status = "unsat"
        self.proofs["unsat"] += 1
        for path in self.queue:
            other = self.pieces[path]
            if other.status in {"open", "terminal"} and core.issubset(other.literals):
                other.status = "core"
                self.proofs["core"] += 1

    def visit(self, accept, interrupted=lambda: False):
        self.guard()
        while self.queue:
            piece = self.pieces[self.queue.popleft()]
            if piece.status in {"open", "terminal"}:
                break
        else:
            return False
        depth = len(piece.path) - 1
        can_split = depth < self.policy["resplit_depth"] and piece.status != "terminal"
        ladder = self.policy["root_conflicts" if can_split else "terminal_conflicts"]
        self.active = piece.path
        try:
            if can_split and piece.visits == len(ladder):
                self.partition(piece)
            else:
                self.solver.conf_budget(ladder[min(piece.visits, len(ladder) - 1)])
                self.solver.dec_budget(max(self.policy["decision_floor"],
                                           self.policy["decision_factor"] * self.pool.formula.variables))
                before = self.solver.accum_stats()["conflicts"]
                verdict = self.solver.solve_limited(assumptions=list(piece.literals))
                self.conflicts_by_depth[depth] += self.solver.accum_stats()["conflicts"] - before
                if not interrupted():
                    piece.visits += 1
                if verdict is False:
                    self.close(piece)
                elif verdict is True:
                    self.model_count += 1
                    if accept(piece):
                        piece.status = "solved"
                        return True
        finally:
            if piece.status in {"open", "terminal"} and piece.path not in self.queue:
                self.queue.append(piece.path)
            self.active = None
        return False

    def snapshot(self):
        negative = {"unsat", "propagation", "core"}

        def closed(path):
            piece = self.pieces[path]
            return piece.status in negative or (piece.status == "split" and all(map(closed, piece.children)))

        root_closed = sum(map(closed, self.roots))
        root_solved = sum(any(piece.status == "solved" and piece.path[:1] == path
                              for piece in self.pieces.values()) for path in self.roots)
        leaves = Counter(piece.status for piece in self.pieces.values() if piece.status != "split")
        return dict(root_total=len(self.roots), root_closed=root_closed, root_solved=root_solved,
                    root_open=len(self.roots) - root_closed - root_solved,
                    leaf_closed=sum(leaves[status] for status in negative),
                    leaf_open=leaves["open"] + leaves["terminal"], leaf_solved=leaves["solved"],
                    proofs=dict(self.proofs), resplits=sum(piece.status == "split" for piece in self.pieces.values()),
                    conflicts_by_depth=dict(self.conflicts_by_depth), prefix_models=self.model_count,
                    unreadable_prefix_models=self.unreadable)

    def frontier(self):
        return [asdict(self.pieces[path]) for path in self.queue
                if self.pieces[path].status in {"open", "terminal"}]


def model_values(solver):
    return ProjectedModel(sc1409_sat.FixedValues(solver))
