"""Check whether relaxed digraph calls reuse published shared-opening evidence."""

import json
import random
import sys
from collections import Counter
from itertools import combinations
from time import perf_counter

from all_starts import coordinates, disjoint_score
from erasure import BUDGET, conflicts, indices, prepared, quick_pairs, sparse_search
from screen import OUT, Arm, drawn_chart, read_eyes, source_arms


def same_opening(eyes, replay):
    prefixes = {}
    for i, a in enumerate(eyes):
        for j, b in enumerate(eyes):
            maximum = min(len(a), len(b))
            common = next((k for k in range(maximum) if a[k] != b[k]), maximum)
            # Independently locate the first split in a monotone prefix predicate.
            low, high = 0, maximum + 1
            while low + 1 < high:
                middle = (low + high) // 2
                if replay[i][:middle] == replay[j][:middle]:
                    low = middle
                else:
                    high = middle
            assert common == low
            prefixes[i, j] = common
    return prefixes


def shared_cells(arm, left, right, terminal):
    assert len(set(arm.first)) == len(arm.first) and len(set(arm.second)) == len(arm.second)
    cells = []
    for j, token in enumerate(arm.second):
        if token in arm.first:
            i = arm.first.index(token)
            if left[i] == right[j]:
                cells.append((i, j, j in terminal))
    return cells


def conflict_masks(a, b, left, right):
    adjacency = conflicts(a + b, left + right)
    return tuple((1 << i) | (1 << j) for i in range(len(adjacency)) for j in indices(adjacency[i]) if j > i)


def protect_minimum(edges, links, threshold, split, cap):
    """Protect a minimal prediction set and branch on uncovered conflicts."""
    def cover(remaining, protected, budget):
        if not remaining:
            return True
        if budget == 0:
            return False
        few_choices = [edge & ~protected for edge in remaining]
        if 0 in few_choices:
            return False
        pivot = min(few_choices, key=lambda x: x & (x - 1) != 0)
        return any(cover(tuple(edge for edge in remaining if not edge & (1 << k)), protected, budget - 1)
                   for k in indices(pivot))

    protected_sets = [sum((1 << i) | (1 << (split + j)) for i, j, _ in kept)
                      for kept in combinations(links, threshold) if any(end for _, _, end in kept)]
    return next((k for k in range(cap + 1) if any(cover(edges, protected, k) for protected in protected_sets)), None)


def subsets_minimum(edges, links, threshold, split, cap):
    """Independent exact enumeration of erased conflict endpoints."""
    incident = set()
    for edge in edges:
        incident.update(indices(edge))
    linked = [(1 << i | 1 << (split + j), end) for i, j, end in links]
    for k in range(cap + 1):
        for positions in combinations(sorted(incident), k):
            erased = sum(1 << position for position in positions)
            if any(not (erased & edge) for edge in edges):
                continue
            surviving = [end for support, end in linked if not erased & support]
            if len(surviving) >= threshold and any(surviving):
                return k
    return None


def tiny_checks():
    rng = random.Random("W347:prefix-audit:v1")
    summary = Counter()
    for i in range(96):
        a, b = [tuple(rng.sample("ABCDEF", rng.randrange(3, 7))) for _ in range(2)]
        arm = Arm("mini", a, b, 2)
        chart = drawn_chart(a + b, rng)
        left = tuple(chart[token] for token in a)
        right = [chart[token] for token in b]
        for j in rng.sample(range(len(b)), i % min(4, len(b))):
            right[j] = rng.choice(left) if i % 2 else rng.randrange(8)
        right = tuple(right)
        terminal = set(range(len(b) - 2, len(b)))
        eligible = shared_cells(arm, left, right, terminal)
        removed = set(rng.sample(range(len(b)), i % 3))
        links = [(x, y, end) for x, y, end in eligible if y not in removed]
        threshold = 1 + i % 3
        edges = conflict_masks(a, b, left, right)
        primary = protect_minimum(edges, links, threshold, len(a), BUDGET)
        assert primary == subsets_minimum(edges, links, threshold, len(a), BUDGET)
        summary[str(primary)] += 1
    return summary


