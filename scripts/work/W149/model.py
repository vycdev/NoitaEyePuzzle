"""Training-only feasibility and held-out profile queries for W149."""

import itertools
from collections import Counter
from time import process_time

import common as c
import phase_certify
import sat_search
from ortools.sat.python import cp_model
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195


def literals(labels, chart):
    return [row[value] for row, value in zip(labels, chart)]


def chart_from_model(labels, model):
    positive = {literal for literal in model if literal > 0}
    return tuple(next(cls for cls, var in enumerate(row) if var in positive) for row in labels)


def counts(triple, chart):
    classes = [chart[glyph] for glyph in triple]
    return tuple(classes.count(cls) for cls in range(3))


def search(solver, assumptions, deadline):
    try:
        return sat_search.ask(solver, assumptions, deadline)
    except sat_search.Capped:
        return None


def sat_outcome(answer):
    return {True: "sat", False: "unsat", None: "unknown"}[answer]


def solver_for(clauses):
    solver = Cadical195(bootstrap_with=clauses)
    solver.configure({"seed": 149})
    return solver


def phase_boolean(sizes, bodies, phase, deadline, hint=None):
    labels, clauses, _ = sat_search.model(sizes, bodies, phase)
    with solver_for(clauses) as solver:
        assumed = [] if hint is None else literals(labels, hint)
        answer = search(solver, assumed, deadline)
        if hint is not None and answer is False:
            raise RuntimeError("Training-legal finite chart contradicted by exact model")
        chart = chart_from_model(labels, solver.get_model()) if answer is True else None
        return sat_outcome(answer), chart, solver.accum_stats()


def projected_model(sizes, bodies, phase):
    """Project onto membership in class 2, retaining binary incoming/outgoing states."""
    nlabels = sum(sizes)
    clauses = []
    top = nlabels

    for body in bodies:
        top += 1
        incoming = top
        for start in range(phase, len(body) - 2, 3):
            cells = [x + 1 for x in body[start:start + 3]]
            top += 1
            outgoing = top
            for before, after in itertools.product((0, 1), repeat=2):
                escape = [-incoming if before else incoming, -outgoing if after else outgoing]
                required = 1 + before - after
                for excess in itertools.combinations(cells, required + 1):
                    clauses.append(escape + [-x for x in excess])
                for deficit in itertools.combinations(cells, 4 - required):
                    clauses.append(escape + list(deficit))
            incoming = outgoing

    balance = CardEnc.equals(list(range(1, nlabels + 1)), bound=sizes[2], top_id=top,
                             encoding=EncType.seqcounter)
    return clauses + balance.clauses


def phase_projected(sizes, bodies, phase, deadline):
    clauses = projected_model(sizes, bodies, phase)
    with solver_for(clauses) as solver:
        answer = search(solver, [], deadline)
        positive = set(solver.get_model()) if answer is True else ()
        membership = [i for i in range(sum(sizes)) if i + 1 in positive]
        return sat_outcome(answer), membership, solver.accum_stats()


def phase_count_state(sizes, bodies, phase, deadline):
    model, glyphs = phase_certify.phase_model(sizes, bodies, phase)
    remaining = deadline - process_time()
    if remaining <= 0:
        return "unknown", None, {}
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 10407
    solver.parameters.max_time_in_seconds = remaining
    status = solver.solve(model)
    stats = {"branches": solver.num_branches, "conflicts": solver.num_conflicts}
    if process_time() >= deadline:
        return "unknown", None, stats
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        chart = tuple(next(cls for cls, var in enumerate(row) if solver.value(var)) for row in glyphs)
        return "sat", chart, stats
    if status == cp_model.INFEASIBLE:
        return "unsat", None, stats
    if status == cp_model.UNKNOWN:
        return "unknown", None, stats
    raise RuntimeError(solver.response_stats())


def phase_decision(bodies, phase, hint, deadline):
    attempts = []
    stages = (("boolean", 2, phase_boolean), ("projection", 7, phase_projected),
              ("count_state", 9, phase_count_state))
    result, chart = "unknown", None
    for name, seconds, method in stages:
        start = process_time()
        if start >= deadline:
            break
        end = min(start + seconds, deadline)
        args = (c.SIZES, bodies, phase, end)
        status, witness, stats = method(*args, hint) if name == "boolean" else method(*args)
        row = {"method": name, "status": status, "cpu_seconds": process_time() - start, **stats}
        if name == "projection" and status == "sat":
            row["membership"] = witness
        attempts.append(row)
        if status == "unsat" or (status == "sat" and name != "projection"):
            result, chart = status, witness if status == "sat" else None
            break
    return {"phase": phase, "status": result, "chart": chart, "attempts": attempts}


def disagree_clauses(labels, triple, profile, activation):
    """Activation entails that the triplet's count differs from the profile."""
    assignments = itertools.product(range(3), repeat=len(set(triple)))
    glyphs = sorted(set(triple))
    multiplicities = Counter(triple)
    result = []
    for assignment in assignments:
        observed = [0, 0, 0]
        for glyph, cls in zip(glyphs, assignment):
            observed[cls] += multiplicities[glyph]
        if tuple(observed) == profile:
            result.append([-activation, *(-labels[glyph][cls] for glyph, cls in zip(glyphs, assignment))])
    return result


def certify(sizes, bodies, phase, multisets, deadline, hint=None):
    """Resolve grouped changes without imposing any holdout legality constraints."""
    labels, clauses, top = sat_search.model(sizes, bodies, phase)
    triples = sorted(set(map(tuple, multisets)))
    base = {"phase": phase, "multisets": len(triples), "chart": None,
            "batches": [], "certified": [], "disputed": [], "unresolved": list(range(len(triples)))}
    with solver_for(clauses) as solver:
        assumed = [] if hint is None else literals(labels, hint)
        answer = search(solver, assumed, deadline)
        base["training_status"] = sat_outcome(answer)
        if answer is not True:
            if answer is False and hint is not None:
                raise RuntimeError("Exact hint failed its training replay")
            return base

        chart = chart_from_model(labels, solver.get_model())
        base["chart"] = chart
        forecast = [counts(triple, chart) for triple in triples]
        activations = dict(enumerate(range(top + 1, top + 1 + len(triples))))
        for i, triple in enumerate(triples):
            solver.append_formula(disagree_clauses(labels, triple, forecast[i], activations[i]))
        unresolved = set(range(len(triples)))

        while unresolved:
            scope = top + len(triples) + 1 + len(base["batches"])
            solver.add_clause([-scope, *(activations[i] for i in sorted(unresolved))])
            answer = search(solver, [scope], deadline)
            row = {"status": sat_outcome(answer), "queried": sorted(unresolved)}
            base["batches"].append(row)
            if answer is False:
                base["certified"] = sorted(unresolved)
                unresolved.clear()
            elif answer is True:
                alternate = chart_from_model(labels, solver.get_model())
                different = {i for i in unresolved if counts(triples[i], alternate) != forecast[i]}
                assert different
                row.update(chart=alternate, different=sorted(different))
                base["disputed"].extend(sorted(different))
                unresolved -= different
            else:
                break
        base["unresolved"] = sorted(unresolved)
        base["stats"] = solver.accum_stats()
        return base
