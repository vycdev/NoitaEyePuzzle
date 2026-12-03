"""Audit shared-priority support and replay the clustered synthetic calibration."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from math import factorial, prod
from random import Random
from time import perf_counter

import geometry_power as power
import replay
import seam_transfer as main

SOURCE_SEED = 20261203169700
EXACT_CAP = 50_000


def chart_data(tapes, sites):
    data = []
    for site in sites:
        outside, flanks, left, _ = replay.window_context(tapes, site, 6)
        chart = replay.edges_outside(outside)
        data.append((flanks, chart, main.chart_groups(chart, left)))
    return data


def topological(edges):
    pending = set(edges) | {b for values in edges.values() for b in values}
    while pending:
        incoming = {b for a in pending for b in edges.get(a, ())}
        ready = pending - incoming
        if not ready:
            return False
        pending.difference_update(ready)
    return True


def reachability(edges):
    for first in edges:
        visited = set()
        frontier = set(edges[first])
        while frontier:
            if first in frontier:
                return False
            visited.update(frontier)
            frontier = {b for a in frontier for b in edges.get(a, ()) if b not in visited}
    return True


def target_support(sites, data):
    precedence = defaultdict(lambda: defaultdict(set))
    for site, (_, _, strata) in zip(sites, data):
        edges = precedence[site.legs[1].body]
        for group in strata:
            targets = [b for _, b in group]
            for a, b in zip(targets, targets[1:]):
                edges[a].add(b)
    result = {name: topological(edges) for name, edges in precedence.items()}
    assert result == {name: reachability(edges) for name, edges in precedence.items()}
    return all(result.values())


def reorder(chart, groups, ranks, verify=False):
    output = {}
    for group in groups:
        ascending = sorted(a for a, _ in group)
        relabel = sorted(ascending, key=ranks.__getitem__)
        output.update((a, chart[b]) for a, b in zip(ascending, relabel))
    if verify:
        target_ranks = {b: ranks[a] for a, b in chart.items()}
        assert output == main.reroute(groups, target_ranks)
    return output


def relative_partitions(families):
    parts = []
    for subset in families:
        parents = [old for old in parts if old & subset]
        union = set(subset).union(*parents)
        parts = [old for old in parts if old not in parents]
        parts.append(union)
    return sorted(tuple(sorted(part)) for part in parts)


def source_domains(sites, data):
    families = defaultdict(list)
    for site, (_, _, strata) in zip(sites, data):
        families[site.legs[0].body].extend({a for a, _ in group} for group in strata)
    return {body: relative_partitions(families[body]) for body in sorted(families)}


def sample_source_null(sites, groups, data, domains, seed):
    rng = Random(seed)
    scores = []
    for _ in range(399):
        ranks = {}
        for body, blocks in domains.items():
            ordered = sorted(a for block in blocks for a in block)
            rng.shuffle(ordered)
            ranks[body] = {a: i for i, a in enumerate(ordered)}
        values = [replay.direct_roles(flanks, reorder(chart, strata, ranks[site.legs[0].body], True))[0]
                  for site, (flanks, chart, strata) in zip(sites, data)]
        scores.append(power.stats(sites, groups, values)[:2])
    return scores


def exact_source_tables(sites, data, domains):
    scope_sizes = {name: prod(factorial(len(group)) for group in blocks)
                   for name, blocks in domains.items()}
    if max(scope_sizes.values()) > EXACT_CAP:
        return None, scope_sizes
    distributions = {}
    for body, blocks in domains.items():
        members = [i for i, site in enumerate(sites) if site.legs[0].body == body]
        tally = Counter()
        for parts in product(*(permutations(block) for block in blocks)):
            rank = {label: i for part in parts for i, label in enumerate(part)}
            # Ranks are compared only within a stratum, hence within one part.
            values = []
            for i in members:
                flanks, chart, strata = data[i]
                values.append(replay.direct_roles(flanks, reorder(chart, strata, rank))[0])
            tally[tuple(values)] += 1
        assert sum(tally.values()) == scope_sizes[body]
        distributions[body] = tally
    return distributions, scope_sizes


def hit_counts(table, idx, sign, threshold, grouped):
    counts = Counter()
    for scores, weight in table.items():
        n = sum(v is not None and sign * v[idx] >= threshold for v in scores)
        counts[min(n, 1 if grouped else 2)] += weight
    return counts


def exact_tail(tables, s, grouped):
    if s == replay.MISSING:
        return Fraction(1)
    if tables is None:
        return None
    train, first, second = (tables[name] for name in ("W1", "E4", "W4"))
    choices = Counter()
    for scores, count in train.items():
        assert len(scores) == 1
        options = {"P02": scores[0]} if scores[0] is not None else {}
        choice, _ = replay.winner(options)
        choices[choice] += count
    denominator = prod(sum(t.values()) for t in (train, first, second))
    above = 0
    for choice, n in choices.items():
        if choice is None:
            continue
        category, sign = choice
        idx = replay.CATEGORIES.index(category)
        a = hit_counts(first, idx, sign, s, grouped)
        b = hit_counts(second, idx, sign, s, grouped)
        above += n * sum(x * y for (i, x), (j, y) in product(a.items(), b.items()) if i + j >= 2)
    return Fraction(above, denominator)


def compare_tiny_exact_tails():
    rng = Random(20261203169795)
    pattern = (None, (0, 0, 0), (Fraction(1, 2), Fraction(-1, 4), Fraction(-1, 4)),
               (Fraction(-1, 2), 0, Fraction(1, 2)))
    checks = 0
    for _ in range(144):
        training = [(rng.choice(pattern),) for _ in range(3)]
        first = [tuple(rng.choices(pattern, k=3)) for _ in range(4)]
        second = [(rng.choice(pattern),) for _ in range(2)]
        tables = {name: Counter(deck) for name, deck in
                  zip(("W1", "E4", "W4"), (training, first, second))}
        for grouped in (False, True):
            threshold = rng.choice((replay.MISSING, Fraction(-1, 2), 0, Fraction(1, 2)))
            hits = 0
            for x, y, z in product(training, first, second):
                selected = replay.winner({"train": x[0]} if x[0] is not None else {})[0]
                values = []
                if selected:
                    category, sign = selected
                    col = replay.CATEGORIES.index(category)
                    for block in (y, z) if grouped else (y + z,):
                        available = [sign * s[col] for s in block if s is not None]
                        values.extend([max(available)] if grouped and available else available)
                score = sorted(values)[-2] if len(values) >= 2 else replay.MISSING
                hits += score >= threshold
            assert exact_tail(tables, threshold, grouped) == Fraction(hits, 24)
            checks += 1
    return checks


def audit_packet(bodies, geometry, passages, receipt, seed):
    tapes = {name: v.labels for name, v in bodies.items()}
    sites = [s for s in replay.sites_at(geometry, passages) if s.split != "crossed"]
    groups = replay.seam_components(sites)
    data = chart_data(tapes, sites)
    domains = source_domains(sites, data)
    ranking = {body: {a: a for block in blocks for a in block} for body, blocks in domains.items()}
    for site, (_, chart, strata) in zip(sites, data):
        assert reorder(chart, strata, ranking[site.legs[0].body]) == chart
    targets_ok = target_support(sites, data)
    scores = sample_source_null(sites, groups, data, domains, seed)
    exact, sizes = exact_source_tables(sites, data, domains)
    saved = {"target_null_realizable": targets_ok, "source_scope_sizes": sizes}
    for idx, label in enumerate(("original", "grouped")):
        current = receipt[label]
        s = Fraction(current["score"])
        p_displacement = Fraction(current["p"][0])
        p_arrow = Fraction(1 + sum(row[idx] >= s for row in scores), 400)
        p_exact = exact_tail(exact, s, idx == 1)
        p_exact_dx = Fraction(current["exact_displacement"])
        saved[label] = {
            "p": str(p_arrow),
            "exact_p": None if p_exact is None else str(p_exact),
            "call": s > 0 and max(p_displacement, p_arrow) <= Fraction(1, 20),
            "both_exact_call": None if p_exact is None else (
                s > 0 and max(p_exact_dx, p_exact) <= Fraction(1, 20)),
        }
    return saved


def run():
    start = perf_counter()
    finite_checks = compare_tiny_exact_tails()
    physical_receipt = json.loads((main.RESULTS / "eye.json").read_text())["physical"]
    geometry = power.physical_tables(physical_receipt)
    passages = power.interpret_passages(main.read_atlas())
    reference = json.loads((main.RESULTS / "geometry_power.json").read_text())
    tapes, physical, independent = replay.independent_inputs()
    eye_sites = [s for s in replay.sites_at(physical, independent) if s.split != "crossed"]
    actual_eye_support = target_support(eye_sites, chart_data(tapes, eye_sites))
    rng = Random(power.PACKET_SEED)
    cases = []
    for case in range(16):
        choice = main.SIGNS[case % len(main.SIGNS)]
        records = {}
        for arm, bodies in enumerate(power.make_packets(rng, physical_receipt, choice)):
            name = power.ARM_NAMES[arm]
            records[name] = audit_packet(bodies, geometry, passages,
                                         reference["cases"][case][name], SOURCE_SEED + 3 * case + arm)
        cases.append(records)
    arms = [arm for case in cases for arm in case.values()]
    summary = {
        "native_target_eye_reachable": actual_eye_support,
        "native_target_synthetic_reachable": sum(arm["target_null_realizable"] for arm in arms),
        "exact_source_packets": sum(all(n <= EXACT_CAP for n in arm["source_scope_sizes"].values())
                                    for arm in arms),
    }
    for mode in ("original", "grouped"):
        summary[mode] = {
            field: {name: sum(case[name][mode][field] is True for case in cases)
                    for name in power.ARM_NAMES}
            for field in ("call", "both_exact_call")
        }
    main.write("arrow_audit.json", {"summary": summary, "cases": cases,
                                   "exact_cap_per_body": EXACT_CAP,
                                   "finite_exact_tail_checks": finite_checks,
                                   "seconds": perf_counter() - start, "finished_utc": main.utc()})
    print(summary)


if __name__ == "__main__":
    run()
