"""Exhaust set-valued title forecasts for the W425 literals."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import perf_counter

from aliases import independent_aliases, layout_count
from all_starts import Capped, draw_off_row_sites, shuffle_suffix
from replay import check_physical, independent_sources
from screen import (ARMS, GLYPHS, JSON, ORDERS, PANELS, body_and_rows, crop, legal_seams,
                    paired_filler, random_chart, read_csv, sources, write_receipt)


def forward_sites(body, width):
    return range(len(body) - width + 1)


def alpha_indices(words):
    title, companion = words
    alpha = next(token for token in title if token[0] == "α")
    title_offsets = [i for i, token in enumerate(title) if token == alpha]
    companion_offsets = tuple(i for i, token in enumerate(companion) if token == alpha)
    assert len(title_offsets) == 1 and len(companion_offsets) == 2
    return title_offsets[0], companion_offsets


def title_buckets(body, title_width, title_offset):
    groups = defaultdict(list)
    for t in forward_sites(body, title_width):
        groups[body[t + title_offset]].append(t)
    return groups


def companion_buckets(body, width, endpoints):
    groups = defaultdict(list)
    for h in forward_sites(body, width):
        a, b = [body[h + i] for i in endpoints]
        groups[(a,) if a == b else tuple(sorted((a, b)))].append(h)
    return groups


def compatible_ending_keys(key, singles, doubles, right):
    if len(key) == 2:
        return [other for other in ((key[0],), (key[1],), key) if other in right]
    return singles + doubles.get(key[0], [])


def groups_for_titles(requirement, left, right, all_left, all_right):
    if len(requirement) == 2:
        a, b = sorted(requirement)
        return ((left.get(a, ()), right.get(b, ())), (left.get(b, ()), right.get(a, ())))
    glyph = next(iter(requirement))
    absent_from_left = [start for start in all_left if start not in left.get(glyph, ())]
    return ((left.get(glyph, ()), all_right), (absent_from_left, right.get(glyph, ())))


def nonoverlap(t, h, widths):
    return t + widths[0] <= h or h + widths[1] <= t


def companion_first(bodies, words):
    widths = tuple(map(len, words))
    title_offset, ends = alpha_indices(words)
    titles = [title_buckets(body, widths[0], title_offset) for body in bodies]
    companions = [companion_buckets(body, widths[1], ends) for body in bodies]
    capacity = Counter()
    candidates = []
    for p, q in combinations(range(len(bodies)), 2):
        right = companions[q]
        singles = [key for key in right if len(key) == 1]
        doubles = defaultdict(list)
        for key in right:
            if len(key) == 2:
                for glyph in key:
                    doubles[glyph].append(key)
        for left_key, left_h in companions[p].items():
            for right_key in compatible_ending_keys(left_key, singles, doubles, right):
                right_h = right[right_key]
                needed = set(left_key + right_key)
                capacity[len(needed)] += len(left_h) * len(right_h)
                title_options = groups_for_titles(needed, titles[p], titles[q],
                                                  forward_sites(bodies[p], widths[0]),
                                                  forward_sites(bodies[q], widths[0]))
                for left_t, right_t in title_options:
                    left_pairs = [(t, h) for t, h in product(left_t, left_h)
                                  if nonoverlap(t, h, widths)]
                    right_pairs = [(t, h) for t, h in product(right_t, right_h)
                                   if nonoverlap(t, h, widths)]
                    candidates.extend(((p, tl, hl), (q, tr, hr))
                                      for (tl, hl), (tr, hr) in product(left_pairs, right_pairs))
    return capacity, candidates


def title_first(bodies, words):
    tw, hw = map(len, words)
    pivot, ends = alpha_indices(words)
    ending_sets = [[frozenset(body[h + j] for j in ends) for h in forward_sites(body, hw)]
                   for body in bodies]
    initial_sets = [defaultdict(list) for _ in bodies]
    for panel, body in enumerate(bodies):
        for h, ending_set in enumerate(ending_sets[panel]):
            initial_sets[panel][ending_set].append(h)

    capacity = Counter()
    seen = []
    for p, q in combinations(range(len(bodies)), 2):
        for a, b in product(ending_sets[p], ending_sets[q]):
            union = a | b
            if len(union) <= 2:
                capacity[len(union)] += 1
        available = set(bodies[p][t + pivot] for t in forward_sites(bodies[p], tw))
        available.update(bodies[q][t + pivot] for t in forward_sites(bodies[q], tw))
        for a, b in combinations(sorted(available), 2):
            union = frozenset((a, b))
            left = (initial_sets[p].get(union, []) + initial_sets[p].get(frozenset((a,)), []) +
                    initial_sets[p].get(frozenset((b,)), []))
            right = (initial_sets[q].get(union, []) + initial_sets[q].get(frozenset((a,)), []) +
                     initial_sets[q].get(frozenset((b,)), []))
            if not left or not right:
                continue
            lpairs = [(t, h, bodies[p][t + pivot]) for t in forward_sites(bodies[p], tw)
                      if bodies[p][t + pivot] in union
                      for h in left if max(t, h) >= min(t + tw, h + hw)]
            rpairs = [(t, h, bodies[q][t + pivot]) for t in forward_sites(bodies[q], tw)
                      if bodies[q][t + pivot] in union
                      for h in right if max(t, h) >= min(t + tw, h + hw)]
            seen.extend(((p, t, h), (q, u, v)) for (t, h, x), (u, v, y) in product(lpairs, rpairs)
                        if x != y)
        for glyph in available:
            same = frozenset((glyph,))
            left = initial_sets[p].get(same, [])
            right = initial_sets[q].get(same, [])
            seen.extend(((p, t, h), (q, u, v))
                        for t in forward_sites(bodies[p], tw) if bodies[p][t + pivot] == glyph
                        for u in forward_sites(bodies[q], tw) if bodies[q][u + pivot] == glyph
                        for h, v in product(left, right)
                        if max(t, h) >= min(t + tw, h + hw) and max(u, v) >= min(u + tw, v + hw))
    return capacity, seen


def member_judge(words, titles, companions):
    title, companion = words
    observed = defaultdict(set)
    for span in titles:
        for token, glyph in zip(title, span):
            observed[token].add(glyph)
    observed = {token: frozenset(glyphs) for token, glyphs in observed.items()}
    if any(token in observed and glyph not in observed[token]
           for span in companions for token, glyph in zip(companion, span)):
        return False, None
    extended = {token: set(glyphs) for token, glyphs in observed.items()}
    for span in companions:
        for token, glyph in zip(companion, span):
            extended.setdefault(token, set()).add(glyph)
    aliases = Counter(glyph for glyphs in extended.values() for glyph in glyphs)
    if max(aliases.values()) > 1:
        return True, None
    return True, max(map(len, extended.values()))


def independent_judge(words, titles, companions):
    title, companion = words
    trained = set(zip(title * 2, sum(titles, ())))
    forecast_tokens = {token for token, _ in trained}
    heldout = set(zip(companion * 2, sum(companions, ())))
    if any(entry not in trained for entry in heldout if entry[0] in forecast_tokens):
        return False, None
    combined = trained | heldout
    if len(combined) != len({glyph for _, glyph in combined}):
        return True, None
    return True, max(Counter(token for token, _ in combined).values())


def census(bodies, words, replay=False):
    capacity, candidates = companion_first(bodies, words)
    if replay:
        alt_capacity, alt_candidates = title_first(bodies, words)
        assert capacity == alt_capacity
        assert sorted(candidates) == sorted(alt_candidates)
    stats = {kind: {"alpha": 0, "locked": 0, "bounds": Counter()} for kind in ("same", "mixed")}
    widths = tuple(map(len, words))
    witnesses = []
    for sites in candidates:
        (_, t, h), (_, u, v) = sites
        kind = "same" if (t < h) == (u < v) else "mixed"
        row = stats[kind]
        row["alpha"] += 1
        spans = crop(bodies, sites, widths)
        locked, cap = member_judge(words, *spans)
        if replay or cap is not None:
            assert (locked, cap) == independent_judge(words, *spans)
        row["locked"] += locked
        if cap is not None:
            row["bounds"][cap] += 1
            witnesses.append((sites, kind, cap))
    return {"capacity": capacity, "stats": stats, "witnesses": sorted(witnesses),
            "score": max(((1, -cap) for _, _, cap in witnesses), default=(0, 0))}


def membership_plant(k, normalized, lengths, geometry):
    rng = random.Random(42540000 + k)
    cap, mixed, arm = 2 + k // 16, (k // 8) % 2, ARMS[k % 2]
    order = (k // 2) % 2
    words = title, companion = normalized[arm]
    tokens = sorted(set(title + companion))
    widths = tuple(map(len, words))
    alpha, rho = [next(token for token in title if token[0] == letter) for letter in ("α", "ρ")]
    sites = tuple((panel, *draw_off_row_sites(rng, widths, lengths[panel],
                                             geometry[panel], ORDERS[direction]))
                  for panel, direction in zip(sorted(rng.sample(range(len(lengths)), 2)),
                                              (order, order ^ mixed)))

    for _ in range(4096):
        bank = rng.sample(GLYPHS, len(tokens) + (3 if cap == 3 else 1))
        names = dict(zip(tokens, bank))
        alpha_aliases = (names[alpha], bank[len(tokens)])
        rho_aliases = [names[rho]] + bank[len(tokens) + 1:]
        packet = [[66] + [None] * (length - 1) for length in lengths]
        count = 0
        for j, (panel, t, h) in enumerate(sites):
            for i, token in enumerate(title):
                if token == rho:
                    packet[panel][t + i] = rho_aliases[count % len(rho_aliases)]
                    count += 1
                else:
                    packet[panel][t + i] = alpha_aliases[j] if token == alpha else names[token]
            packet[panel][h:h + len(companion)] = [names[token] for token in companion]
            h_offsets = [i for i, token in enumerate(companion) if token == alpha]
            for i, alias in zip(h_offsets, (j, 1 - j)):
                packet[panel][h + i] = alpha_aliases[alias]
        if legal_seams(packet):
            break
    else:
        raise Capped(f"membership case {k} exhausted shared chart redraws")

    for _ in range(4096):
        split = random_chart(companion, None, rng)
        changed = [body.copy() for body in packet]
        for panel, _, h in sites:
            changed[panel][h:h + len(companion)] = [split[token] for token in companion]
        if legal_seams(changed):
            break
    else:
        raise Capped(f"membership case {k} exhausted split chart redraws")
    return cap, ("mixed" if mixed else "same"), arm, sites, paired_filler(packet, changed, rng)


def support_words(words):
    title, companion = words
    tau, iota = [next(token for token in title if token[0] == letter) for letter in ("τ", "ι")]
    single = [i for i, token in enumerate(companion) if companion.count(token) == 1]
    fillers = [token for token in companion if token not in title]
    for t, i in permutations(single, 2):
        permuted = list(companion)
        filler_sites = [at for at in single if at not in (t, i)]
        for at, token in zip(filler_sites, fillers):
            permuted[at] = token
        permuted[t], permuted[i] = tau, iota
        yield (t, i), (title, tuple(permuted))


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    words = normalized[ARMS[0]]
    lengths = list(map(len, bodies))
    menu = layout_count(lengths, tuple(map(len, words)))
    eye = census(bodies, words, replay=True)
    assert eye == census(bodies, normalized[ARMS[1]], replay=True)
    controls, nulls = [], defaultdict(list)
    stopped = None

    def time_check():
        if perf_counter() - started > 900:
            raise Capped("900-second elapsed budget exhausted")

    try:
        for k in range(32):
            time_check()
            wanted, mode, arm, sites, packets = membership_plant(k, normalized, lengths, geometry)
            plant_words = normalized[arm]
            row = {"case": k, "cap": wanted, "mode": mode, "arm": arm, "sites": sites}
            for name, packet in zip(("positive", "changed"), packets):
                spans = crop(packet, sites, tuple(map(len, words)))
                marked = member_judge(plant_words, *spans)
                assert marked == independent_judge(plant_words, *spans)
                measured = census(packet, plant_words, replay=True)
                row[name] = {"designated": marked,
                             "singleton_designated": independent_aliases(plant_words, *spans),
                             **{key: measured[key] for key in ("score", "stats", "capacity")}}
            controls.append(row)

        def verify_null(packet, forms, endpoint):
            measured = census(packet, forms, replay=endpoint)
            if not endpoint and eye["score"][0] and measured["score"] >= eye["score"]:
                assert measured == census(packet, forms, replay=True)
            return {key: measured[key] for key in ("score", "stats", "capacity")}

        for r, (positions, forms) in enumerate(support_words(words)):
            time_check()
            nulls["source"].append({"positions": positions, **verify_null(bodies, forms, r in (0, 29))})
        for r in range(399):
            time_check()
            packet = shuffle_suffix(bodies, 42542000 + r)
            nulls["cipher"].append(verify_null(packet, words, r in (0, 398)))
    except Capped as error:
        stopped = str(error)

    score = eye["score"]
    tails = {}
    if len(nulls["source"]) == 30:
        tails["source"] = [sum(row["score"] >= score for row in nulls["source"]), 30]
    if len(nulls["cipher"]) == 399:
        tails["cipher"] = [1 + sum(row["score"] >= score for row in nulls["cipher"]), 400]
    calls = {"positive": sum(row["positive"]["designated"] == (True, row["cap"]) for row in controls),
             "singleton_positive": sum(bool(row["positive"]["singleton_designated"][1])
                                       for row in controls),
             "changed": sum(bool(row["changed"]["score"][0]) for row in controls)}
    receipt = {"menu": menu, "eye": eye, "calls": calls, "controls": controls,
               "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("membership.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
