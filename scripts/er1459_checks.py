"""Finite filling-set, optimum and planted-witness tests for endpoint transport."""
from itertools import combinations
from random import Random
import sys

from ortools.sat.python import cp_model

from bt1440_checks import toy_case
from cf1453_data import verified
from er1459_inputs import config, path
from er1459_model import EndpointTail, cp_solver, endpoints, sources
from er1459_watch import WORK, awake
from sc1409_replay_io import parse, read, write
from te1444_checks import check_optimum, compact_projection
from te1444_model import CompactTail, cp_solver as tail_solver, deck_after
from te1444_pins import exterior, score_tail
from to1442_model import ROOT_SECONDS, Root, scoped, weights
from to1442_search import anchor, record

SEED = 145901
TOYS = 40


def output(tag):
    return WORK / "outputs" / f"check_{tag}.json"


def rooted(case, key, message, start, target):
    release = scoped(case, key, message, start)
    library = verified(config()["root"])
    root = Root(library)(release, target.with_suffix(""), ROOT_SECONDS)
    assert root["status"] == "ROOT_COMPLETE", root["status"]
    return release, root


def toys(target):
    reference = parse(verified(config()["cases"]["EN_a"]["solver_input"]))
    rng = Random(SEED)
    receipts, wrong = [], None
    for trial in range(TOYS):
        case, planted, brute, wrong_rows = toy_case(reference, rng, trial)
        message = rng.randrange(len(case.crib))
        line = planted["plaintext"][message]
        start = rng.randrange(1, len(line)) if len(case.crib) > 1 else 1
        mode = "SHUFFLED" if trial % 6 == 0 else "TAILOPT"
        scores = weights(case, mode)
        outside = exterior(planted["plaintext"], message, start)
        valid = {text[message][start:]: key for text, key in brute.items()
                 if exterior(text, message, start) == [tuple(x) for x in outside]}
        best = max(score_tail(scores, [*line[:start], *tail], start) for tail in valid)
        scoped_case, root = rooted(case, planted, message, start, target.with_name(f"toy_{trial:03}.json"))
        for fill_type, solver in ((EndpointTail, cp_solver), (CompactTail, tail_solver)):
            fill = fill_type(scoped_case, root, message, start, scores)
            compact_projection(fill, case, valid)
            check_optimum(fill, solver, case, message, start, scores, set(valid), best)
            if wrong is None and wrong_rows:
                assert solver(10).solve(fill.model) == cp_model.OPTIMAL
                fill.force_row(1, wrong_rows[0])
                assert solver(10).solve(fill.model) == cp_model.INFEASIBLE
        if wrong is None and wrong_rows:
            wrong = dict(trial=trial, letter=1, row=wrong_rows[0], status="INFEASIBLE in both")
        receipts.append(dict(trial=trial, mode=mode, message=message+1, start=start,
                             fillings=len(valid), optimum=best))
        print(f"toy {trial}: {len(valid)} legal fillings, exact optimum {best}", flush=True)
    assert wrong and max(r["fillings"] for r in receipts) > 1
    write(target, dict(status="PASS", seed=SEED, cases=receipts, wrong_legal_row=wrong,
                       distinct_fillings_summed=sum(r["fillings"] for r in receipts)))


def member(label, target):
    case = parse(path(label, "txt"))
    planted = read(WORK / "answers" / f"{label}.json")
    record(case, planted)
    prep = read(WORK / "outputs" / f"prepare_{label}.json")
    message = 0 if prep["blind_message"] is None else prep["blind_message"] - 1
    start = anchor(case, planted, message, "whole")
    scores = weights(case, "TAILOPT")
    scoped_case, root = rooted(case, planted, message, start, target)
    fill = EndpointTail(scoped_case, root, message, start, scores)
    fill.objective()
    count = fill.hint(planted)
    cp = cp_solver(60)
    cp.parameters.fix_variables_to_their_hinted_value = True
    assert cp.solve(fill.model) == cp_model.OPTIMAL, cp.response_stats()
    assert fill.extract(cp) == {k: planted[k] for k in ("q", "T", "plaintext")}
    correct = score_tail(scores, planted["plaintext"][message], start)
    assert abs(cp.objective_value - correct) < 1e-6
    write(target, dict(status="PASS", message=message+1, start=start, variables_fixed=count,
                       objective=correct, exact_messages=9, size=fill.size()))


def optimum(label, engine, target, deadline):
    case = parse(path(label, "txt"))
    seed = read(path(label, "leader.json"))["witness"]
    message = 7
    start = anchor(case, seed, message, 32)
    weights_table = weights(case, "TAILOPT")
    scoped_case, root = rooted(case, seed, message, start, target)
    fill_type = EndpointTail if engine == "endpoint" else CompactTail
    fill = fill_type(scoped_case, root, message, start, weights_table)
    fill.objective()
    fill.hint(seed)
    stats = dict(message=message+1, start=start, release=len(case.crib[message])-start,
                 engine=engine, status="BUILT", size=fill.size())
    write(target, stats)
    cp = (cp_solver if engine == "endpoint" else tail_solver)(deadline-awake()-3, log=True)
    # A single presolve pass is sufficient for the exact optimum comparison.
    cp.parameters.max_presolve_iterations = 1
    status = cp.solve(fill.model)
    stats.update(status=cp.status_name(status), seconds=cp.wall_time, bound=cp.best_objective_bound,
                 objective=None, certificate=None)
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        key = fill.extract(cp)
        witness = record(case, key)
        assert exterior(key["plaintext"], message, start) == exterior(seed["plaintext"], message, start)
        stats["objective"] = fill.score(key["plaintext"][message][start:])
        assert abs(cp.objective_value - stats["objective"]) < 1e-6
        dest = target.with_name(target.stem + "_certificate.json")
        write(dest, witness)
        stats["certificate"] = str(dest)
    write(target, stats)


