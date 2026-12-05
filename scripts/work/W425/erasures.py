"""Exhaust one-equation-per-span repair for the registered W425 literals."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from aliases import alias_plant, layout_count
from all_starts import Capped, shuffle_suffix
from membership import nonoverlap, support_words
from replay import check_physical, independent_sources
from screen import (ARMS, JSON, PANELS, body_and_rows, crop, read_csv, sources, write_receipt)


def masks(width):
    return range(-1, width)


def retain(word, span, skip):
    return tuple((token, glyph) for i, (token, glyph) in enumerate(zip(word, span)) if i != skip)


def four_fields(words, spans, erased):
    title, companion = words
    title_spans, companion_spans = spans
    return tuple(retain(word, glyphs, drop) for word, glyphs, drop in
                 zip((title, title, companion, companion), title_spans + companion_spans, erased))


def repair_judge(words, spans, erased):
    first, second, left, right = four_fields(words, spans, erased)
    training = defaultdict(set)
    for token, glyph in first + second:
        training[token].add(glyph)
    locked = {token: next(iter(glyphs)) for token, glyphs in training.items() if len(glyphs) == 1}
    forecasts = 0
    for field in (left, right):
        used = [(token, glyph) for token, glyph in field if token in locked]
        if len(used) < 3 or len({token for token, _ in used}) < 2:
            return None, 0
        if any(locked[token] != glyph for token, glyph in used):
            return None, 0
        forecasts += len(used)

    for token, glyph in left + right:
        training[token].add(glyph)
    if sum(map(len, training.values())) != len(set().union(*training.values())):
        return None, forecasts
    return max(map(len, training.values())), forecasts


def independent_judge(words, spans, erased):
    first, second, left, right = four_fields(words, spans, erased)
    titles = set(first + second)
    counts = Counter(token for token, _ in titles)
    singletons = {pair for pair in titles if counts[pair[0]] == 1}
    singleton_tokens = {token for token, _ in singletons}
    actual = [[pair for pair in field if pair[0] in singleton_tokens] for field in (left, right)]
    if any(len(field) < 3 or len({token for token, _ in field}) < 2 for field in actual):
        return None, 0
    if not all(set(field) <= singletons for field in actual):
        return None, 0
    forecasts = sum(map(len, actual))
    all_pairs = titles | set(left) | set(right)
    if len(all_pairs) != len({glyph for _, glyph in all_pairs}):
        return None, forecasts
    return max(Counter(token for token, _ in all_pairs).values()), forecasts


def grouped_companions(bodies, words, independent):
    title, companion = words
    shared = set(title) & set(companion)
    assert len(shared) == 3
    alpha = next(token for token in shared if companion.count(token) == 2)
    masks_by_profile = defaultdict(list)
    for panel, body in enumerate(bodies):
        for start in range(len(body) - len(companion) + 1):
            span = body[start:start + len(companion)]
            for drop in masks(len(companion)):
                retained = tuple(pair for pair in retain(companion, span, drop) if pair[0] in shared)
                profiles = (profile_by_triples(retained) if independent else
                            profile_by_types(retained, shared, alpha))
                for profile in profiles:
                    masks_by_profile[profile].append((panel, start, drop))
    return masks_by_profile


def profile_by_types(retained, shared, alpha):
    seen = defaultdict(list)
    for token, glyph in retained:
        seen[token].append(glyph)
    possibilities = [shared] + [{alpha, other} for other in shared if other != alpha]
    for subset in possibilities:
        if sum(len(seen[token]) for token in subset) < 3:
            continue
        if all(len(set(seen[token])) == 1 for token in subset):
            yield tuple(sorted((token, seen[token][0]) for token in subset))


def profile_by_triples(retained):
    profiles = set()
    for size in (3, 4):
        for guessed in combinations(retained, size):
            named = dict(guessed)
            if len(set(guessed)) != len(named) or len(named) < 2:
                continue
            if any(glyph != named[token] for token, glyph in retained if token in named):
                continue
            profiles.add(tuple(sorted(named.items())))
    return profiles


def title_masks(body, title, profile, independent):
    width = len(title)
    constrained = [(i, profile[token]) for i, token in enumerate(title) if token in profile]
    for start in range(len(body) - width + 1):
        if independent:
            for drop in masks(width):
                if all(i == drop or body[start + i] == glyph for i, glyph in constrained):
                    yield start, drop
        else:
            bad = [i for i, glyph in constrained if body[start + i] != glyph]
            if not bad:
                yield from ((start, drop) for drop in masks(width))
            elif len(bad) == 1:
                yield start, bad[0]


def projected_repairs(bodies, words, independent=False):
    width = tuple(map(len, words))
    companions = grouped_companions(bodies, words, independent)
    projected = set()
    for profile, entries in companions.items():
        panels = {panel for panel, _, _ in entries}
        if len(panels) < 2:
            continue
        compatible = {panel: list(title_masks(bodies[panel], words[0], dict(profile), independent))
                      for panel in panels}
        for (p, h, mh), (q, v, mv) in combinations(entries, 2):
            if p == q:
                continue
            left = [(t, mt) for t, mt in compatible[p] if nonoverlap(t, h, width)]
            right = [(u, mu) for u, mu in compatible[q] if nonoverlap(u, v, width)]
            for (t, mt), (u, mu) in product(left, right):
                projected.add((((p, t, h), (q, u, v)), (mt, mu, mh, mv)))
    return projected


def summarize_candidates(bodies, words, candidates, judge):
    widths = tuple(map(len, words))
    counts = Counter()
    witnesses = []
    for sites, erased in candidates:
        kind = "same" if (sites[0][1] < sites[0][2]) == (sites[1][1] < sites[1][2]) else "mixed"
        spans = crop(bodies, sites, widths)
        cap, forecasts = judge(words, spans, erased)
        if cap is not None:
            burden = sum(drop >= 0 for drop in erased)
            counts[(kind, burden, cap)] += 1
            witnesses.append((sites, erased, burden, cap, forecasts))
    score = max(((1, -burden, -cap, forecasts) for _, _, burden, cap, forecasts in witnesses),
                default=(0, 0, 0, 0))
    return {"projected": len(candidates), "counts": sorted((*key, n) for key, n in counts.items()),
            "score": score, "witnesses": sorted(witnesses)}


def census(bodies, words, replay=False):
    forecast_projection = projected_repairs(bodies, words)
    measured = summarize_candidates(bodies, words, forecast_projection, repair_judge)
    if replay:
        potential_triples = projected_repairs(bodies, words, independent=True)
        assert forecast_projection == potential_triples
        alt = summarize_candidates(bodies, words, potential_triples, independent_judge)
        assert measured == alt
    for sites, erased, _, cap, forecast in measured["witnesses"]:
        assert independent_judge(words, crop(bodies, sites, tuple(map(len, words))), erased) == (cap, forecast)
    return measured


def damage(bodies, sites, too_many=False):
    altered = [list(body) for body in bodies]
    for j, (panel, t, h) in enumerate(sites):
        if too_many:
            if not j:
                altered[panel][t + 1] = altered[panel][t + 5] = bodies[panel][t + 3]
        else:
            altered[panel][t + (1, 5)[j]] = bodies[panel][t + 3]
            altered[panel][h + (1, 2)[j]] = bodies[panel][h + 5]
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
               for body in altered)
    return tuple(map(tuple, altered))


def designated(bodies, words, sites):
    widths = tuple(map(len, words))
    spans = crop(bodies, sites, widths)
    allowed = tuple(masks(width) for width in (widths[0], widths[0], widths[1], widths[1]))
    valid = []
    for erased in product(*allowed):
        output = independent_judge(words, spans, erased)
        if output[0] is not None:
            assert output == repair_judge(words, spans, erased)
            valid.append((sum(drop >= 0 for drop in erased), output[0], -output[1], erased))
    return min(valid, default=None)


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    words = normalized[ARMS[0]]
    lengths = list(map(len, bodies))
    placements = layout_count(lengths, tuple(map(len, words)))
    menu = {kind: count * (len(words[0]) + 1) ** 2 * (len(words[1]) + 1) ** 2
            for kind, count in placements.items()}
    eye = census(bodies, words, replay=True)
    assert eye == census(bodies, normalized[ARMS[1]], replay=True)
    controls, foils, nulls = [], [], defaultdict(list)
    stopped = None

    def time_check():
        if perf_counter() - started > 1200:
            raise Capped("1200-second elapsed budget exhausted")

    def concise(row):
        return {key: value for key, value in row.items() if key != "witnesses"}

    try:
        for k in range(32):
            time_check()
            wanted, mode, arm, sites, packets = alias_plant(k, normalized, lengths, geometry,
                                                           seed_start=42550000)
            plant_words = normalized[arm]
            row = {"case": k, "cap": wanted, "mode": mode, "arm": arm, "sites": sites}
            for name, packet in zip(("positive", "changed"), packets):
                damaged = damage(packet, sites)
                marked = designated(damaged, plant_words, sites)
                complete = census(damaged, plant_words, replay=True)
                site_fits = [item for item in complete["witnesses"] if item[0] == sites]
                assert marked == min(((n, cap, -count, erased)
                                      for _, erased, n, cap, count in site_fits), default=None)
                row[name] = {"designated": marked, **concise(complete)}
            controls.append(row)

        for k in range(16):
            time_check()
            _, _, arm, sites, (packet, _) = alias_plant(k, normalized, lengths, geometry,
                                                       seed_start=42551000)
            damaged = damage(packet, sites, too_many=True)
            complete = census(damaged, normalized[arm], replay=True)
            marked = designated(damaged, normalized[arm], sites)
            assert (marked is not None) == any(row[0] == sites for row in complete["witnesses"])
            foils.append(marked)

        def verify_null(packet, forms, endpoint):
            measured = census(packet, forms, replay=endpoint)
            if not endpoint and eye["score"][0] and measured["score"] >= eye["score"]:
                assert measured == census(packet, forms, replay=True)
            return concise(measured)

        for r, (positions, forms) in enumerate(support_words(words)):
            time_check()
            nulls["source"].append({"positions": positions, **verify_null(bodies, forms, r in (0, 29))})
        for r in range(199):
            time_check()
            packet = shuffle_suffix(bodies, 42552000 + r)
            nulls["cipher"].append(verify_null(packet, words, r in (0, 198)))
    except Capped as error:
        stopped = str(error)

    score = eye["score"]
    tails = {}
    if len(nulls["source"]) == 30:
        tails["source"] = [sum(row["score"] >= score for row in nulls["source"]), 30]
    if len(nulls["cipher"]) == 199:
        tails["cipher"] = [1 + sum(row["score"] >= score for row in nulls["cipher"]), 200]
    calls = {"positive": sum(row["positive"]["designated"] is not None and
                             row["positive"]["designated"][:2] == (4, row["cap"]) for row in controls),
             "changed": sum(bool(row["changed"]["score"][0]) for row in controls),
             "foils_rejected": sum(row is None for row in foils)}
    receipt = {"placements": placements, "menu": menu, "eye": eye, "calls": calls, "foils": foils,
               "controls": controls, "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("erasures.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
