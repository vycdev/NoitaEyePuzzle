"""Independent finite replays of the two synthetic capacity certificates."""

import argparse
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from replay import RESULTS, independent_panels, parse_csv, write


def unfilled_domains(panel, buckets):
    owner = {i: k for k, ix in enumerate(buckets) for i in ix}
    domains = [Counter(panel.tape[i] for i in ix) for ix in buckets]
    return owner, domains


def compare_digits(a, b, d, e):
    return a // (5 ** (2 - d)) % 5 == b // (5 ** (2 - e)) % 5


def consumption_dp(panel, buckets, locks):
    """Combine static compatible label pairs by their cumulative bucket demand."""
    owner, domains = unfilled_domains(panel, buckets)
    pairings = []
    for a, b, d, e in locks:
        first, second = owner[a], owner[b]
        assert first != second
        pairings.append([((first, x), (second, y))
                         for x, y in product(domains[first], domains[second])
                         if x != y and compare_digits(x, y, d, e)])
    tags = sorted({tag for schedule in pairings for pair in schedule for tag in pair})
    index = {tag: n for n, tag in enumerate(tags)}
    upper = [domains[k][value] for k, value in tags]
    states = {(0,) * len(tags)}
    counts = [1]
    for schedule in pairings:
        next_states = set()
        for state in states:
            for a, b in schedule:
                i, j = index[a], index[b]
                if state[i] < upper[i] and state[j] < upper[j]:
                    here = list(state)
                    here[i] += 1
                    here[j] += 1
                    next_states.add(tuple(here))
        counts.append(len(next_states))
        states = next_states
    return counts


def allocations(indices, domain):
    """All assignments to selected sites of one bucket, keeping event capacity."""
    remaining = domain.copy()

    def step(k, sofar):
        if k == len(indices):
            yield dict(zip(indices, sofar))
            return
        for label in sorted(remaining):
            if remaining[label]:
                remaining[label] -= 1
                yield from step(k + 1, sofar + [label])
                remaining[label] += 1

    return list(step(0, []))


def contact_totals(layout, edges):
    numerator = Fraction()
    hits = exposure = 0
    for a, b, d, e, prob, _ in edges:
        x, y = layout[a], layout[b]
        if x != y:
            agree = compare_digits(x, y, d, e)
            numerator += int(agree) - Fraction(prob)
            hits += agree
            exposure += 1
    return numerator, exposure, hits


def diagonal_bound(panel, buckets, edges):
    """Fix the lower row, then combine independent bucket reward profiles."""
    row_id = {i: r for i, (r, _, _) in enumerate(parse_csv()[panel.name])}
    owner, domains = unfilled_domains(panel, buckets)
    sites = {i for a, b, *_ in edges for i in (a, b)}
    last = max(row_id[i] for i in sites)
    fixed = {i for i in sites if row_id[i] == last or len(domains[owner[i]]) == 1}
    options = {
        g: allocations(sorted(set(bucket) & sites), domains[g])
        for g, bucket in enumerate(buckets) if set(bucket) & sites
    }
    assert all(max(domains[g].values()) == 1 for g in options)
    fixed_groups = {owner[i] for i in fixed}
    assert all(not set(ix).intersection(sites - fixed) for g, ix in enumerate(buckets) if g in fixed_groups)
    graph = defaultdict(list)
    for edge in edges:
        varying = {owner[i] for i in edge[:2] if i not in fixed}
        assert len(varying) <= 1
        g = next(iter(varying), None)
        graph[g].append(edge)
    best = None
    raw_max = 0
    fixed_choices = 0
    maximizers = 0

    def retain(table, exposure, numerator, count):
        if exposure not in table or numerator > table[exposure][0]:
            table[exposure] = numerator, count
        elif numerator == table[exposure][0]:
            table[exposure] = numerator, count + table[exposure][1]

    for fixed_group in product(*(options[g] for g in sorted(fixed_groups))):
        fixed_choices += 1
        layout = {i: v for ix in fixed_group for i, v in ix.items()}
        center, count, hits = contact_totals(layout, graph[None])
        totals = {count: (center, 1)}
        for g in sorted(set(options).difference(fixed_groups)):
            partial = {}
            local_max = 0
            for alt in options[g]:
                delta, extra, matched = contact_totals({**layout, **alt}, graph[g])
                retain(partial, extra, delta, 1)
                local_max = max(local_max, matched)
            hits += local_max
            merged = {}
            for (na, (sa, ca)), (nb, (sb, cb)) in product(totals.items(), partial.items()):
                retain(merged, na + nb, sa + sb, ca * cb)
            totals = merged
        for n, (val, count) in totals.items():
            if not n:
                continue
            score = val / n
            if best is None or score > best:
                best, maximizers = score, count
            elif score == best:
                maximizers += count
        raw_max = max(raw_max, hits)
    assignments = 1
    for alternatives in options.values():
        assignments *= len(alternatives)
    return best, raw_max, fixed_choices, maximizers, assignments


def main(utc):
    started = time.perf_counter()
    eye = json.loads((RESULTS / "eye.json").read_bytes())
    original = json.loads((RESULTS / "followups.json").read_bytes())
    margins = json.loads((RESULTS / "capacity.json").read_bytes())
    diagonal = json.loads((RESULTS / "diagonal_capacity.json").read_bytes())
    exact = json.loads((RESULTS / "exact_conditioning.json").read_bytes())
    panels = {p.name: p for p in independent_panels(eye)[0]}
    shapes = {p["panel"]: p for p in original["geometry"]}
    proof = []
    for r in margins["cases"]:
        panel = panels[r["panel"]]
        buckets = shapes[panel.name]["half_buckets"] if r["half_row"] else panel.buckets
        states = consumption_dp(panel, buckets, r["site_roles"])
        assert (states[-1] == 0) == (r["margin_result"]["status"] == "infeasible")
        proof.append({"panel": panel.name, "site_roles": r["site_roles"],
                      "search_states_by_lock": states})
    geom = shapes["E4"]
    maximum, hits, lower_arrangements, maximizers, total = diagonal_bound(
        panels["E4"], geom["half_buckets"], geom["diagonal_contacts"])
    assert diagonal["max_margin_score"] == str(maximum) and diagonal["max_margin_hit_count"] == hits
    assert not diagonal["capped"]
    assert maximizers == diagonal["tied_margin_assignments"] and total == diagonal["endpoint_assignments"]
    assert exact["arms"][1]["sample_panels"][6]["exact_acceptance"] == "1"
    write("replay_certificates", {"utc": utc, "schedules": proof, "diagonal_max_score": str(maximum),
                                 "diagonal_max_hits": hits, "enumerated_fixed_arrangements": lower_arrangements,
                                 "diagonal_maximizers": maximizers,
                                 "half_row_exact_upper_tail_at_maximum": str(Fraction(maximizers, total))},
          started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
