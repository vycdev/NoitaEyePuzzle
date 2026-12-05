"""Literal small oracles and independent packet/witness/certificate replay."""

from collections import Counter
from itertools import combinations, pairwise, product
from random import Random
from time import process_time

from pysat.solvers import Minisat22

from cohort import valid_packet
from coupled import build, class_zero_cuts, decode, scope
from full_links import assemble_links
from lift import filter_radius, proof_check, reference
from packets316 import ANCHOR, LABELS, dump, utc
from run316 import choose_candidates
from verify316 import check_witness_arm, literal, profiles_for, streaming_tapes


def binary_segment(tape, chart, color):
    for first in (0, 1):
        hand = first
        for triple in tape:
            hand += 1 - sum(chart[g] == color for g in triple)
            if hand not in (0, 1):
                break
        else:
            return True
    return False


def binary_options(tape, chart, colors=(0, 1, 2)):
    options = []
    for cut in (None, *range(1, len(tape))):
        parts = (tape,) if cut is None else (tape[:cut], tape[cut:])
        if all(binary_segment(run, chart, c) for run in parts for c in colors):
            options.append(cut)
    return options


def legal_relaxation(tapes, candidate):
    chart = dict(candidate["chart"])
    return all(cut in binary_options(dict(panel)[phase], chart)
               for panel, phase, cut in zip(tapes, candidate["phases"], candidate["cuts"], strict=True))