def transport_equivalence(target):
    """Check each legal transport on distinct symbolic inputs at full size."""
    n = 29
    identity = list(range(n))

    def rows():
        yield identity
        for u, v, w in combinations(range(n), 3):
            for a, b in ((v, w), (w, v)):
                row = identity.copy()
                row[u], row[a], row[b] = a, b, u
                yield row
        for u, v, w, z in combinations(range(n), 4):
            for a, b, c in ((v, w, z), (w, v, z), (z, v, w)):
                row = identity.copy()
                row[u], row[a], row[b], row[c] = a, u, c, b
                yield row

    advanced = [*identity[1:], 0]
    counts = {0: 0, 1: 0, 2: 0}
    for row in rows():
        *sites, kind = endpoints(row)
        inputs = [advanced[site] if site != n else 0 for site in sites]
        after = advanced.copy()
        for position, glyph in zip(sites, sources(inputs, lambda a, b: a if kind == 1 else b), strict=True):
            if position != n:
                after[position] = glyph
        assert after == deck_after(identity, row, n)
        counts[kind] += 1
    assert tuple(counts.values()) == (1, 7308, 71253)
    write(target, dict(status="PASS", cards=n, identity=counts[0], three_cycles=counts[1],
                       two_disjoint_swaps=counts[2], checked=sum(counts.values())))


def equality(label, target, deadline):
    """Certify equal optimum even if the independent optimizer caps.

    Common domains and start deck, exact row permutation, equality carries,
    and unchanged emission give identical decks and letters by induction on
    each shared prefix. TAILENC domain projections cannot remove that trace:
    the emitted glyph occurs only at the emitting reader. The same integer
    bigram terms then give identical attainable values, including the maxima.
    """
    case = parse(path(label, "txt"))
    seed = read(path(label, "leader.json"))["witness"]
    message = 7
    start = anchor(case, seed, message, 32)
    scores = weights(case, "TAILOPT")
    scoped_case, root = rooted(case, seed, message, start, target)
    old = CompactTail(scoped_case, root, message, start, scores)
    new = EndpointTail(scoped_case, root, message, start, scores)
    assert old.paths == new.paths and old.path == new.path
    assert [old.domain(v) for v in old.q] == [new.domain(v) for v in new.q]
    assert [[old.domain(v) for v in row] for row in old.rows] == [
        [new.domain(v) for v in row] for row in new.rows]
    assert set(old.row_support) == set(new.row_support)
    assert old.case == new.case and old.bigrams == new.bigrams
    assert set(old.decks) == set(new.decks) and len(old.groups) == len(new.groups) == 32
    for method in ("objective", "extract", "score"):
        assert getattr(EndpointTail, method) is getattr(CompactTail, method)
    fixtures = {record(case, seed)["text_sha256"]: seed}
    results = {}
    for engine in ("endpoint", "tailenc"):
        trial = read(output(f"optimum_{label}_{engine}"))
        if trial.get("certificate"):
            hit = read(trial["certificate"])
            fixtures.setdefault(hit["text_sha256"], hit["witness"])
        results[engine] = dict(status=trial["status"], objective=trial.get("objective"), bound=trial.get("bound"))
    replays = {}
    for fill, solver in ((old, tail_solver), (new, cp_solver)):
        fill.objective()
        verified_values = {}
        for digest, key in fixtures.items():
            fill.hint(key)
            cp = solver(min(45, max(.01, deadline-awake()-2)))
            cp.parameters.fix_variables_to_their_hinted_value = True
            assert cp.solve(fill.model) == cp_model.OPTIMAL, cp.response_stats()
            assert fill.extract(cp) == {k: key[k] for k in ("q", "T", "plaintext")}
            verified_values[digest] = fill.score(key["plaintext"][message][start:])
            assert abs(cp.objective_value - verified_values[digest]) < 1e-6
        replays[type(fill).__name__] = verified_values
    assert replays["CompactTail"] == replays["EndpointTail"]
    proven = [r["objective"] for r in results.values() if r["status"] == "OPTIMAL"]
    assert len(set(proven)) <= 1
    if proven:
        assert max(replays["CompactTail"].values()) == proven[0]
    upper = [r["bound"] for r in results.values() if r["status"] in ("OPTIMAL", "FEASIBLE")]
    lower = max(replays["CompactTail"].values())
    assert not upper or lower <= min(upper)
    write(target, dict(status="PASS", message=message+1, start=start, release=32,
                       proof="Exact equality of objective attainable sets by shared legal row and "
                             "initial deck domains, endpoint-permutation identity on symbolic inputs, "
                             "and induction over the shared message-prefix paths. Fixed-witness checks "
                             "verify the same integer objective in both models.",
                       numeric_optimum=proven[0] if proven else None,
                       common_optimum_bounds=[lower, min(upper) if upper else None], optimization=results,
                       symbolic_transport=read(output("transport_equivalence")), replays=replays))


if __name__ == "__main__":
    mode, *args, deadline = sys.argv[1:]
    if mode == "toys":
        toys(output("toys"))
    elif mode == "member":
        member(args[0], output(f"member_{args[0]}"))
    elif mode == "optimum":
        label, engine = args
        optimum(label, engine, output(f"optimum_{label}_{engine}"), float(deadline))
    elif mode == "transport":
        transport_equivalence(output("transport_equivalence"))
    elif mode == "equality":
        equality(args[0], output(f"equality_{args[0]}"), float(deadline))
    else:
        raise ValueError(mode)
