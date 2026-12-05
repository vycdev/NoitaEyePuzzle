"""Calibrate new copy witnesses while keeping every registered atlas cell fixed."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, permutations, product
import json
from random import Random
from statistics import median
from time import monotonic

from controls import CUT, PANELS, EulerReference, ProtectionReplay, equality_kernel, free_intervals, load_atlas, load_corpus, protected_positions
from dose import CLASSES, WIDTH, distinct_patterns, expected_pairs
from orders import histogram_shuffle
from plants import ATTEMPTS, fill, placement
from pooled_assay import upper_rank
from pooled_trie import checked_branches, suffix_list_branches
from run import OUT, POWER_CASES, POWER_DRAWS, packet_scores, rank, store

SEED = 3462026121000


def inventory_possible(counts, n, doubles=3, singles=11):
    target = (doubles, singles) * n
    demands = [(assignment, sum(2 * d + s for d, s in assignment))
               for assignment in product(((0, 0), (1, 0), (0, 1)), repeat=n)]
    choices = [(tuple(k for pair in assignment for k in pair), demand) for assignment, demand in demands]
    states = {(0,) * len(target)}
    for copies in sorted(counts, reverse=True):
        eligible = [delta for delta, cost in choices if cost <= copies]
        additions = {tuple(a + b for a, b in zip(state, delta)) for state in states for delta in eligible}
        states = {state for state in additions if all(a <= b for a, b in zip(state, target))}
        if target in states:
            return True
    return False


def check_inventory_dp():
    tests = 0
    for labels in range(1, 5):
        for inventory in product(range(1, 4), repeat=labels):
            pairs = tuple(permutations(range(labels), 2))
            for n in (1, 2):
                witness = False
                for templates in product(pairs, repeat=n):
                    needs = Counter()
                    for double, single in templates:
                        needs[double] += 2
                        needs[single] += 1
                    if all(needs[label] <= inventory[label] for label in range(labels)):
                        witness = True
                        break
                assert witness == inventory_possible(inventory, n, doubles=1, singles=1)
                tests += 1
    return tests


def capacity(bodies, masks):
    spans = [free_intervals(len(row), fixed) for row, fixed in zip(bodies, masks)]
    layouts = []
    for body, intervals in zip(bodies, spans):
        modes = {}
        for lo, hi in intervals:
            counts = Counter(body[lo + 1:hi - 1])
            modes[lo, hi] = [hi - lo >= n * (WIDTH + 1) + 1 and inventory_possible(counts.values(), n)
                             for n in (1, 2)]
        fits = []
        for a, b in combinations_with_replacement(intervals, 2):
            legal = modes[a][1] if a == b else modes[a][0] and modes[b][0]
            if legal:
                fits.append((a, b))
        layouts.append(fits)
    return spans, layouts


def build_placements(panels, capacities, rng):
    locations = {}
    for i, panel in enumerate(panels):
        left, right = rng.choice(capacities[panel])
        if left == right:
            offsets = placement(left[1] - left[0], rng, (WIDTH, WIDTH))
        else:
            offsets = [placement(hi - lo, rng, (WIDTH,))[0] for lo, hi in (left, right)]
        for site, (interval, offset) in enumerate(zip((left, right), offsets)):
            locations[i, site] = (panel, interval, offset)
    return locations


def base_packet(bodies, ranges, seeded, rng):
    output = []
    maximum = 0
    for panel, (row, intervals) in enumerate(zip(bodies, ranges)):
        filled = list(row)
        for lo, hi in intervals:
            if (panel, (lo, hi)) not in seeded and hi - lo >= 4:
                shuffled, tries = histogram_shuffle(row[lo:hi], rng)
                filled[lo:hi] = shuffled
                maximum = max(maximum, tries)
        output.append(tuple(filled))
    return output, maximum


def layouts_for_cases(n, rng):
    motifs = distinct_patterns(n, rng)
    other = iter(distinct_patterns(2 * n, rng))
    return {"within": [(motif, motif) for motif in motifs],
            "cross": [(motif, motifs[i - 1]) for i, motif in enumerate(motifs)],
            "no_copy": [(next(other), next(other)) for _ in range(n)]}


def fill_packet(base, grouped_sites, arm, rng):
    output = list(base)
    tries = 0
    for (panel, (lo, hi)), entries in grouped_sites.items():
        glyphs = base[panel][lo:hi]
        offsets = [offset for _, _, offset in entries]
        patterns = [arm[index][site] for index, site, _ in entries]
        distinct = ((0, 1),) if len(entries) == 2 else ()
        for i in range(1, ATTEMPTS + 1):
            trial = fill(glyphs, patterns, offsets, rng, distinct)
            if trial is not None:
                row = output[panel]
                output[panel] = row[:lo] + trial + row[hi:]
                tries = max(tries, i)
                break
        else:
            raise RuntimeError(f"inventory-feasible window packing capped for panel {PANELS[panel]}")
    return tuple(output), tries


def audit_case(bodies, rows, starts, kind, spans, fixed):
    for old, new, runs, mask in zip(bodies, rows, spans, fixed):
        assert all(old[i] == new[i] for i in mask) and len(old) == len(new)
        assert all(x != y for x, y in zip(new, new[1:]))
        for lo, hi in runs:
            assert Counter(old[lo:hi]) == Counter(new[lo:hi])
            assert new[lo] == old[lo] and new[hi - 1] == old[hi - 1]
    groups = defaultdict(list)
    for site, (p, start) in starts.items():
        window = rows[p][start:start + WIDTH]
        kernel = equality_kernel(window)
        assert sum(kernel) == 3
        groups[kernel].append((site, window))
    pairs = set()
    for group in groups.values():
        assert len(group) <= 2
        if len(group) == 2:
            assert group[0][1] != group[1][1]
            pairs.add(frozenset((group[0][0], group[1][0])))
    assert pairs == expected_pairs(kind, len(starts) // 2)


def planted_packet(bodies, spans, capacities, mask, panels, rng):
    sites = build_placements(panels, capacities, rng)
    grouped = defaultdict(list)
    starts = {}
    for (i, j), (p, interval, offset) in sites.items():
        grouped[p, interval].append((i, j, offset))
        starts[i, j] = (p, interval[0] + offset)
    base, hist_proposals = base_packet(bodies, spans, grouped, rng)
    arms = layouts_for_cases(len(panels), rng)
    packed = {}
    for kind in CLASSES:
        packet, proposals = fill_packet(base, grouped, arms[kind], rng)
        audit_case(bodies, packet, starts, kind, spans, mask)
        packed[kind] = (packet, proposals)
    return packed, starts, hist_proposals


def score(packet, subset, measure, audit):
    if measure == "type_two":
        counts = packet_scores(packet, replay=audit)
        return (sum(counts), sum(counts[i] for i in subset))
    scored = tuple(body[CUT:] for body in packet)
    builder = checked_branches if audit else suffix_list_branches
    absolute = builder(scored)
    restricted = absolute if len(subset) == len(scored) else builder(tuple(scored[i] for i in subset))
    return sum(extra for extra, _ in absolute.values()), sum(extra for extra, _ in restricted.values())


def reference_arm(packet, starts, kind, atlas, atlas_replay, group, panels, seed, measures, registered=None):
    rng = Random(seed)
    masks = protected_positions(packet, atlas)
    shuffler = EulerReference(packet, masks)
    replay = ProtectionReplay(packet, atlas_replay)
    if registered is None:
        registered = expected_pairs(kind, len(panels))
    pairs = sorted(tuple(sorted(pair)) for pair in registered)
    truth = {}
    for left, right in pairs:
        p, lo = starts[left]
        q, hi = starts[right]
        expected = equality_kernel(packet[p][lo:lo + WIDTH])
        assert equality_kernel(packet[q][hi:hi + WIDTH]) == expected
        truth[left, right] = expected

    observed = {name: score(packet, panels, name, audit=True) for name in measures}
    draws = {name: [] for name in measures}
    retained = []
    motion = []
    for ordinal in range(POWER_DRAWS):
        candidate = shuffler.draw(rng)
        replay.verify(candidate)
        motion.append(sum(a != b for old, new in zip(packet, candidate) for a, b in zip(old, new)))
        kernels = {site: equality_kernel(candidate[p][start:start + WIDTH])
                   for site, (p, start) in starts.items()} if pairs else {}
        retained.append(sum(kernels[a] == kernels[b] == key for (a, b), key in truth.items()))
        for name in measures:
            draws[name].append(score(candidate, panels, name, audit=ordinal < 2))

    rankings = {}
    for name in measures:
        ranker = rank if name == "type_two" else upper_rank
        rankings[name] = {"all": ranker(observed[name][0], [a for a, _ in draws[name]]),
                          "eligible": ranker(observed[name][1], [b for _, b in draws[name]]),
                          "observed": observed[name], "scores": draws[name]}
    return {"seed": seed, "layout": group, "ranks": rankings, "identity_draws": motion.count(0),
            "median_move": median(motion), "retained_pairs": retained, "planted_pairs": len(pairs)}


def summarize(results, measures):
    summary = {}
    for arm in ("opening", "atlas"):
        for name, classes in measures.items():
            positive = "within" if name == "type_two" else "cross"
            direction = "lower_tail" if name == "type_two" else "upper_tail"
            for scope in ("all", "eligible"):
                verdicts = {kind: sum(row[kind][arm]["ranks"][name][scope][direction] <= .05 for row in results)
                            for kind in classes}
                summary[arm, name, scope] = {"calls": verdicts,
                                             "qualified": verdicts[positive] >= 18 and all(n <= 2 for kind, n in verdicts.items()
                                                                                           if kind != positive)}
    return {"/".join(key): value for key, value in summary.items()}


def main():
    then = monotonic()
    tests = check_inventory_dp()
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    fixed = protected_positions(bodies, atlas)
    spans, capacities = capacity(bodies, fixed)
    panels = [i for i, choices in enumerate(capacities) if choices]
    output = {"inventory_tiny_checks": tests, "capacities": capacities, "eligible_panels": [PANELS[i] for i in panels]}
    print("Follow-up F eligible panels", output["eligible_panels"], [len(row) for row in capacities], flush=True)
    if len(panels) < 2:
        output.update(status="insufficient_panel_geometry", seconds=monotonic() - then)
        store(OUT / "protected_power.json", output, compact=True)
        return

    follow_up_d = json.loads((OUT / "pooled_power.json").read_text())["power"]
    measures = {"type_two": ("no_copy", "within")}
    if follow_up_d["qualified"]:
        measures["pooled_branches"] = CLASSES
    rng = Random(SEED)
    all_cases = []
    for i in range(POWER_CASES):
        packets, locations, proposals = planted_packet(bodies, spans, capacities, fixed, panels, rng)
        row = {"positions": [[site, which, p, start] for (site, which), (p, start) in locations.items()],
               "unplanted_maximum_proposals": proposals}
        for c, kind in enumerate(CLASSES):
            packet, retries = packets[kind]
            kinds = [name for name, groups in measures.items() if kind in groups]
            row[kind] = {"packing_proposals": retries}
            for a, arm in enumerate(("opening", "atlas")):
                row[kind][arm] = reference_arm(packet, locations, kind, atlas if a else {},
                                               independently_parsed if a else {}, arm, panels,
                                               SEED + 1 + 6 * i + 2 * c + a, kinds)
        all_cases.append(row)
        if (i + 1) % 6 == 0:
            print(f"Follow-up F power {i + 1}/{POWER_CASES}", flush=True)
    outcomes = summarize(all_cases, measures)
    output.update(status="complete", pooled_qualified_for_run=follow_up_d["qualified"], outcomes=outcomes,
                  seconds=monotonic() - then, cases=all_cases)
    store(OUT / "protected_power.json", output, compact=True)
    print(outcomes)


if __name__ == "__main__":
    main()