def qualify(path):
    rng = Random(334001)
    labels = tuple(range(5))
    charts = [dict(enumerate((0, *tail))) for tail in product(range(3), repeat=4) if set(tail) >= {1, 2}]
    members = [(0, *group) for n in range(3) for group in combinations(labels[1:], n)]
    counts = Counter()
    for n in range(60):
        bodies = []
        for _ in range(3):
            body = [rng.choice(labels)]
            for _ in range(rng.randrange(9, 24)):
                body.append(rng.choice([g for g in labels if g != body[-1]]))
            bodies.append(body)
        phases = ((0,), (0, 1, 2), (0, 1, 2))
        tapes = streaming_tapes(bodies, phases, trim=0)
        for panel in tapes:
            for _, tape in panel:
                for chart in charts:
                    class0 = [sum(chart[g] == 0 for g in triple) for triple in tape]
                    if list(class_zero_cuts(class0)) != binary_options(tape, chart, (0,)):
                        raise ValueError("a class-zero cut interval disagreed with literal entries")
                    counts["class_0_cut_domains"] += 1
        pair = (n % 3, n // 3 % 3)
        tapes = scope(tapes, pair) if n % 2 else tapes
        expected = {}
        for chart in charts:
            full = all(any(literal(profiles_for(tape, chart, 3), 3) for _, tape in panel) for panel in tapes)
            relaxed = all(any(binary_options(tape, chart) for _, tape in panel) for panel in tapes)
            if full and not relaxed:
                raise ValueError("the coupled relaxation removed a feasible chart")
            expected[tuple(chart.values())] = full, relaxed
            counts["literal_full_charts"] += full
            counts["literal_relaxed_charts"] += relaxed
        baseline = assemble_links(tapes, labels, anchor=0)
        with Minisat22(bootstrap_with=baseline.clauses) as kernel:
            for chart in charts:
                if kernel.solve(assumptions=baseline.assumptions(chart)) != expected[tuple(chart.values())][0]:
                    raise ValueError("the baseline differed from tiny full-chart exhaustion")
                counts["baseline_fixed_charts"] += 1
        for group in members:
            formula = build(tapes, set(group), labels, anchor=0)
            compatible = [chart for chart in charts if {g for g, c in chart.items() if not c} == set(group)]
            with Minisat22(bootstrap_with=formula.clauses) as kernel:
                expected_sat = any(expected[tuple(chart.values())][1] for chart in compatible)
                if kernel.solve() != expected_sat:
                    raise ValueError("the coupled kernel differed from tiny membership exhaustion")
                counts["coupled_memberships"] += 1
                if expected_sat:
                    result = decode(formula, kernel.get_model())
                    if not legal_relaxation(tapes, result):
                        raise ValueError("a coupled kernel result did not have shared physical cuts")
                    counts["replayed_relaxation_models"] += 1
                for chart in compatible:
                    if kernel.solve(assumptions=formula.assumptions(chart)) != expected[tuple(chart.values())][1]:
                        raise ValueError("the coupled kernel differed from tiny chart/cut exhaustion")
                    counts["coupled_fixed_charts"] += 1

    tri_chart = {0: 0, 1: 1, 2: 2}
    cut_trap = [(0, 2, 0), (0, 1, 0), (2, 0, 2)]
    # The third triplet omits class 1. Use a class-1 double instead so class 2
    # is missing twice and its required boundary differs from class 0's.
    cut_trap[-1] = (1, 0, 1)
    cut_domains = [binary_options(cut_trap, tri_chart, (c,)) for c in range(3)]
    if not all(cut_domains) or set.intersection(*(set(d) for d in cut_domains)):
        raise ValueError("shared-cut trap did not distinguish separate and shared cuts")
    relaxed_only = [(0, 2, 0), (2, 1, 2), (1, 0, 1)]
    if not binary_options(relaxed_only, tri_chart) or literal(profiles_for(relaxed_only, tri_chart, 3), 3):
        raise ValueError("the relaxation-only trap was not strict")
    chart = {0: 0, 1: 1, 2: 2, 3: 0, 4: 1}
    for draw in range(1, 2001):
        body = [rng.choice(labels)]
        for _ in range(rng.randrange(12, 27)):
            body.append(rng.choice([g for g in labels if g != body[-1]]))
        options, = streaming_tapes([body], ((0, 1, 2),), trim=0)
        phase_domains = [{p for p, tape in options if binary_options(tape, chart, (c,))} for c in range(3)]
        if all(phase_domains) and not set.intersection(*phase_domains):
            break
    else:
        raise ValueError("no distinct shared-phase trap in the fixed menu")
    traps = [(cut_trap, tri_chart, False), (relaxed_only, tri_chart, True)]
    for tape, partition, sat in traps:
        label_set = tuple(partition)
        formula = build([((0, tape),)], {0}, label_set, anchor=0)
        with Minisat22(bootstrap_with=formula.clauses) as kernel:
            if kernel.solve(assumptions=formula.assumptions(partition)) != sat:
                raise ValueError("trap formula returned a wrong result")
    formula = build([options], {0, 3}, labels, anchor=0)
    with Minisat22(bootstrap_with=formula.clauses) as kernel:
        if kernel.solve(assumptions=formula.assumptions(chart)):
            raise ValueError("phase trap allowed one phase per color")
    neighbor_tape = [((0, [(0, 1, 0), (1, 2, 1)]),)]
    for origin, expected_sat in (({0, 1, 2}, False), ({0}, True)):
        formula = build(neighbor_tape, origin, (0, 1, 2), anchor=0)
        with Minisat22(bootstrap_with=formula.clauses) as kernel:
            if kernel.solve() != expected_sat:
                raise ValueError("radius-two neighboring membership trap failed")
    details = {"utc": utc(), "counts": counts, "seed": 334001, "tiny_packets": 60,
               "cut_trap": {"tape": cut_trap, "domains": cut_domains},
               "phase_trap": {"body": body, "domains": [sorted(d) for d in phase_domains], "draw": draw},
               "relaxation_only": relaxed_only, "radius_two_neighbor": neighbor_tape}
    dump(path, details)
    return details


def audit_packet(packet, result, methods):
    tapes = streaming_tapes(packet["bodies"])
    if not valid_packet(packet["bodies"]):
        raise ValueError("audited packet failed the public synthetic framing")
    ranked = choose_candidates(result["proposals"])
    stats, counts = {}, Counter()
    for method in methods:
        raw = result[method]
        stats[method] = check_witness_arm("unsplit", tapes, dict(raw, rows=result["proposals"]))
        if [row["slot"] for row in raw["lifts"]] != [slot for slot, _, _ in ranked[:len(raw["lifts"])]]:
            raise ValueError("the lift escaped the ranked center list")
        for row, (_, pair, center) in zip(raw["lifts"], ranked):
            if tuple(row["pair"]) != pair:
                raise ValueError("the lift escaped its nominated pair")
            if row.get("census") != "CHECKED":
                if row["status"] == "RADIUS_PRUNED":
                    raise ValueError("unchecked radius removal")
                continue
            origin = reference(center)
            census = filter_radius(tapes, pair, origin)
            if [(list(flips), list(masks)) for flips, masks in census] != [tuple(x) for x in row["survivors"]]:
                raise ValueError("independently framed radius survivors changed")
            counts["censuses"] += 1
            counts["memberships"] += 3404
            counts["class_0_survivors"] += len(census)
            allowed = dict(census)
            omitted = set()
            for query in row["queries"]:
                flips = tuple(query["flips"])
                if flips not in allowed:
                    raise ValueError("coupled query left the enumerated memberships")
                framed = scope(tapes, pair)
                if query.get("model"):
                    result_ = query["model"]
                    if reference(result_) != origin ^ set(flips) or not legal_relaxation(framed, result_):
                        raise ValueError("the relaxed result did not reproduce its shared physical phases/cuts")
                    exact = all(cut in literal(profiles_for(dict(panel)[phase], dict(result_["chart"]), 3), 3)
                                for panel, phase, cut in zip(framed, result_["phases"], result_["cuts"], strict=True))
                    if exact != query["exact_trace"]:
                        raise ValueError("direct enumeration disagreed with the warm-model check")
                    counts["coupled_models"] += 1
                    counts["models_already_one_hot"] += exact
                if query.get("check", {}).get("status") == "UNSAT":
                    formula = build(framed, origin ^ set(flips))
                    proof = proof_check(formula, query, process_time() + 60)
                    if proof["status"] != "UNSAT":
                        raise ValueError("a used certificate did not replay")
                    omitted.add(flips)
                    counts["coupled_unsat"] += 1
                    counts["replayed_RUP_additions"] += proof["verified_additions"]
            if omitted != {tuple(f) for f in row["removed"]}:
                raise ValueError("membership was removed without a checked proof")
            kept = allowed.keys() - omitted
            if (row["status"] == "RADIUS_PRUNED") != (not kept):
                raise ValueError("the radius prune did not cover every membership")
            if raw["full"] and raw["full"]["slot"] == row["slot"]:
                selected = raw["full"]["witness"]
                flips = tuple(sorted(origin ^ reference(selected)))
                if flips not in kept:
                    raise ValueError("full witness was outside the certified survivor list")
                for phase, options, mask in zip(selected["phases"], scope(tapes, pair), allowed[flips], strict=True):
                    if phase not in {p for j, (p, _) in enumerate(options) if 1 << j & mask}:
                        raise ValueError("full witness was outside its class-0 phase support")
            counts["radius_prunes"] += not kept
            counts["radius_prunes_requiring_coupling"] += bool(census) and not kept
    return {"methods": stats, "filter": counts}
