"""Maximal disjoint width-17 plant power under the full published flank mask."""

from collections import Counter, defaultdict
from random import Random
from time import monotonic

from branch_context import expand, published_reset_lengths
from capacity import certified_charts
from controls import PANELS, equality_kernel, free_intervals, load_atlas, load_corpus, no_doubles, protected_positions
from dose import CLASSES, WIDTH, distinct_patterns
from orders import histogram_shuffle
from plants import ATTEMPTS, placement
from protected_power import reference_arm
from run import OUT, POWER_CASES, hash_packet, store

SEED = 3462026121400
MEASURES = ("type_two", "pooled_branches")


def plan(bodies, masks):
    groups = []
    sites = [[] for _ in bodies]
    ordinal = 0
    for panel, (row, fixed) in enumerate(zip(bodies, masks)):
        for lo, hi in free_intervals(len(row), fixed):
            charts = certified_charts(row[lo:hi], WIDTH)
            indices = list(range(ordinal, ordinal + len(charts)))
            ordinal += len(charts)
            groups.append((panel, lo, hi, tuple(zip(indices, charts))))
            sites[panel].extend(indices)
    within = {tuple(pair) for ids in sites for pair in zip(ids[::2], ids[1::2])}
    leftovers = [ids.copy() for ids in sites]
    cross = set()
    while True:
        ranked = sorted((i for i, ids in enumerate(leftovers) if ids), key=lambda i: (-len(leftovers[i]), i))
        if len(ranked) < 2:
            break
        a = leftovers[ranked[0]].pop(0)
        b = leftovers[ranked[1]].pop(0)
        cross.add(tuple(sorted((a, b))))
    assert ordinal == 11 and len(within) == len(cross) == 5
    return groups, sites, {"no_copy": set(), "within": within, "cross": cross}, ordinal


def motifs_at_sites(pairing, n, rng):
    unique = iter(distinct_patterns(n - len(pairing), rng))
    motifs = {}
    for a, b in sorted(pairing):
        motifs[a] = motifs[b] = next(unique)
    for i in range(n):
        if i not in motifs:
            motifs[i] = next(unique)
    assert next(unique, None) is None
    return motifs


def chart_window(chart, motif, rng):
    counts = Counter(motif)
    roles = sorted(counts, key=lambda token: (-counts[token], token))
    labels = rng.sample(chart[:3], 3) + rng.sample(chart[3:], WIDTH - 6)
    mapping = dict(zip(roles, labels))
    return tuple(mapping[value] for value in motif)


def make_run(run, charts, offsets, motifs, rng):
    if not charts:
        if len(run) < 4:
            return run, 0
        return histogram_shuffle(run, rng)

    for attempt in range(1, ATTEMPTS + 1):
        windows = [chart_window(chart, motifs[site], rng) for site, chart in charts]
        residual = Counter(run[1:-1])
        frame = list(run)
        free = set(range(1, len(run) - 1))
        for start, window in zip(offsets, windows):
            residual.subtract(window)
            frame[start:start + WIDTH] = window
            free.difference_update(range(start, start + WIDTH))
        assert min(residual.values()) >= 0
        remainder = list(residual.elements())
        assert len(remainder) == len(free)
        rng.shuffle(remainder)
        for i, glyph in zip(sorted(free), remainder):
            frame[i] = glyph
        if no_doubles(frame):
            assert Counter(frame) == Counter(run)
            return tuple(frame), attempt
    raise RuntimeError("could not realize fixed flank-window placement")


def packet(bodies, groups, offsets, motifs, rng):
    trial = list(bodies)
    max_proposals = 0
    for (panel, lo, hi, charts), starts in zip(groups, offsets):
        old = bodies[panel][lo:hi]
        new, tries = make_run(old, charts, starts, motifs, rng)
        row = trial[panel]
        trial[panel] = row[:lo] + new + row[hi:]
        assert old[0] == new[0] and old[-1] == new[-1] and Counter(old) == Counter(new)
        max_proposals = max(max_proposals, tries)
    assert all(map(no_doubles, trial))
    return tuple(trial), max_proposals


def verify(candidate, locations, pairing, bodies, masks):
    normalized = defaultdict(list)
    for ident, (panel, lo) in locations.items():
        window = candidate[panel][lo:lo + WIDTH]
        assert masks[panel].isdisjoint(range(lo, lo + WIDTH))
        kernel = equality_kernel(window)
        assert sum(kernel) == 3
        normalized[kernel].append((ident, window))
    discovered = set()
    for values in normalized.values():
        assert len(values) <= 2
        if len(values) == 2:
            (a, x), (b, y) = values
            assert x != y
            discovered.add(tuple(sorted((a, b))))
    assert discovered == pairing
    assert all(all(a[i] == b[i] for i in fixed) for a, b, fixed in zip(candidate, bodies, masks))


def main():
    then = monotonic()
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    published, replay = published_reset_lengths()
    protected = expand(bodies, atlas, published)
    independent = expand(bodies, independently_parsed, replay)
    masks = protected_positions(bodies, protected)
    groups, sites, pairs, site_count = plan(bodies, masks)
    rng = Random(SEED)
    rows = []
    print("Follow-up J flank-power sites", list(map(len, sites)), flush=True)
    for case in range(POWER_CASES):
        offsets = [placement(hi - lo, rng, (WIDTH,) * len(charts)) if charts else ()
                   for _, lo, hi, charts in groups]
        locations = {site: (panel, lo + start) for (panel, lo, _, charts), starts in zip(groups, offsets)
                     for (site, _), start in zip(charts, starts)}
        outcomes = {"locations": sorted((i, *value) for i, value in locations.items())}
        for klass, kind in enumerate(CLASSES):
            motifs = motifs_at_sites(pairs[kind], site_count, rng)
            plants, proposals = packet(bodies, groups, offsets, motifs, rng)
            verify(plants, locations, pairs[kind], bodies, masks)
            trials = reference_arm(plants, locations, kind, protected, independent, "full_flanks",
                                   tuple(range(len(bodies))), SEED + 1 + 3 * case + klass, MEASURES, registered=pairs[kind])
            trials["sha256"] = hash_packet(plants)
            trials["packing_proposals"] = proposals
            outcomes[kind] = trials
        rows.append(outcomes)
        if (case + 1) % 6 == 0:
            print(f"Follow-up J flank-power {case + 1}/{POWER_CASES}", flush=True)
    tails = {"type_two": "lower_tail", "pooled_branches": "upper_tail"}
    summaries = {}
    for measure, intended in zip(MEASURES, ("within", "cross")):
        counts = {kind: sum(row[kind]["ranks"][measure]["all"][tails[measure]] <= .05 for row in rows) for kind in CLASSES}
        summaries[measure] = {"calls": counts, "passes": counts[intended] >= 18 and all(n <= 2 for k, n in counts.items()
                                                                                     if k != intended)}
    store(OUT / "flank_power.json", {"seconds": monotonic() - then, "panels": PANELS, "sites_per_panel": sites,
                                    "pairs": {key: sorted(p) for key, p in pairs.items()},
                                    "summary": summaries, "rows": rows}, compact=True)
    print(summaries, flush=True)


if __name__ == "__main__":
    main()
