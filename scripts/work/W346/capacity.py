"""Exact role-inventory capacity and constructive charts under published masks."""

from collections import Counter
from itertools import permutations, product
from random import Random
from time import monotonic

from branch_context import expand, published_reset_lengths
from controls import PANELS, equality_kernel, free_intervals, load_atlas, load_corpus, no_doubles, protected_positions
from plants import ATTEMPTS, pattern, placement
from protected_power import inventory_possible
from run import OUT, hash_packet, store

WIDTHS = (12, 15, 17, 25)
SEED = 3462026121300


def role_totals(inventory, windows, doubles=3, singles=11):
    """Bitset DP in total doubled and single roles, with a replayable parent path."""
    doubled = windows * doubles
    single = windows * singles
    per_glyph = []
    states = [1] + [0] * doubled
    histories = [states]
    allowed = (1 << (single + 1)) - 1
    for glyph, copies in sorted(inventory.items()):
        choices = [(d, s) for d in range(min(copies // 2, windows) + 1)
                   for s in range(min(copies - 2 * d, windows - d) + 1)]
        per_glyph.append((glyph, choices))
        updated = [0] * len(states)
        for used, amounts in enumerate(states):
            if amounts:
                for d, s in choices:
                    if used + d <= doubled:
                        updated[used + d] |= (amounts << s) & allowed
        states = updated
        histories.append(states)
    if not ((states[doubled] >> single) & 1):
        return None
    recipe = {}
    for (glyph, choices), before in zip(reversed(per_glyph), reversed(histories[:-1])):
        d, s = next((d, s) for d, s in choices if d <= doubled and s <= single
                    and ((before[doubled - d] >> (single - s)) & 1))
        doubled -= d
        single -= s
        if d or s:
            recipe[glyph] = (d, s)
    assert doubled == single == 0
    return recipe


def charts_from_roles(recipe, dose, doubles, singles):
    glyphs = sorted(recipe)
    slots = doubles + singles
    size = max(len(glyphs), slots)
    graph = [Counter() for _ in range(size)]
    used = [0] * size
    d_next = s_next = 0
    for u, glyph in enumerate(glyphs):
        d, s = recipe[glyph]
        for _ in range(d):
            v = d_next % doubles
            graph[u][v] += 1
            used[v] += 1
            d_next += 1
        for _ in range(s):
            v = doubles + s_next % singles
            graph[u][v] += 1
            used[v] += 1
            s_next += 1
    assert used[:slots] == [dose] * slots
    deficits = [v for v, degree in enumerate(used) for _ in range(dose - degree)]
    missing = [u for u, row in enumerate(graph) for _ in range(dose - sum(row.values()))]
    assert len(deficits) == len(missing)
    for u, v in zip(missing, deficits):
        graph[u][v] += 1

    charts = []
    for remaining in range(dose, 0, -1):
        assert all(sum(edges.values()) == remaining for edges in graph)
        matching = {}

        def augment(left, seen):
            for right, n in graph[left].items():
                if n and right not in seen:
                    seen.add(right)
                    if right not in matching or augment(matching[right], seen):
                        matching[right] = left
                        return True
            return False

        for u in range(size):
            assert augment(u, set())
        chart = tuple(glyphs[matching[v]] for v in range(slots))
        assert len(set(chart)) == slots
        charts.append(chart)
        for v, u in matching.items():
            graph[u][v] -= 1
    assert not any(sum(row.values()) for row in graph)
    audit = Counter(g for chart in charts for g in chart[:doubles])
    audit_single = Counter(g for chart in charts for g in chart[doubles:])
    assert {g: (audit[g], audit_single[g]) for g in glyphs} == recipe
    return charts


def tiny_inventory_check():
    cases = 0
    for n in range(1, 5):
        layouts = tuple(permutations(range(n), 2))
        for copies in product(range(1, 4), repeat=n):
            inv = dict(enumerate(copies))
            for dose in (1, 2, 3):
                options = (Counter(g for d, s in lists for g in [d, d, s])
                           for lists in product(layouts, repeat=dose))
                possible = any(all(used.get(g, 0) <= limit for g, limit in inv.items()) for used in options)
                recipe = role_totals(inv, dose, doubles=1, singles=1)
                assert (recipe is not None) == possible
                if possible:
                    charts_from_roles(recipe, dose, 1, 1)
                cases += 1
    return cases


def certified_charts(run, width):
    inventory = Counter(run[1:-1])
    maximum = max(0, (len(run) - 1) // (width + 1))
    singles = width - 6
    for n in (1, 2):
        small = role_totals(inventory, n, singles=singles) is not None
        assert small == inventory_possible(inventory.values(), n, singles=singles)
    for n in range(maximum, 0, -1):
        recipe = role_totals(inventory, n, singles=singles)
        if recipe is not None:
            return charts_from_roles(recipe, n, 3, singles)
    return []


def realize(run, charts, motif, rng):
    if not charts:
        return run, [], 0
    multiplicity = Counter(motif)
    roles = sorted(multiplicity, key=lambda x: (-multiplicity[x], x))
    windows = []
    for chart in charts:
        mapping = dict(zip(roles, chart))
        windows.append(tuple(mapping[token] for token in motif))
    residual = Counter(run[1:-1])
    for w in windows:
        residual.subtract(w)
    assert all(n >= 0 for n in residual.values())
    pool = list(residual.elements())
    widths = (len(motif),) * len(windows)
    for attempt in range(1, ATTEMPTS + 1):
        starts = placement(len(run), rng, widths)
        rng.shuffle(pool)
        pieces = list(run)
        gaps = iter(pool)
        previous = 1
        for start, win in zip(starts, windows):
            pieces[previous:start] = (next(gaps) for _ in range(start - previous))
            pieces[start:start + len(win)] = win
            previous = start + len(win)
        pieces[previous:-1] = gaps
        assert len(pieces) == len(run)
        if no_doubles(pieces):
            assert Counter(pieces) == Counter(run)
            target = equality_kernel(motif)
            assert all(equality_kernel(pieces[i:i + len(motif)]) == target for i in starts)
            return tuple(pieces), starts, attempt
    return None, [], ATTEMPTS


def pair_capacity(counts):
    total = sum(counts)
    bound = min(total // 2, total - max(counts))
    leftovers = {(p, i) for p, count in enumerate(counts) for i in range(count)}
    built = []
    while True:
        panel_sizes = Counter(p for p, _ in leftovers)
        if len(panel_sizes) < 2:
            break
        a, b = [p for p, _ in panel_sizes.most_common(2)]
        pair = [min(site for site in leftovers if site[0] == p) for p in (a, b)]
        leftovers.difference_update(pair)
        built.append(pair)
    assert len(built) == bound
    return {"sites": total, "within_pairs": sum(n // 2 for n in counts), "cross_pairs": bound}


def examine(bodies, masks, width, rng):
    motif = pattern(width, rng)
    rows = []
    output = []
    maxima = []
    built = []
    for p, (body, fixed) in enumerate(zip(bodies, masks)):
        assembled = list(body)
        audit = []
        for lo, hi in free_intervals(len(body), fixed):
            run = body[lo:hi]
            charts = certified_charts(run, width)
            candidate, starts, proposals = realize(run, charts, motif, rng)
            if candidate is not None:
                assembled[lo:hi] = candidate
            audit.append({"start": lo, "end": hi, "upper": len(charts), "built": len(starts),
                          "witness_starts": [lo + i for i in starts], "packing_proposals": proposals,
                          "capped": candidate is None})
        assert all(assembled[i] == body[i] for i in fixed)
        assert Counter(assembled) == Counter(body) and no_doubles(assembled)
        maxima.append(sum(r["upper"] for r in audit))
        built.append(sum(r["built"] for r in audit))
        output.append(assembled)
        rows.append({"panel": PANELS[p], "intervals": audit})
    return {"width": width, "upper_by_panel": maxima, "built_by_panel": built, "maxima": pair_capacity(maxima),
            "witness_capacity": pair_capacity(built), "panel_runs": rows, "packet_sha256": hash_packet(output)}


def main():
    then = monotonic()
    finite = tiny_inventory_check()
    bodies = load_corpus()
    atlas, _ = load_atlas()
    full, _ = published_reset_lengths()
    unit = {pid: (0, 0) for pid in atlas}
    rng = Random(SEED)
    arms = (("core", atlas), ("neighbors", expand(bodies, atlas, unit)), ("reset", expand(bodies, atlas, full)))
    results = {}
    for label, protection in arms:
        masks = protected_positions(bodies, protection)
        results[label] = [examine(bodies, masks, width, rng) for width in WIDTHS]
        print("Follow-up I", label, [(row["width"], row["maxima"], row["witness_capacity"]) for row in results[label]])
    store(OUT / "capacity.json", {"seconds": monotonic() - then, "tiny_checks": finite, "seed": SEED,
                                 "arms": results}, compact=True)


if __name__ == "__main__":
    main()
