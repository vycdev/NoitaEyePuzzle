"""W221 compatibility under disjoint homophone pools and additive linear phase."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import audit
import clock
import screen

MOD = 83
RATE_INVERSE = {gap: pow(gap, -1, MOD) for gap in range(1, MOD)}
ALL_RATES = frozenset(range(MOD))


def disallowed(word, glyphs):
    conflicts = {}
    for (i, a), (j, b) in combinations(enumerate(word), 2):
        if a != b:
            rate = ((glyphs[j] - glyphs[i]) * RATE_INVERSE[j - i]) % MOD
            conflicts.setdefault(rate, (i, j))
    return conflicts


def adjusted(glyphs, slope):
    return [(g - slope * i) % MOD for i, g in enumerate(glyphs)]


def exact_pool(word, glyphs, slope):
    known = {}
    for i, (letter, glyph) in enumerate(zip(word, glyphs)):
        key = (glyph - slope * i) % MOD
        if known.setdefault(key, letter) != letter:
            return False
    return True


def independent_pool_repair(word, glyphs, slope):
    corrected = adjusted(glyphs, slope)
    buckets = defaultdict(Counter)
    for glyph, letter in zip(corrected, word):
        buckets[glyph][letter] += 1
    min_substitutions = sum(sum(bucket.values()) - max(bucket.values()) for bucket in buckets.values())
    repaired = {glyph: min(bucket, key=lambda x: (-bucket[x], x)) for glyph, bucket in buckets.items()}
    changed = "".join(repaired[glyph] for glyph in corrected)
    assert min_substitutions == sum(a != b for a, b in zip(changed, word))
    assert exact_pool(changed, glyphs, slope)
    for glyph, bucket in buckets.items():
        occurrences = [i for i, label in enumerate(corrected) if label == glyph]
        # A legal retained subset of a glyph group has one letter throughout.
        compatible_sizes = {word[i]: sum(word[p] == word[i] for p in occurrences) for i in occurrences}
        assert compatible_sizes == bucket
    return min_substitutions


def paired(left, right, order):
    a, b = left[order[0]], right[order[1]]
    return {
        "bounded": a is not None and b is not None,
        "stationary_exact": a is not None and b is not None and 0 in a and 0 in b,
        "unit_exact": a is not None and b is not None and 1 in a and 1 in b,
        "same_rate_exact": a is not None and b is not None and bool(a & b),
        "independent_rates_exact": bool(a) and bool(b),
    }


def full_scan(source, sites, bodies, physical):
    cache = {}
    paired_counts = Counter()
    summaries = {"leg_rates": Counter(), "leg_min_edits": {slope: Counter() for slope in (0, 1)},
                 "pair_min_edits": {slope: Counter() for slope in (0, 1)}, "pair_status": paired_counts}
    same_rate_sizes = Counter()
    qualified_rows = defaultdict(set)
    physical_conflicts = 0
    for site in sites:
        rates, costs = [], []
        for panel, t in site.legs:
            bank, edit_costs = {}, {}
            for version, text in source.items():
                cache_key = (panel, t, version)
                if cache_key not in cache:
                    if clock.in_bounds(text, t, bodies[panel]):
                        first, stop = t + text.start, t + text.stop
                        glyphs = bodies[panel][first:stop]
                        word = text.full
                        refuted = disallowed(word, glyphs)
                        survivors = ALL_RATES - set(refuted)
                        assert survivors == {slope for slope in ALL_RATES if exact_pool(word, glyphs, slope)}
                        for slope, (i, j) in refuted.items():
                            cells = (physical[panel][first + p + audit.TRIM] for p in (i, j))
                            (c1, d1, v1), (c2, d2, v2) = cells
                            assert c1 != c2 and d1 == audit.base5(v1) and d2 == audit.base5(v2)
                            assert word[i] != word[j] and (v2 - v1 - slope * (j - i)) % MOD == 0
                            physical_conflicts += 1
                        fixed = {slope: independent_pool_repair(word, glyphs, slope) for slope in (0, 1)}
                        cache[cache_key] = survivors, fixed
                    else:
                        cache[cache_key] = None, None
                bank[version], edit_costs[version] = cache[cache_key]
                if bank[version] is not None:
                    summaries["leg_rates"][len(bank[version])] += 1
                    for slope, necessary in edit_costs[version].items():
                        summaries["leg_min_edits"][slope][necessary] += 1
            rates.append(bank)
            costs.append(edit_costs)
        for order in screen.ORDERS:
            flags = paired(*rates, order)
            for key, ok in flags.items():
                paired_counts[f"{order}_{key}"] += ok
                if ok and key != "bounded":
                    qualified_rows[key].add((site.identifier, site.offset, order))
            if flags["bounded"]:
                same_rate_sizes[len(rates[0][order[0]] & rates[1][order[1]])] += 1
                for slope in (0, 1):
                    needed = costs[0][order[0]][slope] + costs[1][order[1]][slope]
                    summaries["pair_min_edits"][slope][needed] += 1
    summaries.update(physical_conflicts=physical_conflicts, unique_leg_versions=len(cache),
                     matches={key: sorted(rows) for key, rows in qualified_rows.items()},
                     common_rates_per_assignment=same_rate_sizes)
    return summaries


def fixed_null(source, sites, bodies):
    draws = {slope: Counter() for slope in (0, 1)}
    for renamed in clock.permutations(bodies):
        for slope, scores in draws.items():
            cache = {}
            total = 0
            for site in sites:
                tested = []
                for panel, t in site.legs:
                    bank = {}
                    for version, text in source.items():
                        key = (panel, t, version)
                        if key not in cache:
                            bounded = clock.in_bounds(text, t, renamed[panel])
                            word = text.full
                            glyphs = renamed[panel][t + text.start:t + text.stop] if bounded else ()
                            cache[key] = bounded and exact_pool(word, glyphs, slope)
                        bank[version] = cache[key]
                    tested.append(bank)
                total += sum(tested[0][a] and tested[1][b] for a, b in screen.ORDERS)
            scores[total] += 1
    return draws


def known_pool_plants(source):
    rng = Random(2212253)
    origin_map = []
    mutated_map = []
    for i in range(24):
        text = source["AB"[i % 2]].full
        slope = (0, 1, rng.randrange(2, MOD))[i % 3]
        alphabet = sorted(set(text))
        names = rng.sample(range(MOD), 3 * len(alphabet))
        glyph_bank = {letter: names[3 * j:3 * j + 3] for j, letter in enumerate(alphabet)}
        body = []
        for j, letter in enumerate(text):
            available = [(name + slope * j) % MOD for name in glyph_bank[letter]]
            body.append(rng.choice([name for name in available if not body or name != body[-1]]))
        correct = adjusted(body, slope)
        assert all(g in glyph_bank[ch] for ch, g in zip(text, correct))
        assert exact_pool(text, body, slope) and slope not in disallowed(text, body)
        assert independent_pool_repair(text, body, slope) == 0
        origin_map.append(len(ALL_RATES - disallowed(text, body).keys()))
        for recipient, donor in ((i, j) for i in range(len(text)) for j in range(len(text)) if text[i] != text[j]):
            changed = (correct[donor] + slope * recipient) % MOD
            if (recipient == 0 or changed != body[recipient - 1]) and (
                recipient == len(body) - 1 or changed != body[recipient + 1]
            ):
                mutated = body.copy()
                mutated[recipient] = changed
                break
        else:
            raise AssertionError("no collision preserving no-double")
        assert not exact_pool(text, mutated, slope) and slope in disallowed(text, mutated)
        assert independent_pool_repair(text, mutated, slope) == 1
        assert all(a != b for a, b in zip(mutated, mutated[1:]))
        mutated_map.append(len(ALL_RATES - disallowed(text, mutated).keys()))
    return {"original_passed": len(origin_map), "mutants_rejected_at_supplied_rate": len(mutated_map),
            "compatible_rate_counts_original": origin_map, "compatible_rate_counts_mutant": mutated_map}


def main():
    started = perf_counter()
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    plants = known_pool_plants(source)
    narrow, wide = (tuple(clock.atlas_sites(rows, expand)) for expand in (False, True))
    outputs = {"plants": plants, "original_atlas": full_scan(source, narrow, bodies, physical),
               "expanded_atlas": full_scan(source, wide, bodies, physical),
               "fixed_rate_control_count_distribution": fixed_null(source, narrow, bodies)}
    outputs["seconds"] = perf_counter() - started
    (audit.OUT / "pools.json").write_text(json.dumps(outputs, indent=2) + "\n")
    print(json.dumps({area: run["pair_status"] for area, run in outputs.items() if area.endswith("atlas")}, indent=2))


if __name__ == "__main__":
    main()
