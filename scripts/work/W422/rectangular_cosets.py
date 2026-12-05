"""Exhaust all subgroups for the forced-single-coset obstruction."""

from collections import defaultdict
from itertools import product
from math import gcd, prod
from time import process_time

from classify import RESULTS, load, store
from repair_audit import archive_eye
from smaller import action_prefix_forms, quotient_key, read_forms


def divisors(q):
    return [child for child in range(1, q + 1) if q % child == 0]


def profile(factors, forms):
    order = prod(factors)
    overfull = []
    for quotient in product(*(divisors(q) for q in factors)):
        capacity = order // prod(quotient)
        bins = defaultdict(list)
        for p, g in forms[factors[0]]:
            signature = tuple(quotient_key(forms[q][p, g], d) for q, d in zip(factors, quotient))
            bins[p, signature].append(g)
        for (panel, _), glyphs in bins.items():
            if len(glyphs) > capacity:
                overfull.append((quotient, capacity, panel, tuple(sorted(glyphs))))
    return sorted(overfull)


def qualify():
    factors = 2, 4
    sites = list(product(*(range(q) for q in factors)))
    def add(a, b):
        return tuple((x + y) % q for x, y, q in zip(a, b, factors))

    groups = []
    for bits in range(1 << len(sites)):
        chosen = {site for i, site in enumerate(sites) if bits & (1 << i)}
        if sites[0] in chosen and all(add(a, b) in chosen for a in chosen for b in chosen):
            groups.append(chosen)
    rectangles = [{site for site in sites if all(x % d == 0 for x, d in zip(site, quotient))}
                  for quotient in product(*(divisors(q) for q in factors))]
    assert len(groups) > len(rectangles) and all(chosen in groups for chosen in rectangles)
    checks = 0
    for a, b, c in product(rectangles, repeat=3):
        necessary = {add(add(x, y), z) for x, y, z in product(a, b, c)}
        assert necessary in rectangles
        for group in groups:
            if a | b | c <= group:
                assert necessary <= group
                checks += 1
    # dG in C2 × C4 cannot be {0} × C4; the full menu catches that coset.
    forms = {2: {(0, g): {} for g in range(5)},
             4: {(0, g): {v: 1 for v in range(1, g + 1)} for g in range(5)}}
    assert ((2, 1), 4, 0, tuple(range(5))) in profile(factors, forms)
    return {"group_subgroups": len(groups), "rectangular_subgroups": len(rectangles),
            "containing_group_checks": checks}


def run():
    began = process_time()
    controls = qualify()
    audit, _ = archive_eye()
    historical = load(RESULTS / "smaller.json")
    groups = [(int(order), tuple(factors)) for order, types in historical["groups"].items()
              for factors in types]
    keys = sorted({q for _, factors in groups for q in factors})
    total_queries = sum(prod(len(divisors(q)) for q in factors) for _, factors in groups)
    cases = []
    deadline = began + 100
    for row in historical["masks"]:
        mask = row["mask"]
        kept = set(audit.columns) - set(mask)
        forms = {q: read_forms(audit, kept, q, deadline)[0] for q in keys}
        known = {(n, tuple(factors)): reasons for n, factors, reasons in row["overloads"]}
        all_overloads, fresh = [], []
        for n, factors in groups:
            overfull = profile(factors, forms)
            if overfull:
                all_overloads.append((n, factors, overfull))
            if (n, factors) in known:
                for d, capacity, panel, names in known[n, factors]:
                    quotient = tuple(gcd(d, q) for q in factors)
                    assert (quotient, capacity, panel, tuple(names)) in overfull
            elif overfull:
                fresh.append((n, factors, overfull))
        cases.append({"mask": mask, "old_exclusions": len(known), "total_exclusions": len(all_overloads),
                      "additional_exclusions": fresh, "overloads": all_overloads})
    search_cpu = process_time() - began
    replay_deadline = process_time() + 90
    replayed = 0
    for index, row in enumerate(cases):
        expected = {(n, factors): overloads for n, factors, overloads in row["overloads"]}
        pending = groups if index == 0 else [(n, factors) for n, factors, _ in row["additional_exclusions"]]
        if not pending:
            continue
        kept = set(audit.columns) - set(row["mask"])
        factors_used = sorted({q for _, factors in pending for q in factors})
        forms = {q: action_prefix_forms(audit, kept, q, replay_deadline)[0] for q in factors_used}
        for n, factors in pending:
            assert profile(factors, forms) == expected.get((n, factors), [])
            replayed += 1
    store(RESULTS / "rectangular_cosets.json", {"controls": controls, "cases": cases,
                                               "subgroup_queries": total_queries * len(cases),
                                               "replayed": replayed, "search_cpu": search_cpu,
                                               "replay_cpu": process_time() - began - search_cpu})
    print(len(cases), sum(len(row["additional_exclusions"]) for row in cases), replayed, flush=True)


if __name__ == "__main__":
    run()
