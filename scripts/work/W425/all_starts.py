"""Exhaust placements for the frozen W425 literals and an injective chart."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from replay import check_physical, independent_judge, independent_sources, same_equalities
from screen import (ARMS, JSON, ORDERS, PANELS, body_and_rows, crop, judge, make_packets,
                    read_csv, sources, write_receipt)


class Capped(Exception):
    """A fixed elapsed or rejection-sampling budget was exhausted."""


def signature(sequence):
    names = {}
    return tuple(names.setdefault(value, len(names)) for value in sequence)


def accepted_windows(body, word):
    need = signature(word)
    for start in range(len(body) - len(word) + 1):
        span = body[start:start + len(word)]
        if signature(span) == need:
            yield start, span


def independent_windows(body, word):
    for start in range(len(body) - len(word) + 1):
        span = body[start:start + len(word)]
        if same_equalities(word, span):
            yield start, span


def ordered(t, h, widths, order):
    return t + widths[0] <= h if order == ORDERS[0] else h + widths[1] <= t


def title_cuts_and_companions(bodies, geometry, words, extract):
    accepted = []
    counts = []
    for word in words:
        cuts = [tuple(extract(body, word)) for body in bodies]
        accepted.append(cuts)
        this_word = []
        for body, rows, valid in zip(bodies, geometry, cuts):
            ends = tuple(start + size for start, size in rows)
            within = 0
            for start in range(len(body) - len(word) + 1):
                row_end = next(end for end in ends if end > start)
                within += start + len(word) <= row_end
            this_word.append({"windows": len(body) - len(word) + 1, "within_row": within,
                              "accepted": [(start, span, start + len(word) <=
                                            next(end for end in ends if end > start))
                                           for start, span in valid]})
        counts.append(this_word)
    return accepted, counts


def evaluate(bodies, geometry, words):
    (titles, companions), windows = title_cuts_and_companions(
        bodies, geometry, words, accepted_windows)
    widths = tuple(map(len, words))
    title_chart = defaultdict(list)
    companion_chart = defaultdict(list)
    for panel, (title_cuts, companion_cuts) in enumerate(zip(titles, companions)):
        for start, glyphs in title_cuts:
            title_chart[glyphs].append((panel, start))
        for start, glyphs in companion_cuts:
            companion_chart[glyphs].append((panel, start))

    title_pairs = 0
    witnesses = []
    for tg, locations in title_chart.items():
        for (p, t1), (q, t2) in combinations(locations, 2):
            if p == q:
                continue
            title_pairs += 1
            for hg, h_locations in companion_chart.items():
                if not judge(words, (tg, tg), (hg, hg))[3]:
                    continue
                p_cuts = [start for panel, start in h_locations if panel == p]
                q_cuts = [start for panel, start in h_locations if panel == q]
                for h1, h2 in product(p_cuts, q_cuts):
                    for order in ORDERS:
                        if ordered(t1, h1, widths, order) and ordered(t2, h2, widths, order):
                            sites = ((p, t1, h1), (q, t2, h2))
                            score = judge(words, *crop(bodies, sites, widths))[3]
                            witnesses.append((order, sites, score))
    return result(windows, title_pairs, witnesses)


def independent_evaluate(bodies, geometry, words):
    (titles, companions), windows = title_cuts_and_companions(
        bodies, geometry, words, independent_windows)
    widths = tuple(map(len, words))
    same_title = Counter((panel, tg) for panel, cuts in enumerate(titles) for _, tg in cuts)
    title_pairs = sum(count * same_title.get((other, tg), 0)
                      for (panel, tg), count in same_title.items()
                      for other in range(panel + 1, len(bodies)))
    local = defaultdict(list)
    for panel, (title_cuts, companion_cuts) in enumerate(zip(titles, companions)):
        for (t, tg), (h, hg) in product(title_cuts, companion_cuts):
            if not same_equalities(words[0] + words[1], tg + hg):
                continue
            if t + widths[0] <= h:
                order = ORDERS[0]
            elif h + widths[1] <= t:
                order = ORDERS[1]
            else:
                continue
            local[(tg + hg, order)].append((panel, t, h))
    witnesses = []
    for (_, order), locations in local.items():
        for a, b in combinations(locations, 2):
            if a[0] != b[0]:
                score = independent_judge(words, *crop(bodies, (a, b), widths))[3]
                assert score
                witnesses.append((order, (a, b), score))
    return result(windows, title_pairs, witnesses)


def result(windows, title_pairs, witnesses):
    return {"windows": windows, "title_pairs": title_pairs, "witnesses": sorted(witnesses),
            "score": max((row[-1] for row in witnesses), default=0)}


def whole_menu(bodies, geometry, arms):
    tally = {}
    for arm, words in arms.items():
        measured = evaluate(bodies, geometry, words)
        assert measured == independent_evaluate(bodies, geometry, words)
        tally[arm] = measured
    if len(arms) == 2:
        assert tally[ARMS[0]] == tally[ARMS[1]]
    return tally


def draws_source(words, r):
    n = len(words[ARMS[0]][0])
    rng = random.Random(42521000 + r)
    indices = list(range(n))
    for _ in range(4096):
        rng.shuffle(indices)
        title = tuple(words[ARMS[0]][0][i] for i in indices)
        if all(a != b for a, b in zip(title, title[1:])):
            return {arm: (tuple(title[i] for i in indices), companion)
                    for arm, (title, companion) in words.items()}
    raise Capped(f"source draw {r} exhausted the rejection cap")


def shuffle_suffix(bodies, seed, prefix=25):
    rng = random.Random(seed)
    result = []
    for panel, body in enumerate(bodies):
        keep = body[:prefix]
        suffix = list(body[prefix:])
        for _ in range(4096):
            rng.shuffle(suffix)
            new = keep + tuple(suffix)
            if all(a != b for a, b in zip(new, new[1:])):
                assert Counter(body) == Counter(new)
                result.append(new)
                break
        else:
            raise Capped(f"seed {seed}, panel {panel} exhausted the rejection cap")
    return tuple(result)


def draw_sites(k, widths, lengths, geometry):
    rng = random.Random(42520000 + k)
    order, arm = ORDERS[k % 2], ARMS[k // 2 % 2]
    sites = []
    for panel in sorted(rng.sample(range(len(lengths)), 2)):
        sites.append((panel, *draw_off_row_sites(rng, widths, lengths[panel], geometry[panel], order)))
    return rng, order, arm, tuple(sites)


def draw_off_row_sites(rng, widths, length, geometry, order):
    forbidden = {start for start, _ in geometry}
    starts = [[i for i in range(length - width + 1) if i not in forbidden] for width in widths]
    return rng.choice([(t, h) for t, h in product(*starts) if ordered(t, h, widths, order)])


def concise(tally):
    return {arm: {"title_pairs": row["title_pairs"], "score": row["score"],
                  "title_windows": sum(len(panel["accepted"]) for panel in row["windows"][0])}
            for arm, row in tally.items()}


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    widths = tuple(map(len, normalized[ARMS[0]]))
    lengths = list(map(len, bodies))
    window_pairs = [(n - sum(widths) + 1) * (n - sum(widths) + 2) // 2 for n in lengths]
    menu = 2 * len(ARMS) * sum(a * b for a, b in combinations(window_pairs, 2))
    eye = whole_menu(bodies, geometry, normalized)
    controls, nulls = [], defaultdict(list)
    stopped = None

    def time_check():
        if perf_counter() - started > 900:
            raise Capped("900-second elapsed budget exhausted")

    try:
        for k in range(32):
            time_check()
            rng, order, arm, sites = draw_sites(k, widths, lengths, geometry)
            words = normalized[arm]
            packets = make_packets(words, sites, lengths, rng)
            row = {"case": k, "order": order, "arm": arm, "sites": sites}
            for name, packet in zip(("positive", "changed"), packets):
                tally = whole_menu(packet, geometry, normalized)
                spans = crop(packet, sites, widths)
                designated = judge(words, *spans)[3]
                assert designated == independent_judge(words, *spans)[3]
                row[name] = {"designated": designated, "whole": concise(tally)}
            controls.append(row)
        for r in range(199):
            time_check()
            source = draws_source(normalized, r)
            nulls["source"].append(concise(whole_menu(bodies, geometry, source)))
            cipher = shuffle_suffix(bodies, 42522000 + r)
            nulls["cipher"].append(concise(whole_menu(cipher, geometry, normalized)))
    except Capped as error:
        stopped = str(error)

    score = max(row["score"] for row in eye.values())
    tails = {law: [1 + sum(max(row["score"] for row in draw.values()) >= score for draw in draws),
                   len(draws) + 1] if len(draws) == 199 else None for law, draws in nulls.items()}
    calls = {name: sum(any(v["score"] for v in ctrl[name]["whole"].values()) for ctrl in controls)
             for name in ("positive", "changed")}
    receipt = {"menu": menu, "layouts_per_panel_per_order": window_pairs, "eye": eye,
               "controls": controls, "calls": calls, "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("all_starts.json", receipt)
    print(json.dumps({"menu": menu, "eye": concise(eye), "calls": calls, "tails": tails,
                      "cap": stopped, "elapsed_seconds": receipt["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
