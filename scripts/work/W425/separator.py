"""Screen the W425 literals with at most one extra internal cell per span."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from aliases import independent_aliases, judge_aliases
from all_starts import Capped, draw_off_row_sites, shuffle_suffix
from membership import alpha_indices, support_words
from replay import check_physical, independent_sources
from screen import (ARMS, GLYPHS, JSON, ORDERS, PANELS, body_and_rows, legal_seams,
                    paired_filler, random_chart, read_csv, sources, write_receipt)


def holes(width):
    return (-1, *range(1, width))


def end(at, hole, width):
    return at + width + (hole >= 0)


def apart(t, h, widths):
    return end(*t, widths[0]) <= h[0] or end(*h, widths[1]) <= t[0]


def read_span(body, at, hole, width):
    physical = body[at:end(at, hole, width)]
    if hole < 0:
        return physical, None
    return physical[:hole] + physical[hole + 1:], physical[hole]


def replay_span(body, at, hole, width):
    indices = [at + i + int(0 <= hole <= i) for i in range(width)]
    value = None if hole < 0 else body[at + hole]
    return tuple(body[i] for i in indices), value


def buckets(body, width, offsets):
    by_glyph = defaultdict(list)
    for hole in holes(width):
        used = [i + int(0 <= hole <= i) for i in offsets]
        for at in range(len(body) - end(0, hole, width) + 1):
            probe = body[at + used[0]]
            if all(body[at + i] == probe for i in used[1:]):
                by_glyph[probe].append((at, hole))
    return by_glyph


def candidates(bodies, words):
    widths = tuple(map(len, words))
    alpha_title, alpha_honor = alpha_indices(words)
    local = defaultdict(list)
    for panel, body in enumerate(bodies):
        titles = buckets(body, widths[0], (alpha_title,))
        companions = buckets(body, widths[1], alpha_honor)
        for glyph in titles.keys() & companions.keys():
            local[glyph].extend((panel, t, h) for t, h in product(titles[glyph], companions[glyph])
                                if apart(t, h, widths))
    for rows in local.values():
        for a, b in combinations(rows, 2):
            if a[0] != b[0]:
                yield a, b


def independent_candidates(bodies, words):
    tw, hw = map(len, words)
    title_alpha, honor_alpha = alpha_indices(words)
    assert honor_alpha == (0, hw - 1)
    endpoints = []
    for body in bodies:
        this = []
        for start, first in enumerate(body):
            for gap in (0, 1):
                last = start + hw - 1 + gap
                if last < len(body) and body[last] == first:
                    accepted_holes = range(1, hw) if gap else (-1,)
                    this.extend((first, (start, hole)) for hole in accepted_holes)
        endpoints.append(this)

    def title_spans(body, glyph, companion):
        for i, current in enumerate(body):
            if current != glyph:
                continue
            for hole in holes(tw):
                t = i - title_alpha - int(0 <= hole <= title_alpha)
                if t < 0 or t + tw + int(hole >= 0) > len(body):
                    continue
                h, skipped = companion
                if max(t, h) >= min(t + tw + int(hole >= 0), h + hw + int(skipped >= 0)):
                    yield t, hole

    for p, q in combinations(range(len(bodies)), 2):
        for (glyph, h), (other, v) in product(endpoints[p], endpoints[q]):
            if glyph != other:
                continue
            for t, u in product(title_spans(bodies[p], glyph, h),
                                title_spans(bodies[q], glyph, v)):
                yield (p, t, h), (q, u, v)


def read_layout(bodies, words, sites, extract):
    tw, hw = map(len, words)
    titles = []
    companions = []
    extras = []
    for panel, t, h in sites:
        head, interior_t = extract(bodies[panel], *t, tw)
        tail, interior_h = extract(bodies[panel], *h, hw)
        titles.append(head)
        companions.append(tail)
        extras.extend(v for v in (interior_t, interior_h) if v is not None)
    return tuple(titles), tuple(companions), tuple(extras)


def judge_separator(bodies, words, sites, independent=False):
    if independent:
        titles, companions, extras = read_layout(bodies, words, sites, replay_span)
        cap, forecasts = independent_aliases(words, titles, companions)
        fixed = len(set(extras)) <= 1 and not any(g in sum(titles + companions, ()) for g in extras)
    else:
        titles, companions, extras = read_layout(bodies, words, sites, read_span)
        cap, forecasts = judge_aliases(words, titles, companions)
        fixed = not extras or (extras.count(extras[0]) == len(extras) and
                               all(extras[0] not in span for span in titles + companions))
    return cap, fixed, forecasts, len(extras)


def tally(bodies, words, cuts, independent):
    projection = Counter()
    locked = Counter()
    counts = Counter()
    witnesses = []
    for sites in cuts:
        _, (t, _), (h, _) = sites[0]
        _, (u, _), (v, _) = sites[1]
        kind = "same" if (t < h) == (u < v) else "mixed"
        projection[kind] += 1
        cap, fixed, forecasts, added = judge_separator(bodies, words, sites, independent)
        locked[kind] += bool(forecasts)
        if cap is not None:
            counts[(kind, cap, fixed)] += 1
            witnesses.append((sites, kind, cap, fixed, forecasts, added))
    return {"projection": projection, "locked": locked,
            "counts": sorted((*label, n) for label, n in counts.items()),
            "witnesses": sorted(witnesses),
            "score": max(((1, -cap, int(fixed), forecasts, -added)
                          for _, _, cap, fixed, forecasts, added in witnesses), default=(0, 0, 0, 0, 0))}


def census(bodies, words, replay=False):
    main = list(candidates(bodies, words))
    result = tally(bodies, words, main, False)
    if replay:
        alternative = list(independent_candidates(bodies, words))
        assert sorted(main) == sorted(alternative)
        assert result == tally(bodies, words, alternative, True)
    for sites, _, cap, fixed, forecasts, added in result["witnesses"]:
        assert judge_separator(bodies, words, sites, True) == (cap, fixed, forecasts, added)
    return result


def plant(k, normalized, lengths, geometry, seed_start=42570000, membership=False):
    rng = random.Random(seed_start + k)
    cap, mixed, arm = 1 + membership + k // 16, (k // 8) % 2, ARMS[k % 2]
    first = (k // 2) % 2
    words = title, companion = normalized[arm]
    widths = tuple(map(len, words))
    sites = []
    for panel, direction in zip(sorted(rng.sample(range(len(lengths)), 2)), (first, first ^ mixed)):
        t, h = draw_off_row_sites(rng, (widths[0] + 1, widths[1] + 1), lengths[panel],
                                  geometry[panel], ORDERS[direction])
        sites.append((panel, (t, rng.randrange(1, widths[0])), (h, rng.randrange(1, widths[1]))))
    sites = tuple(sites)
    rho = next(token for token in title if token[0] == "ρ")
    alpha = next(token for token in title if token[0] == "α")
    tokens = sorted(set(title + companion))

    def with_separator(encoded, separator, hole):
        return encoded[:hole] + [separator] + encoded[hole:]

    for _ in range(4096):
        bank = rng.sample(GLYPHS, len(tokens) + cap + 1 + membership)
        chart = dict(zip(tokens, bank))
        separator, alternate = bank[-2:]
        rho_aliases = [chart[rho], *bank[len(tokens):len(tokens) + cap - 1]]
        alpha_aliases = (chart[alpha], bank[-3]) if membership else (chart[alpha], chart[alpha])
        positive = [[66] + [None] * (length - 1) for length in lengths]
        calls = 0
        for j, (panel, (t, mt), (h, mh)) in enumerate(sites):
            head = []
            for token in title:
                if token == rho:
                    head.append(rho_aliases[calls % cap])
                    calls += 1
                elif token == alpha:
                    head.append(alpha_aliases[j])
                else:
                    head.append(chart[token])
            tail = [chart[token] for token in companion]
            assert companion[0] == companion[-1] == alpha
            tail[0], tail[-1] = alpha_aliases[j], alpha_aliases[1 - j]
            positive[panel][t:t + widths[0] + 1] = with_separator(head, separator, mt)
            positive[panel][h:h + widths[1] + 1] = with_separator(tail, separator, mh)
        if legal_seams(positive):
            break
    else:
        raise Capped(f"separator plant {k} exhausted shared chart redraws")

    for _ in range(4096):
        split = random_chart(companion, None, rng)
        if separator in split.values() or all(split[token] == chart[token] for token in companion):
            continue
        changed = [body.copy() for body in positive]
        for panel, _, (h, mh) in sites:
            changed[panel][h:h + widths[1] + 1] = with_separator(
                [split[token] for token in companion], separator, mh)
        if legal_seams(changed):
            break
    else:
        raise Capped(f"separator plant {k} exhausted changed chart redraws")

    positive, changed = paired_filler(positive, changed, rng)
    disrupted = [list(body) for body in positive]
    panel, (t, mt), _ = sites[0]
    disrupted[panel][t + mt] = alternate
    assert legal_seams(disrupted)
    return cap, ("mixed" if mixed else "same"), arm, sites, (positive, changed, tuple(map(tuple, disrupted)))


def menu_count(lengths, widths):
    tw, hw = widths
    per_panel = []
    for length in lengths:
        count = 0
        for t, h in product(holes(tw), holes(hw)):
            spare = length - end(0, t, tw) - end(0, h, hw)
            count += (spare + 1) * (spare + 2) // 2
        per_panel.append(count)
    same = 2 * len(ARMS) * sum(a * b for a, b in combinations(per_panel, 2))
    return {"same": same, "mixed": same}


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    words = normalized[ARMS[0]]
    lengths = list(map(len, bodies))
    menu = menu_count(lengths, tuple(map(len, words)))
    eye = census(bodies, words, replay=True)
    assert eye == census(bodies, normalized[ARMS[1]], replay=True)
    controls, nulls = [], defaultdict(list)
    stopped = None

    def time_check():
        if perf_counter() - started > 1200:
            raise Capped("1200-second elapsed budget exhausted")

    def concise(row):
        return {key: value for key, value in row.items() if key != "witnesses"}

    try:
        for k in range(32):
            time_check()
            wanted, mode, arm, sites, packets = plant(k, normalized, lengths, geometry)
            row = {"case": k, "cap": wanted, "mode": mode, "arm": arm, "sites": sites}
            local_words = normalized[arm]
            for name, packet in zip(("positive", "changed", "different_separator"), packets):
                marked = judge_separator(packet, local_words, sites)
                assert marked == judge_separator(packet, local_words, sites, independent=True)
                measured = census(packet, local_words, replay=True)
                assert (marked[0] is not None) == any(item[0] == sites for item in measured["witnesses"])
                row[name] = {"designated": marked, **concise(measured)}
            controls.append(row)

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
            packet = shuffle_suffix(bodies, 42572000 + r)
            nulls["cipher"].append(verify_null(packet, words, r in (0, 198)))
    except Capped as error:
        stopped = str(error)

    score = eye["score"]
    tails = {}
    if len(nulls["source"]) == 30:
        tails["source"] = [sum(row["score"] >= score for row in nulls["source"]), 30]
    if len(nulls["cipher"]) == 199:
        tails["cipher"] = [1 + sum(row["score"] >= score for row in nulls["cipher"]), 200]
    calls = {"positive": sum(row["positive"]["designated"][:2] == (row["cap"], True)
                             for row in controls),
             "changed": sum(bool(row["changed"]["score"][0]) for row in controls),
             "different_separator": sum(row["different_separator"]["designated"][:2] ==
                                        (row["cap"], False) for row in controls)}
    receipt = {"menu": menu, "eye": eye, "calls": calls, "controls": controls,
               "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("separator.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
