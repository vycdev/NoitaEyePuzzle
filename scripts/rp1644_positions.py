"""Rotating-phase projection, completed witnesses and RUP proofs."""

from itertools import combinations
import json

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minisat22

from ct1616_proof import canonical, digest, require


PROOF_BYTES = 12 * 1024


def complete(n, before, after):
    """Extend the changed tracked arcs using only their endpoint phases."""
    arcs = {p: q for p, q in zip(before, after, strict=True) if p != q}
    affected = set(arcs) | set(arcs.values())
    added = zip(sorted(affected - arcs.keys()), sorted(affected - set(arcs.values())), strict=True)
    move = list(range(n))
    for p, q in [*arcs.items(), *added]:
        move[p] = q
    return move


def verify_positions(problem, witness, cap, check=lambda: None):
    n, glyphs = problem.n, problem.glyphs
    require(isinstance(witness, list) and len(witness) == len(problem.nodes), "Missing position row")
    positions = dict(zip(problem.nodes, witness, strict=True))
    for node, phases in positions.items():
        require(isinstance(phases, list) and len(phases) == len(glyphs) and
                all(type(p) is int and 0 <= p < n for p in phases) and len(set(phases)) == len(phases),
                "Malformed or colliding phases")
        for glyph, phase in zip(glyphs, phases, strict=True):
            allowed = problem.observations.get((node, glyph))
            require(allowed is None or phase in allowed, "Glyph outside its shifted reader bank")

    peak = 0
    for parent, child in problem.edges:
        check()
        before, after = positions[parent], positions[child]
        moved = [(p, q) for p, q in zip(before, after, strict=True) if p != q]
        support = {p for arc in moved for p in arc}
        require(cap is None or len(support) <= cap, "Witness exceeds the support cap")
        move = complete(n, before, after)
        # Check by transporting a complete literal deck. Untracked glyphs are
        # anonymous and can be assigned separately for each edge.
        deck = [-1] * n
        for i, phase in enumerate(before):
            deck[phase] = i
        anonymous = iter(range(len(glyphs), n))
        deck = [next(anonymous) if g == -1 else g for g in deck]
        require(sorted(move) == list(range(n)) and
                {p for p in range(n) if move[p] != p} == support, "Invalid single-edge completion")
        output = [-1] * n
        for p, q in enumerate(move):
            output[q] = deck[p]
        require(all(output[q] == i for i, q in enumerate(after)), "Completion fails physical transport")
        peak = max(peak, len(support))
    return dict(peak_support=peak, completed_edges=len(problem.edges))


def greedy(problem, cap):
    """Move each newly constrained glyph straight to an unused reader phase."""
    phases = {problem.nodes[0]: list(range(len(problem.glyphs)))}

    def place(node, before):
        result = before[:]
        needs = []
        for i, glyph in enumerate(problem.glyphs):
            domain = problem.observations.get((node, glyph))
            if domain is not None and before[i] not in domain:
                needs.append((i, domain))
        for i, domain in needs:
            free = domain.difference(result)
            if not free:
                return None
            result[i] = min(free)
        if cap is not None:
            support = {p for a, b in zip(before, result, strict=True) if a != b for p in (a, b)}
            if len(support) > cap:
                return None
        return result

    phases[problem.nodes[0]] = place(problem.nodes[0], phases[problem.nodes[0]])
    if phases[problem.nodes[0]] is None:
        return None
    for parent, child in problem.edges:
        phases[child] = place(child, phases[parent])
        if phases[child] is None:
            return None
    return [phases[node] for node in problem.nodes]


