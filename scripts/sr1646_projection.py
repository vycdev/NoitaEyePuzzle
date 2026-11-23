"""Tracked-position projection with guard-controlled physical rows."""
from dataclasses import dataclass
from itertools import combinations
import json

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minisat22

from ct1616_proof import canonical, digest, require


ARMS = {
    "independent_four": (False, 4),
    "shared_four": (True, 4),
    "shared_uncapped": (True, None),
}
PROOF_BYTES = 24 * 1024


@dataclass(frozen=True)
class Projection:
    n: int
    readers: tuple
    depths: tuple
    edges: tuple  # (parent, child, emitted glyph)
    glyphs: tuple
    observations: frozenset  # (node, glyph)
    guards: tuple  # (guard ID, tuple of directly tied child-edge pairs)


def partition(items, pairs):
    roots = dict.fromkeys(items)
    for item in roots:
        roots[item] = item

    def root(item):
        while roots[item] != item:
            item = roots[item]
        return item

    for a, b in pairs:
        x, y = root(a), root(b)
        roots[max(x, y)] = min(x, y)
    return {item: root(item) for item in roots}


def ties(problem, active):
    pairs = [pair for guard, equalities in problem.guards if guard in active for pair in equalities]
    return partition((child for _, child, _ in problem.edges), pairs)


def encode(problem, arm, active, check):
    """One-hot phases, with forward and inverse maps for tied rows.

    For a parent at depth d, both endpoint phases are translated by -(d+1)
    when indexing the post-advance physical row. The maps constrain only
    tracked arcs. Inverse consistency makes their union a partial bijection.
    """
    shared, cap = ARMS[arm]
    n = problem.n
    k = len(problem.glyphs)
    groups = ties(problem, active)
    members = {}
    for child, group in groups.items():
        members.setdefault(group, []).append(child)
    slots = {g: i for i, g in enumerate(problem.glyphs)}
    clauses = []
    top = len(problem.depths) * k * n

    def fresh(count):
        nonlocal top
        start = top + 1
        top += count
        return list(range(start, top + 1))

    def at_most(cells, bound):
        nonlocal top
        cnf = CardEnc.atmost(cells, bound=bound, top_id=top, encoding=EncType.seqcounter)
        top = max(top, cnf.nv)
        clauses.extend(cnf.clauses)

    def phase(node, slot, p):
        return (node * k + slot) * n + p + 1

    readers = [frozenset((r + d) % n for r in problem.readers) for d in problem.depths]
    for node in range(len(problem.depths)):
        check()
        for i, glyph in enumerate(problem.glyphs):
            domain = readers[node] if (node, glyph) in problem.observations else range(n)
            cells = [phase(node, i, p) for p in sorted(domain)]
            clauses.append(cells)
            at_most(cells, 1)
            if (node, glyph) in problem.observations:
                clauses.extend([-phase(node, i, p)] for p in range(n) if p not in domain)
        for p in range(n):
            clauses.extend([-a, -b] for a, b in combinations((phase(node, i, p) for i in range(k)), 2))

    by_child = {child: (parent, glyph) for parent, child, glyph in problem.edges}
    for group, children in members.items():
        if len(children) < 2:
            continue
        parent, glyph = by_child[group]
        for child in children[1:]:
            other, second = by_child[child]
            for r in problem.readers:
                a = phase(parent, slots[glyph], (r + problem.depths[parent]) % n)
                b = phase(other, slots[second], (r + problem.depths[other]) % n)
                clauses.extend(([-a, b], [a, -b]))

    paid, forward, inverse = {}, {}, {}
    bit_count = (n - 1).bit_length()

    def bits_of_site(node, slot, shift):
        digit = fresh(bit_count)
        for site in range(n):
            x = phase(node, slot, (site + shift) % n)
            clauses.extend([-x, v if (site >> bit) & 1 else -v] for bit, v in enumerate(digit))
        return digit

    for parent, child, _ in problem.edges:
        check()
        group = groups[child] if shared else child
        shift = problem.depths[child]
        if cap is not None and cap < n:
            if group not in paid:
                paid[group] = fresh(n)
                at_most(paid[group], cap)
            for s, guard in enumerate(paid[group]):
                p = (s + shift) % n
                for i in range(k):
                    a, b = phase(parent, i, p), phase(child, i, p)
                    clauses.extend(([guard, -a, b], [guard, a, -b]))
        if not shared or len(members[group]) == 1:
            continue
        if group not in forward:
            forward[group] = [fresh(bit_count) for _ in range(n)]
            inverse[group] = [fresh(bit_count) for _ in range(n)]
        for i in range(k):
            check()
            old = bits_of_site(parent, i, shift)
            new = bits_of_site(child, i, shift)
            for s in range(n):
                p = (s + shift) % n
                for gate, actual, mapped in ((phase(parent, i, p), new, forward[group][s]),
                                             (phase(child, i, p), old, inverse[group][s])):
                    for a, b in zip(actual, mapped, strict=True):
                        clauses.extend(([-gate, -a, b], [-gate, a, -b]))
    return clauses, top


