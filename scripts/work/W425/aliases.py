"""Exact all-starts alias-cap census conditioned on a mandatory forecast."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import perf_counter

from all_starts import Capped, draw_off_row_sites, shuffle_suffix
from replay import check_physical, independent_sources
from screen import (ARMS, GLYPHS, JSON, ORDERS, PANELS, body_and_rows, crop, legal_seams,
                    paired_filler, random_chart, read_csv, relabel_companion, sources, write_receipt)


def mandatory_token(words):
    title, companion = words
    counts = Counter(token for token in companion if token in title)
    repeat = [token for token, count in counts.items() if count > 1]
    assert len(counts) == 3 and sum(counts.values()) in (3, 4)
    if repeat:
        return repeat[0]
    return max(counts, key=title.count)


def offsets(word, token):
    return tuple(i for i, current in enumerate(word) if current == token)


def position_index(body, width, positions):
    by_glyph = defaultdict(list)
    for start in range(len(body) - width + 1):
        first = body[start + positions[0]]
        if all(body[start + i] == first for i in positions[1:]):
            by_glyph[first].append(start)
    return by_glyph


def primary_candidates(bodies, words):
    pivot = mandatory_token(words)
    title, companion = words
    by_glyph = defaultdict(list)
    for panel, body in enumerate(bodies):
        title_starts = position_index(body, len(title), offsets(title, pivot))
        companion_starts = position_index(body, len(companion), offsets(companion, pivot))
        for glyph in sorted(title_starts.keys() & companion_starts.keys()):
            for t, h in product(title_starts[glyph], companion_starts[glyph]):
                if t + len(title) <= h or h + len(companion) <= t:
                    by_glyph[glyph].append((panel, t, h))
    for group in by_glyph.values():
        for a, b in combinations(group, 2):
            if a[0] != b[0]:
                yield a, b


def independent_candidates(bodies, words):
    title, companion = words
    shared = list(dict.fromkeys(token for token in companion if token in title))
    required = [token for token in shared if companion.count(token) == 2]
    if not required:
        most = max(title.count(token) for token in shared)
        required = [next(token for token in shared if title.count(token) == most)]
    pivot = required[0]
    holders = []
    for panel, body in enumerate(bodies):
        entries = []
        for h in range(len(body) - len(companion) + 1):
            tail = {body[h + i] for i, token in enumerate(companion) if token == pivot}
            if len(tail) != 1:
                continue
            glyph = next(iter(tail))
            for t in range(len(body) - len(title) + 1):
                if max(t, h) < min(t + len(title), h + len(companion)):
                    continue
                if {body[t + i] for i, token in enumerate(title) if token == pivot} == tail:
                    entries.append((glyph, t, h))
        holders.append(entries)
    for p, q in combinations(range(len(bodies)), 2):
        for (glyph_p, tp, hp), (glyph_q, tq, hq) in product(holders[p], holders[q]):
            if glyph_p == glyph_q:
                yield (p, tp, hp), (q, tq, hq)


def judge_aliases(words, titles, companions):
    title, companion = words
    aliases = defaultdict(set)
    for glyphs in titles:
        for token, glyph in zip(title, glyphs):
            aliases[token].add(glyph)
    locked = {token: next(iter(glyphs)) for token, glyphs in aliases.items() if len(glyphs) == 1}
    predictions = [(i, locked[token]) for i, token in enumerate(companion) if token in locked]
    types = {companion[i] for i, _ in predictions}
    if len(types) < 2 or len(predictions) < 3:
        return None, 0
    if not all(span[i] == glyph for span in companions for i, glyph in predictions):
        return None, 0

    for glyphs in companions:
        for token, glyph in zip(companion, glyphs):
            aliases[token].add(glyph)
    score = 2 * len(predictions)
    used = sum(len(glyphs) for glyphs in aliases.values())
    if used != len(set().union(*aliases.values())):
        return None, score
    return max(map(len, aliases.values())), score


def independent_aliases(words, titles, companions):
    title, companion = words
    forecasts = []
    predicted = set()
    for i, token in enumerate(companion):
        t_positions = [j for j, current in enumerate(title) if token == current]
        if not t_positions:
            continue
        first = titles[0][t_positions[0]]
        if all(span[j] == first for span in titles for j in t_positions):
            forecasts.append((i, first))
            predicted.add(token)
    if len(predicted) < 2 or len(forecasts) < 3:
        return None, 0
    if any(companions[0][i] != glyph or companions[1][i] != glyph for i, glyph in forecasts):
        return None, 0
    score = 2 * len(forecasts)
    meanings = {}
    for token, glyph in zip(title * 2 + companion * 2, sum(titles, ()) + sum(companions, ())):
        if meanings.setdefault(glyph, token) != token:
            return None, score
    return max(Counter(meanings.values()).values()), score


def census(bodies, words, candidate_function, judge):
    stats = {kind: {"pivot": 0, "locked": 0, "bounds": Counter()} for kind in ("same", "mixed")}
    widths = tuple(map(len, words))
    witnesses = []
    for sites in candidate_function(bodies, words):
        (_, t1, h1), (_, t2, h2) = sites
        kind = "same" if (t1 < h1) == (t2 < h2) else "mixed"
        row = stats[kind]
        row["pivot"] += 1
        spans = crop(bodies, sites, widths)
        cap, score = judge(words, *spans)
        row["locked"] += bool(score)
        if cap is not None:
            row["bounds"][cap] += 1
            witnesses.append((sites, kind, cap, score))
    return {"stats": stats, "witnesses": sorted(witnesses),
            "score": max(((1, -cap, score) for _, _, cap, score in witnesses), default=(0, 0, 0))}


def checked(bodies, words):
    measured = census(bodies, words, primary_candidates, judge_aliases)
    assert measured == census(bodies, words, independent_candidates, independent_aliases)
    return measured


def alias_plant(k, normalized, lengths, geometry, seed_start=42530000):
    rng = random.Random(seed_start + k)
    cap = k // 16 + 1
    mixed = (k // 8) % 2
    mode = "mixed" if mixed else "same"
    arm = ARMS[k % 2]
    first = (k // 2) % 2
    directions = ORDERS[first], ORDERS[first ^ mixed]
    words = title, companion = normalized[arm]
    pivot = next(token for token in title if token[0] == "ρ")
    tokens = sorted(set(title + companion))
    widths = tuple(map(len, words))
    panels = sorted(rng.sample(range(len(lengths)), 2))
    sites = tuple((panel, *draw_off_row_sites(rng, widths, lengths[panel],
                                             geometry[panel], direction))
                  for panel, direction in zip(panels, directions))

    def blank():
        return [[66] + [None] * (length - 1) for length in lengths]

    for _ in range(4096):
        bank = rng.sample(GLYPHS, len(tokens) + cap - 1)
        names = dict(zip(tokens, bank))
        rho = [names[pivot]] + bank[len(tokens):]
        index = 0
        positive = blank()
        for panel, t, h in sites:
            for i, token in enumerate(title):
                if token == pivot:
                    positive[panel][t + i] = rho[index % cap]
                    index += 1
                else:
                    positive[panel][t + i] = names[token]
            positive[panel][h:h + len(companion)] = [names[token] for token in companion]
        if legal_seams(positive):
            break
    else:
        raise Capped(f"alias plant {k} exhausted shared chart redraws")

    for _ in range(4096):
        split = random_chart(companion, None, rng)
        if all(names[token] == split[token] for token in companion):
            continue
        changed = [body.copy() for body in positive]
        for panel, _, h in sites:
            changed[panel][h:h + len(companion)] = [split[token] for token in companion]
        if legal_seams(changed):
            break
    else:
        raise Capped(f"alias plant {k} exhausted split chart redraws")
    packets = paired_filler(positive, changed, rng)
    return cap, mode, arm, sites, packets


def layout_count(lengths, widths):
    n = [length - sum(widths) + 1 for length in lengths]
    by_order = [value * (value + 1) // 2 for value in n]
    same = 2 * len(ARMS) * sum(a * b for a, b in combinations(by_order, 2))
    return {"same": same, "mixed": same}


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    lengths = list(map(len, bodies))
    words = normalized[ARMS[0]]
    menu = layout_count(lengths, tuple(map(len, words)))
    eye = checked(bodies, words)
    assert eye == checked(bodies, normalized[ARMS[1]])
    assert tuple(map(len, words)) == (12, 8)

    def time_check():
        if perf_counter() - started > 900:
            raise Capped("900-second elapsed budget exhausted")

    controls, nulls = [], defaultdict(list)
    stopped = None
    try:
        for k in range(64):
            time_check()
            wanted, mode, arm, sites, packets = alias_plant(k, normalized, lengths, geometry)
            plant_words = normalized[arm]
            row = {"case": k, "cap": wanted, "mode": mode, "arm": arm, "sites": sites}
            for name, packet in zip(("positive", "changed"), packets):
                spans = crop(packet, sites, tuple(map(len, words)))
                marked = judge_aliases(plant_words, *spans)
                assert marked == independent_aliases(plant_words, *spans)
                measured = checked(packet, plant_words)
                row[name] = {"designated": marked, "score": measured["score"],
                             "counts": measured["stats"]}
            controls.append(row)

        draws = random.Random(42533000).sample(list(permutations(range(7)))[1:], 399)
        for r, permutation in enumerate(draws):
            time_check()
            cipher = checked(shuffle_suffix(bodies, 42532000 + r), words)
            source = checked(bodies, relabel_companion(words, permutation))
            for name, measured in (("cipher", cipher), ("source", source)):
                nulls[name].append({"score": measured["score"], "counts": measured["stats"]})
    except Capped as error:
        stopped = str(error)

    score = eye["score"]
    tails = {law: [1 + sum(draw["score"] >= score for draw in items), 400]
             if len(items) == 399 else None for law, items in nulls.items()}
    calls = {"positive": sum(row["positive"]["designated"][0] == row["cap"] for row in controls),
             "changed": sum(bool(row["changed"]["score"][0]) for row in controls)}
    receipt = {"menu": menu, "eye": eye, "calls": calls, "controls": controls,
               "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("aliases.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