def formula(problem, cap, check):
    """One-hot phases. A guard per phase is shared by all glyphs on an edge."""
    n = problem.n
    k = len(problem.glyphs)
    bases = {node: index * k * n for index, node in enumerate(problem.nodes)}
    clauses = []
    top = len(problem.nodes) * k * n
    for node, base in bases.items():
        check()
        for i, glyph in enumerate(problem.glyphs):
            cells = list(range(base + i*n + 1, base + (i+1)*n + 1))
            domain = problem.observations.get((node, glyph))
            if domain is not None:
                clauses.extend([-cell] for phase, cell in enumerate(cells) if phase not in domain)
                cells = [cells[phase] for phase in sorted(domain)]
            clauses.append(cells)
            amo = CardEnc.atmost(cells, bound=1, top_id=top, encoding=EncType.seqcounter)
            clauses.extend(amo.clauses)
            top = max(top, amo.nv)
        for phase in range(n):
            columns = [base + i*n + phase + 1 for i in range(k)]
            clauses.extend([-a, -b] for a, b in combinations(columns, 2))
    if cap is not None:
        for parent, child in problem.edges:
            check()
            guards = list(range(top + 1, top + n + 1))
            top += n
            for i in range(k):
                old = bases[parent] + i*n + 1
                new = bases[child] + i*n + 1
                for p, guard in enumerate(guards):
                    clauses.append([guard, -(old + p), new + p])
                    clauses.append([guard, old + p, -(new + p)])
            bounded = CardEnc.atmost(guards, bound=cap, top_id=top, encoding=EncType.seqcounter)
            clauses.extend(bounded.clauses)
            top = max(top, bounded.nv)
    return clauses, bases, top


def solve(problem, cap, check, constructive=True):
    check()
    if constructive:
        witness = greedy(problem, cap)
        if witness is not None:
            return dict(status="SAT", positions=witness, method="constructive")
    clauses, bases, top = formula(problem, cap, check)
    n, k = problem.n, len(problem.glyphs)
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        while True:
            check()
            solver.conf_budget(128)
            solver.prop_budget(250_000)
            status = solver.solve_limited()
            if status is not None:
                break
        check()
        if status:
            positive = {v for v in solver.get_model() if v > 0}
            positions = [
                [next(p for p in range(n) if bases[node] + i*n + p + 1 in positive)
                 for i in range(k)] for node in problem.nodes
            ]
            return dict(status="SAT", positions=positions, method="SAT")

        trace = []
        size = 0
        for line in solver.get_proof() or []:
            check()
            cells = line.split()
            if cells[0] == "d":
                continue  # Keeping verified clauses makes RUP checks monotone.
            require(cells[-1] == "0", "Solver emitted a malformed proof row")
            clause = [int(v) for v in cells[:-1]]
            size += len(canonical(clause)) + 1
            if size > PROOF_BYTES:
                return dict(status="UNKNOWN", reason="compact refutation size cap")
            trace.append(clause)
        if not trace or trace[-1]:
            trace.append([])
        return dict(status="UNSAT", method="RUP", proof=trace, cnf_sha256=digest(clauses),
                    variables=top, clauses=len(clauses))


def verify(problem, cap, result, check):
    # Verify the serialized artifact, without using the generating solver's state.
    result = json.loads(canonical(result))
    if result["status"] == "SAT":
        return verify_positions(problem, result["positions"], cap, check)
    if result["status"] == "UNKNOWN":
        return None
    require(result["status"] == "UNSAT", "Unexpected result status")
    clauses, _, top = formula(problem, cap, check)
    require(result["cnf_sha256"] == digest(clauses) and result["variables"] == top
            and result["clauses"] == len(clauses), "Refutation CNF pin disagrees")
    trace = result["proof"]
    require(isinstance(trace, list) and trace and trace[-1] == [] and all(trace[:-1])
            and len(canonical(trace)) <= PROOF_BYTES + 4, "Malformed refutation")
    with Minisat22(bootstrap_with=clauses) as verifier:
        for clause in trace:
            check()
            require(isinstance(clause, list) and all(type(v) is int and 0 < abs(v) <= top for v in clause)
                    and len({abs(v) for v in clause}) == len(clause), "Corrupted proof literal")
            consistent, _ = verifier.propagate(assumptions=[-v for v in clause])
            require(not consistent, "Refutation addition fails reverse unit propagation")
            verifier.add_clause(clause)
    return {"rup_rows": len(trace)}