def layout(arm, start, extra):
    pattern = ("NO", "WL", "ED", "GE")
    right = [None] * len(arm.second)
    terminal = set(range(start, start + len(pattern)))
    assert extra not in terminal
    right[start:start + len(pattern)] = pattern
    right[extra] = "TH"
    others = iter(token for token in arm.second if token not in (*pattern, "TH"))
    for i, token in enumerate(right):
        if token is None:
            right[i] = next(others)
    assert Counter(right) == Counter(arm.second)
    return Arm(arm.name, arm.first, tuple(right), arm.width), terminal


def evaluate(fake, terminal, library, prefixes, details):
    candidates = quick_pairs(fake, *library, terminal)
    baseline, withheld, records = [], [], []
    for a, b, left, right in candidates:
        minimum = sparse_search(fake.first, fake.second, left, right, fake.threshold, terminal, BUDGET)
        if minimum is None:
            continue
        baseline.append((a, b))
        all_links = shared_cells(fake, left, right, terminal)
        suppressed = [(i, j, end) for i, j, end in all_links
                      if a.panel != b.panel and a.start + i == b.start + j < prefixes[a.panel, b.panel]]
        qualified = all_links.copy()
        for link in suppressed:
            qualified.remove(link)
        edges = conflict_masks(fake.first, fake.second, left, right)
        assert minimum == subsets_minimum(edges, all_links, fake.threshold, len(fake.first), BUDGET)
        reduced = protect_minimum(edges, qualified, fake.threshold, len(fake.first), BUDGET)
        assert reduced == subsets_minimum(edges, qualified, fake.threshold, len(fake.first), BUDGET)
        if reduced is not None:
            assert reduced >= minimum
            withheld.append((a, b))
        if details:
            records.append({"coordinates": coordinates([(a, b)])[0], "offset": a.start - b.start,
                            "minimum": minimum, "prefix_free_minimum": reduced,
                            "candidate_links": all_links, "opening_links": suppressed})
    return {"counts": [len(baseline), len(withheld)],
            "scores": [disjoint_score(baseline), disjoint_score(withheld)],
            "records": records, "candidate_pairs": len(candidates)}


def main(start_utc):
    start = perf_counter()
    tiny = tiny_checks()
    arm = source_arms()[1]
    eyes, replay = read_eyes()
    prefixes = same_opening(eyes, replay)
    prefix_histogram = Counter(prefixes[a, b] for a, b in combinations(range(len(eyes)), 2))
    library = prepared(arm, eyes, replay)
    menus = []
    observed = None
    for start_of_motif in range(len(arm.second) - 3):
        for other in range(len(arm.second)):
            if start_of_motif <= other < start_of_motif + 4:
                continue
            fake, terminal = layout(arm, start_of_motif, other)
            original = (start_of_motif, other) == (12, 0)
            row = evaluate(fake, terminal, library, prefixes, original)
            row.update({"motif_start": start_of_motif, "additional_shared_token": other})
            if original:
                assert fake == arm
                observed = row
            menus.append(row)
    assert observed is not None and len(menus) == 156
    old = json.loads(OUT.joinpath("erasures.json").read_text(encoding="utf-8"))["eye"][arm.name]
    before = {tuple(tuple(slab) for slab in pair): int(k)
              for k, entries in old["by_minimum_erasures"].items() for pair in entries}
    assert before == {tuple(tuple(slab) for slab in record["coordinates"]): record["minimum"]
                      for record in observed["records"]}
    anchored = [row for row in menus if row["motif_start"] == 12]
    assert len(anchored) == 12
    ranks = {}
    for name, group in (("fixed_motif", anchored), ("slid_motif", menus)):
        ranks[name] = {key: [[sum(row[key][i] >= observed[key][i] for row in group), len(group)]
                             for i in range(2)] for key in ("counts", "scores")}
    result = {"started_utc": start_utc, "wall_seconds": perf_counter() - start, "tiny": tiny,
              "common_prefix_lengths": prefix_histogram, "observed": observed, "conditional_ranks": ranks,
              "menu": [{k: v for k, v in row.items() if k != "records"} for row in menus]}
    OUT.joinpath("prefix_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"eye_counts": observed["counts"], "eye_scores": observed["scores"],
                      "conditional_ranks": ranks, "wall_seconds": result["wall_seconds"]}))


if __name__ == "__main__":
    main(sys.argv[1])
