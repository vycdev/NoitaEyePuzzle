"""Certify the minimum disagreements and one-edit sensitivity of crib spans."""

import json
import time
from collections import Counter, defaultdict
from itertools import combinations

from screen import BODY_NAMES, LINES, RESULT_DIR, bodies_from_csv, bodies_from_physical_rows, crib, incidence_crib, letters
from shifted import SHIFTED_LAWS, windows

MODES = ("exact", "mask_one", "extra_observed", "missing_observed")


def equality_edges(pairs):
    seen = defaultdict(list)
    for i, pair in enumerate(pairs):
        seen[pair].append(i)
    return {pair: list(combinations(sites, 2)) for pair, sites in seen.items() if len(sites) > 1}


def distances(pairs, observed):
    counts = defaultdict(Counter)
    for pair, glyph in zip(pairs, observed):
        counts[pair][glyph] += 1
    return sum(sum(bucket.values()) - max(bucket.values()) for bucket in counts.values())


def replay_distance(groups, observed):
    mismatches = 0
    for sites in groups.values():
        labels = [observed[i] for i in sites]
        mismatches += min(sum(candidate != value for value in labels) for candidate in set(labels))
    return mismatches


def choices(pairs, mode):
    length = len(pairs)
    if mode == "exact":
        return length, (None,)
    if mode == "mask_one":
        return length, tuple(range(length))
    if mode == "extra_observed":
        return length + 1, tuple(range(1, length))
    return length - 1, tuple(range(1, length - 1))


def equalities_for_locus(edges, mode, site):
    if mode == "exact":
        return edges
    if mode == "mask_one":
        return [(i, j) for i, j in edges if site not in (i, j)]
    if mode == "extra_observed":
        return [(i + (i >= site), j + (j >= site)) for i, j in edges]
    return [(i - (i > site), j - (j > site)) for i, j in edges if site not in (i, j)]


def compatible(pairs, glyphs, mode, site):
    if mode in ("mask_one", "missing_observed"):
        pairs = pairs[:site] + pairs[site + 1:]
    if mode in ("mask_one", "extra_observed"):
        glyphs = glyphs[:site] + glyphs[site + 1:]
    assert len(pairs) == len(glyphs)
    return len(set(zip(pairs, glyphs))) == len(set(pairs))


def control(pairs, edges):
    # Distinct known bindings except for the single planted mismatch.
    chart = {pair: glyph for glyph, pair in enumerate(dict.fromkeys(pairs))}
    clean = tuple(chart[pair] for pair in pairs)
    masked = edges[0][0]
    inserted = len(clean) // 2
    missing = next(i for i in range(1, len(clean) - 1) if clean[i - 1] != clean[i + 1])
    examples = (
        (None, clean),
        (masked, clean[:masked] + (82,) + clean[masked + 1:]),
        (inserted, clean[:inserted] + (82,) + clean[inserted:]),
        (missing, clean[:missing] + clean[missing + 1:]),
    )
    for mode, (site, example) in zip(MODES, examples):
        assert all(g != h for g, h in zip(example, example[1:]))
        assert compatible(pairs, example, mode, site)
        assert all(example[i] == example[j] for i, j in equalities_for_locus(edges, mode, site))
    assert not compatible(pairs, examples[1][1], "exact", None)
    assert distances(pairs, examples[1][1]) == 1
    return True


def audit(packet, other, pairs):
    equalities = equality_edges(pairs)
    edges = [edge for group in equalities.values() for edge in group]
    repeated_sites = {pair: sorted({i for edge in group for i in edge})
                      for pair, group in equalities.items()}
    assert control(pairs, edges)
    results = {}
    distance_histogram = Counter()
    individual = {pair: Counter({edge: 0 for edge in group}) for pair, group in equalities.items()}
    for mode in MODES:
        width, loci = choices(pairs, mode)
        mapped = {site: equalities_for_locus(edges, mode, site) for site in loci}
        successful_windows = 0
        successful_loci = 0
        windows_with_frame = 0
        examined = 0
        first = None
        for (panel, start), glyphs in windows(packet, width):
            alternate = other[panel][start:start + width]
            examined += 1
            accepted = []
            if mode == "exact":
                distance = distances(pairs, glyphs)
                assert distance == replay_distance(repeated_sites, alternate)
                distance_histogram[distance] += 1
                for counts in individual.values():
                    for i, j in counts:
                        counts[i, j] += glyphs[i] == glyphs[j]
            for site in loci:
                match = compatible(pairs, glyphs, mode, site)
                assert match == all(alternate[i] == alternate[j] for i, j in mapped[site])
                if match:
                    accepted.append(site)
            successful_loci += len(accepted)
            if accepted:
                successful_windows += 1
                windows_with_frame += start == 0
                if first is None:
                    first = {"body": BODY_NAMES[panel], "body_start": start - 1, "loci": accepted}
        results[mode] = {"windows": examined, "edit_loci": examined * len(loci),
                         "matching_windows": successful_windows, "matching_loci": successful_loci,
                         "matching_at_frame": windows_with_frame, "first": first}
    assert results["exact"]["matching_windows"] == distance_histogram[0]
    return {
        "width": len(pairs), "modes": results, "supplied_chart_controls": len(MODES),
        "minimum_aligned_substitutions": dict(sorted(distance_histogram.items())),
        "individual_equalities": {pair: [{"pair_positions": positions, "matching_windows": count}
                                         for positions, count in counts.items()]
                                  for pair, counts in individual.items()},
    }


def run():
    started = time.perf_counter()
    lines = tuple(map(letters, LINES))
    packet = bodies_from_csv(with_frame=True)
    other = bodies_from_physical_rows(with_frame=True)
    assert packet == other
    spans = {}
    for law in SHIFTED_LAWS:
        plan = crib(lines, law)
        assert plan == incidence_crib(lines, law)
        spans[f"training_{law}"] = plan.training
        if law != "initial_sentinel":
            spans[f"music_{law}"] = plan.music_separate
    results = {name: audit(packet, other, pairs) for name, pairs in spans.items()}
    output = {"spans": results, "wall_seconds": time.perf_counter() - started}
    (RESULT_DIR / "one_edit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({name: {mode: row["matching_windows"] for mode, row in result["modes"].items()}
                      for name, result in results.items()}, indent=2))


if __name__ == "__main__":
    run()
