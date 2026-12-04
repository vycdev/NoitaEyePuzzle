"""Exact simultaneous P11 donor/source packing, independent of scorer outputs."""

import time
from functools import lru_cache

from donor_census import overlaps
from fresh_cohort import reserve
from generate_packets import books, edits_for
from setup_w266 import (CORPORA, RESULTS, SITES, SOURCE_WIDTH, TYPES, WORK,
                        load, record, save, utc)

TICKETS = [(kind, site) for kind in TYPES for site in SITES]


def collision(first, second, text):
    return any((r == s and abs(at - bt) < SOURCE_WIDTH) or text[r, at] == text[s, bt]
               for r, at in first for s, bt in second)


def bit_indices(mask):
    while mask:
        pivot = mask & -mask
        yield pivot.bit_length() - 1
        mask ^= pivot


def build_conflicts(edges, text):
    result = []
    for i, first in enumerate(edges):
        clashes = [j for j, second in enumerate(edges) if i == j or collision(first, second, text)]
        result.append(sum(1 << j for j in clashes))
    return result


def maximum(conflicts):
    @lru_cache(maxsize=None)
    def visit(pool):
        if not pool:
            return ()
        edge = max(bit_indices(pool), key=lambda i: bin(conflicts[i] & pool).count("1"))
        with_edge = (edge,) + visit(pool & ~conflicts[edge])
        without_edge = visit(pool & ~(1 << edge))
        return max(with_edge, without_edge, key=len)

    return visit((1 << len(conflicts)) - 1), visit.cache_info().currsize


def literal_maximum(edges, text):
    """Split literal conflicts and enumerate feasible packings per component."""
    known, optimum, examined, component_sizes = set(), 0, 0, []
    for i in range(len(edges)):
        if i in known:
            continue
        ready, component = [i], []
        while ready:
            edge = ready.pop()
            if edge in known:
                continue
            known.add(edge)
            component.append(edge)
            for other in range(len(edges)):
                if other not in known and collision(edges[edge], edges[other], text):
                    ready.append(other)
        component_sizes.append(len(component))
        best = 0

        def recurse(index, used, texts, selected):
            nonlocal examined, best
            examined += 1
            if selected + len(component) - index <= best:
                return
            if index == len(component):
                best = max(best, selected)
                return
            first, second = edges[component[index]]
            if all(text[loc] not in texts and all(
                    previous[0] != loc[0] or loc[1] + SOURCE_WIDTH <= previous[1]
                    or previous[1] + SOURCE_WIDTH <= loc[1] for previous in used)
                   for loc in (first, second)):
                recurse(index + 1, used + [first, second],
                        texts | {text[first], text[second]}, selected + 1)
            recurse(index + 1, used, texts, selected)

        recurse(0, [], set(), 0)
        optimum += best
    return optimum, examined, sorted(component_sizes, reverse=True)


def balanced(edges, masks, text, alphabet, deadline):
    offerings = [sum(1 << i for i, (src, _) in enumerate(edges)
                     if edits_for(text[src], alphabet, kind, site))
                 for kind, site in TICKETS]

    @lru_cache(maxsize=None)
    def visit(unfilled, available):
        if time.process_time() >= deadline:
            return None
        if not unfilled:
            return ()
        t = min(bit_indices(unfilled), key=lambda i: bin(offerings[i] & available).count("1"))
        for e in bit_indices(offerings[t] & available):
            found = visit(unfilled & ~(1 << t), available & ~masks[e])
            if found is None:
                return None
            if found is not False:
                return ((t, e),) + found
        return False

    reached = visit((1 << len(TICKETS)) - 1, (1 << len(edges)) - 1)
    if reached is None:
        return {"status": "capped", "states": visit.cache_info().currsize}
    if reached is False:
        return {"status": "impossible", "states": visit.cache_info().currsize}
    choices, archive, used = {}, [], set()
    for t, e in reached:
        kind, site = TICKETS[t]
        src, dst = edges[e]
        assert edits_for(text[src], alphabet, kind, site)
        assert not any(collision((src, dst), old, text) for old in archive)
        assert t not in used
        used.add(t)
        archive.append((src, dst))
        choices[f"{kind}.{site}"] = [src, dst]
    assert len(choices) == len(TICKETS)
    return {"status": "possible", "assignment": choices, "states": visit.cache_info().currsize}


def main():
    start, clock = utc(), time.perf_counter()
    inventory = load(RESULTS / "donor_capacity.json")
    assert inventory["edgelist"] == record(WORK / "capacity_edges.json")
    reserved, _ = reserve()
    all_edges = load(WORK / "capacity_edges.json")
    summary = {}
    for lang in CORPORA:
        full, _, _, alphabet = books(lang, {})
        subsets = {}
        deadline = time.process_time() + 5.0
        for scope in ("all", "original_and_graft_reserved"):
            for mode in ("letters", "letters_and_glyphs"):
                eligible = [((r, at), (other, bt)) for r, at, other, bt, density, glyph in all_edges[lang]
                            if density == "P11" and (glyph or mode == "letters")
                            and (scope == "all" or not (
                                overlaps(reserved[lang][r], at, at + SOURCE_WIDTH)
                                or overlaps(reserved[lang][other], bt, bt + SOURCE_WIDTH)))]
                text = {(r, at): full[r][at:at + SOURCE_WIDTH] for edge in eligible for r, at in edge}
                conflicts = build_conflicts(eligible, text)
                choices, states = maximum(conflicts)
                independently, nodes, components = literal_maximum(eligible, text)
                assert len(choices) == independently
                for i, choice in enumerate(choices):
                    assert all(not collision(eligible[old], eligible[choice], text) for old in choices[:i])
                data = {"edges": len(eligible), "maximum_pairs": len(choices),
                        "witness": [eligible[i] for i in choices], "states": states,
                        "independent_nodes": nodes, "component_sizes": components}
                if len(choices) >= len(TICKETS):
                    data["balanced_tickets"] = balanced(eligible, conflicts, text, alphabet, deadline)
                subsets[scope + "." + mode] = data
        summary[lang] = subsets
    receipt = {"editions": summary, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "donor_packing.json", receipt)
    print({lang: {key: (row["maximum_pairs"], row.get("balanced_tickets", {}).get("status"))
                  for key, row in steps.items()} for lang, steps in summary.items()})
    print({"seconds": receipt["seconds"]})


if __name__ == "__main__":
    main()
