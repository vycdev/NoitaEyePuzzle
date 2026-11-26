"""Drift bounds and a shared reader-bank checker for the Noita deck puzzle."""

from collections import defaultdict
from ctypes import CDLL, POINTER, c_int, c_ubyte, c_uint64
from dataclasses import dataclass
from functools import cache
from itertools import combinations, islice
from time import process_time
import subprocess

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from dr1810_data import BANK_SIZE, N, ROOT, WORK, pulls
from dr1810_sat import bank_clauses, position

CODE = {None: "C", True: "F", False: "I"}
TOY_DECISION = 3.0
NATIVE = WORK / "paths.dylib"


def build():
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(ROOT / "scripts/dr1810_paths.cpp"), "-o", str(NATIVE)],
                   check=True, timeout=60)


@cache
def native():
    lib = CDLL(str(NATIVE))
    lib.dr_paths.argtypes = [c_int, c_int, c_int, POINTER(c_ubyte), *(POINTER(c_uint64),) * 4]
    lib.dr_paths.restype = None
    return lib


def set_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def invert(row):
    result = [0] * len(row)
    for i, p in enumerate(row):
        result[p] = i
    return result


def rotate(mask, shift, n):
    shift %= n
    return ((mask << shift) | (mask >> (n - shift))) & ((1 << n) - 1)


def mask_of(sites):
    return sum(1 << r for r in set(sites))