def verify_positions(problem, arm, active, positions, check):
    """Complete physical permutations, then replay literal post-advance decks."""
    shared, cap = ARMS[arm]
    n, k = problem.n, len(problem.glyphs)
    require(len(positions) == len(problem.depths), "Missing position row")
    for row in positions:
        require(len(row) == k and len(set(row)) == k and
                all(type(p) is int and 0 <= p < n for p in row), "Invalid tracked positions")
    slots = {g: i for i, g in enumerate(problem.glyphs)}
    for node, glyph in problem.observations:
        require((positions[node][slots[glyph]] - problem.depths[node]) % n in problem.readers,
                "Observation falls outside floor readers")

    groups = ties(problem, active)
    readers, arcs, reverse, transports = {}, {}, {}, []
    for parent, child, emitted in problem.edges:
        check()
        reader = (positions[parent][slots[emitted]] - problem.depths[parent]) % n if child in {
            e for guard, pairs in problem.guards if guard in active for pair in pairs for e in pair
        } else None
        if reader is not None:
            require(readers.setdefault(groups[child], reader) == reader, "Tied emission readers differ")
        group = groups[child] if shared else child
        d = problem.depths[parent]
        before = [(p - d) % n for p in positions[parent]]
        after = [(p - problem.depths[child]) % n for p in positions[child]]
        f, inv = arcs.setdefault(group, {}), reverse.setdefault(group, {})
        for source, dest in zip(before, after, strict=True):
            advanced = n - 1 if source == 0 else source - 1
            require(f.setdefault(advanced, dest) == dest and inv.setdefault(dest, advanced) == advanced,
                    "Tracked union is not a physical partial bijection")
        transports.append((group, before, after))

    moves, peak = {}, 0
    for group, f in arcs.items():
        moved = {p for a, b in f.items() if a != b for p in (a, b)}
        require(cap is None or len(moved) <= cap, "Completed physical row exceeds cap")
        require(all(a not in moved for a, b in f.items() if a == b), "Stationary tracked arc is displaced")
        completed = dict(f)
        completed.update(zip(sorted(moved - f.keys()), sorted(moved - reverse[group].keys()), strict=True))
        push = [completed.get(p, p) for p in range(n)]
        require(sorted(push) == list(range(n)) and sum(p != q for p, q in enumerate(push)) == len(moved),
                "Row completion is not a permutation of claimed support")
        moves[group] = [push.index(q) for q in range(n)]  # literal gather table
        peak = max(peak, len(moved))
    for group, before, after in transports:
        check()
        deck = [-1] * n
        for i, site in enumerate(before):
            deck[site] = i
        fillers = iter(range(k, n))
        deck = [next(fillers) if g == -1 else g for g in deck]
        advanced = deck[1:] + deck[:1]
        output = [advanced[p] for p in moves[group]]
        require(all(output[q] == i for i, q in enumerate(after)), "Literal deck replay disagrees")
    return dict(peak_support=peak, completed_rows=len(moves), edges=len(problem.edges),
                readers=sorted(readers.items()), physical_rows_sha256=digest(moves))


def solve(problem, arm, active, check):
    clauses, top = encode(problem, arm, active, check)
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        while True:
            check()
            solver.conf_budget(100)
            solver.prop_budget(100_000)
            status = solver.solve_limited()
            if status is not None:
                break
        check()
        if status:
            model = {v for v in solver.get_model() if v > 0}
            n, k = problem.n, len(problem.glyphs)
            return dict(status="SAT", positions=[
                [next(p for p in range(n) if (node * k + i) * n + p + 1 in model) for i in range(k)]
                for node in range(len(problem.depths))
            ])
        trace = []
        size = 0
        for line in solver.get_proof() or []:
            check()
            tokens = line.split()
            if tokens[0] == "d":
                continue
            require(tokens[-1] == "0", "Malformed solver proof row")
            clause = list(map(int, tokens[:-1]))
            size += len(canonical(clause)) + 1
            if size > PROOF_BYTES:
                return dict(status="UNKNOWN", reason="proof size cap")
            trace.append(clause)
        if not trace or trace[-1]:
            trace.append([])
        return dict(status="UNSAT", proof=trace, cnf_sha256=digest(clauses),
                    variables=top, clauses=len(clauses))


def verify(problem, arm, active, result, check):
    result = json.loads(canonical(result))
    if result["status"] == "SAT":
        return verify_positions(problem, arm, active, result["positions"], check)
    if result["status"] == "UNKNOWN":
        return None
    require(result["status"] == "UNSAT", "Unexpected projection status")
    clauses, top = encode(problem, arm, active, check)
    require((result["cnf_sha256"], result["variables"], result["clauses"]) ==
            (digest(clauses), top, len(clauses)), "Refutation formula pin differs")
    trace = result["proof"]
    require(trace and trace[-1] == [] and all(trace[:-1]) and
            len(canonical(trace)) <= PROOF_BYTES + 4, "Malformed refutation")
    with Minisat22(bootstrap_with=clauses) as checker:
        for clause in trace:
            check()
            require(all(type(v) is int and 0 < abs(v) <= top for v in clause)
                    and len({abs(v) for v in clause}) == len(clause), "Malformed proof literal")
            consistent, _ = checker.propagate(assumptions=[-v for v in clause])
            require(not consistent, "Clause fails reverse unit propagation")
            checker.add_clause(clause)
    return dict(rup_rows=len(trace))


def checked(problem, arm, active, check):
    result = solve(problem, arm, active, check)
    result["checked"] = verify(problem, arm, active, result, check)
    return result