def signed(x, n):
    return (x + n // 2) % n - n // 2


@cache
def actions(rule, n):
    return [invert(row) for row in pulls(rule, n)]


def increments(rule, n, unread):
    return sorted({signed(q - p + 1, n) for p, q in enumerate(actions(rule, n)[0])
                   if p or not unread})


def drift_table(rule, n, steps, unread):
    """Sumset of one-clock drift. Any actual path is a member by induction."""
    delta = increments(rule, n, unread)
    result = [1]
    for _ in range(steps):
        value = 0
        for x in delta:
            value |= rotate(result[-1], x, n)
        result.append(value)
    return result


@dataclass
class Tables:
    rule: str
    n: int
    span: int
    legal: int
    same: list
    different: list
    fork_same: list
    fork_different: list
    different_gaps: list
    fork_different_options: list


def tables(rule, n, span, unread_only=True):
    dst = (c_ubyte * n)(*actions(rule, n)[0])
    lengths = [span, span, span * span, span * span]
    arrays = [(c_uint64 * (2 * length))() for length in lengths]
    native().dr_paths(n, span, int(unread_only), dst, *arrays)
    result = [[a[i] | a[i + 1] << 64 for i in range(0, len(a), 2)] for a in arrays]
    legal = ((1 << n) - 1) ^ (2 | (1 << (n - 1)))
    different_gaps = [(g, allowed) for g, allowed in enumerate(result[1])
                      if g and allowed != legal]
    fork_different_options = [
        [(h, allowed) for h, allowed in enumerate(result[3][g * span:(g + 1) * span])
         if allowed != legal] for g in range(span)
    ]
    return Tables(rule, n, span, legal, *result, different_gaps, fork_different_options)


def node_map(cipher, tier):
    """Same observed prefix implies the same physical history in Tier B."""
    children = {}
    places = []
    paths = []
    for i, body in enumerate(cipher):
        current = -1
        path = []
        for t, glyph in enumerate(body):
            edge = (current, glyph) if tier == "B" else (i, t)
            if edge not in children:
                children[edge] = len(places)
                places.append((i, t))
            current = children[edge]
            path.append(current)
        paths.append(path)
    return paths, places


@dataclass(frozen=True)
class Arc:
    first: int
    last: int
    allowed: int
    reason: tuple

    def positions(self):
        left, t, right, u, fork = self.reason
        if left == right:
            return {(left, q) for q in range(t, u + 1)}
        # The shared prefix justifies the common pre-read deck at the fork.
        return ({(left, q) for q in range(t + 1)} |
                {(right, q) for q in range(u + 1)})


class BudgetReached(Exception):
    pass


def arcs_for(cipher, tier, table, deadline=float("inf")):
    paths, places = node_map(cipher, tier)
    arcs = {}

    def add(left, t, right, u, fork, allowed):
        if allowed == table.legal:
            return
        a, b = paths[left][t], paths[right][u]
        arc = Arc(a, b, allowed, (left, t, right, u, fork))
        key = (a, b, allowed)
        # Choose the shortest source certificate if a shared prefix produced
        # the same relation more than once.
        old = arcs.get(key)
        if old is None or len(arc.positions()) < len(old.positions()):
            arcs[key] = arc

    for i, body in enumerate(cipher):
        latest = {}
        for u, glyph in enumerate(body):
            if process_time() >= deadline:
                raise BudgetReached
            # Consecutive returns compose the clock-only drift bounds
            # for all nonconsecutive returns of the same glyph.
            if glyph in latest:
                t = latest[glyph]
                add(i, t, i, u, -1, table.same[u - t])
            for gap, allowed in table.different_gaps:
                t = u - gap
                if t < 0:
                    break
                other = body[t]
                if other != glyph and latest[other] == t:
                    add(i, t, i, u, -1, allowed)
            latest[glyph] = u

    if tier == "B":
        for i, j in combinations(range(len(cipher)), 2):
            if process_time() >= deadline:
                raise BudgetReached
            first, last = cipher[i], cipher[j]
            fork = next((t for t, (g, h) in enumerate(zip(first, last)) if g != h),
                        min(len(first), len(last)))
            if fork == min(len(first), len(last)):
                continue
            hits = []
            for body in (first, last):
                first_hit = {}
                for t in range(fork, len(body)):
                    first_hit.setdefault(body[t], t)
                hits.append(first_hit)
            for glyph, t in hits[0].items():
                if glyph in hits[1]:
                    u = hits[1][glyph]
                    options = table.fork_same[(t - fork) * table.span + u - fork]
                    add(i, t, j, u, fork, options)
            for left, right, own, other in ((i, j, hits[0], hits[1]), (j, i, hits[1], hits[0])):
                for glyph, t in own.items():
                    stop = other.get(glyph, len(cipher[right])) - fork
                    for h, allowed in table.fork_different_options[t - fork]:
                        if h >= stop:
                            break
                        add(left, t, right, h + fork, fork, allowed)

    return list(arcs.values()), places


def load_solver(solver, clauses, deadline):
    pending = iter(clauses)
    while process_time() < deadline:
        batch = list(islice(pending, 1024))
        if not batch:
            return
        solver.append_formula(batch)
    raise BudgetReached


def solve_limited(solver, deadline, assumptions=()):
    while process_time() < deadline:
        solver.conf_budget(100)
        verdict = solver.solve_limited(assumptions=list(assumptions))
        if verdict is not None and process_time() < deadline:
            return verdict
    raise BudgetReached


def proof_positions(arcs):
    positions = set().union(*(arc.positions() for arc in arcs))
    by_node = defaultdict(set)
    for a in arcs:
        left, t, right, u, _ = a.reason
        by_node[a.first].add((left, t))
        by_node[a.last].add((right, u))
    for sites in by_node.values():
        if len({i for i, _ in sites}) > 1:
            for i, t in sites:
                positions.update((i, j) for j in range(t + 1))
    return sorted(positions)


def core_report(arcs, count, minimum):
    positions = proof_positions(arcs)
    return dict(kind="drift path" if len(arcs) == 1 else "joint drift and bank",
                positions=[position(*p, count) for p in positions],
                pair_constraints=len(arcs), minimum=minimum)


REVERSED_BYTE = bytes(int(f"{i:08b}"[::-1], 2) for i in range(256))


@cache
def reverse_mask(mask, n):
    width = (n + 7) // 8
    reversed_bits = int.from_bytes(mask.to_bytes(width, "little").translate(REVERSED_BYTE), "big")
    return ((reversed_bits >> (width * 8 - n)) << 1) & ((1 << n) - 1) | (mask & 1)


def short_core(arcs, table, deadline, all_cores):
    """Single paths, shared endpoints, and triangle inconsistency."""
    empty = [a for a in arcs if not a.allowed]
    if empty and not all_cores:
        return [empty[0]]
    best = min(([a] for a in empty), key=core_size, default=None)

    def improve(core):
        nonlocal best
        if best is None or core_size(core) < core_size(best):
            best = core
        return not all_cores

    adjacent = defaultdict(dict)
    for arc in arcs:
        if process_time() >= deadline:
            if best:
                return best
            raise BudgetReached
        a, b = arc.first, arc.last
        if a == b:
            if not arc.allowed & 1 and improve([arc]):
                return best
            continue
        forward = arc.allowed
        backward = reverse_mask(forward, table.n)
        for x, y, value in ((a, b, forward), (b, a, backward)):
            previous = adjacent[x].get(y)
            if previous is not None:
                combined = previous[0] & value
                if combined == previous[0]:
                    continue
                proof = [*previous[1], arc]
                if not combined and improve(proof):
                    return best
                adjacent[x][y] = combined, proof
            else:
                adjacent[x][y] = value, [arc]
    for middle, neighbors in adjacent.items():
        if process_time() >= deadline:
            if best:
                return best
            raise BudgetReached
        for a, c in combinations(neighbors, 2):
            x = adjacent[a][middle]
            y = neighbors[c]
            end = adjacent[a].get(c, (table.legal, []))
            # Even without a third observation arc, the first and last
            # readers must coexist in the same non-adjacent site bank.
            small, large = sorted((x[0], y[0]), key=int.bit_count)
            if not any(rotate(large, d, table.n) & end[0] for d in set_bits(small)):
                proof = list(dict.fromkeys([*x[1], *y[1], *end[1]]))
                if improve(proof):
                    return best
    return best


def core_size(arcs):
    return len(proof_positions(arcs)), proof_positions(arcs)


def drift_formula(arcs, n, k, selectors=None):
    bank, allocated, clauses = bank_clauses(n, k, adjacent=False)
    yield from clauses
    nodes = sorted({node for a in arcs for node in (a.first, a.last)})
    domains = {}
    for i, p in enumerate(nodes):
        values = list(range(allocated + 1, allocated + n + 1))
        allocated += n
        domains[p] = values
        yield values
        yield from ([-v, r] for v, r in zip(values, bank, strict=True))
        enc = CardEnc.atmost(values, bound=1, top_id=allocated, encoding=EncType.seqcounter)
        yield from enc.clauses
        allocated = enc.nv
        if i == 0:
            yield [values[0]]
    for arc in arcs:
        a, b = domains[arc.first], domains[arc.last]
        disabled = []
        if selectors is not None:
            allocated += 1
            selectors[allocated] = arc
            disabled = [-allocated]
        allowed = list(set_bits(arc.allowed))
        # Bank membership excludes cyclic neighbors independently. Encode
        # sparse relations by support clauses and dense ones by conflicts.
        if len(allowed) <= n // 2:
            for r in range(n):
                yield [*disabled, -a[r], *(b[(r + d) % n] for d in allowed)]
        else:
            denied = set_bits((((1 << n) - 1) ^ arc.allowed) & ~(2 | (1 << (n - 1))))
            for d in denied:
                yield from ([*disabled, -a[r], -b[(r + d) % n]] for r in range(n))


def sat_certificate(arcs, table, k, deadline, count):
    best = arcs
    minimum = "full joint proof with capped extraction"
    try:
        with Cadical195() as solver:
            selectors = {}
            load_solver(solver, drift_formula(arcs, table.n, k, selectors), deadline)
            assert not solve_limited(solver, deadline, selectors)
            chosen = sorted(solver.get_core(), key=lambda var: -len(selectors[var].positions()))
            best = [selectors[s] for s in chosen]
            minimum = "deletion-minimal pair set"
            for var in chosen.copy():
                trial = [s for s in chosen if s != var]
                try:
                    if not solve_limited(solver, min(deadline, process_time() + .40), trial):
                        chosen = sorted(solver.get_core())
                        best = [selectors[s] for s in chosen]
                except BudgetReached:
                    minimum = "SAT core with capped minimization"
                    if process_time() >= deadline:
                        break
    except BudgetReached:
        pass
    return core_report(best, count, minimum)


def endpoint_core(cipher, tier, table, deadline):
    """Look for a globally shortest, two-observation contradiction.

    Here every unobserved read may hit the focal card. Across messages
    the common initial deck is the only required history.
    """
    open_paths = tables(table.rule, table.n, table.span, unread_only=False)
    for i, body in enumerate(cipher):
        for t, glyph in enumerate(body):
            if process_time() >= deadline:
                return None
            for u in range(t + 1, len(body)):
                values = open_paths.same if glyph == body[u] else open_paths.different
                if not values[u - t]:
                    return (i, t), (i, u)
    if tier == "B":
        for i, j in combinations(range(len(cipher)), 2):
            for t, glyph in enumerate(cipher[i]):
                if process_time() >= deadline:
                    return None
                for u, other in enumerate(cipher[j]):
                    equal_table = open_paths.fork_same
                    diff_table = open_paths.fork_different
                    if glyph == other:
                        impossible = not equal_table[t * table.span + u]
                    else:
                        impossible = (not diff_table[t * table.span + u] or
                                      not diff_table[u * table.span + t])
                    if impossible:
                        return (i, t), (j, u)
    return None


def check(cipher, tier, table, cap, *, k=BANK_SIZE, core_cap=0, projection_only=False):
    start = process_time()
    deadline = start + cap
    result, core, count = None, None, 0
    try:
        arcs, _ = arcs_for(cipher, tier, table, deadline)
        count = len(arcs)
        short = short_core(arcs, table, deadline, all_cores=False)
        if short:
            result = False
        else:
            with Cadical195() as solver:
                load_solver(solver, drift_formula(arcs, table.n, k), deadline)
                result = solve_limited(solver, deadline)
        if result and table.n <= 11 and not projection_only:
            from dr1810_audit import exact_tiny_sat
            result = exact_tiny_sat(cipher, table.rule, tier, table.n, k, deadline=deadline)
    except BudgetReached:
        result = None
    used = round(process_time() - start, 6)
    if result is False and core_cap:
        core_start = process_time()
        core_deadline = core_start + core_cap
        endpoints = endpoint_core(cipher, tier, table, core_deadline)
        if endpoints:
            core = dict(kind="two endpoint drift contradiction",
                        positions=[position(*p, len(cipher)) for p in endpoints],
                        global_minimum_proven=True)
        elif short:
            best = short_core(arcs, table, core_deadline, all_cores=True) or short
            core = core_report(best, len(cipher), "shortest path or triangle certificate found")
            core["global_minimum_proven"] = len(core["positions"]) == 2
        else:
            core = sat_certificate(arcs, table, k, core_deadline, len(cipher))
            core["global_minimum_proven"] = len(core["positions"]) == 2
        core["cpu_seconds"] = round(process_time() - core_start, 6)
    return CODE[result], used, count, core
