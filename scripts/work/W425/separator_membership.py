"""Screen optional internal separators with set-valued W425 forecasts."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from aliases import independent_aliases
from all_starts import Capped, shuffle_suffix
from membership import compatible_ending_keys, independent_judge, member_judge, support_words
from replay import check_physical, independent_sources
from screen import ARMS, JSON, PANELS, body_and_rows, read_csv, sources, write_receipt
from separator import end, holes, menu_count, plant, read_layout, read_span, replay_span


def word_locations(words):
    title, companion = words
    alpha, iota, tau = [next(token for token in title if token[0] == c) for c in ("α", "ι", "τ")]
    pos_t = (title.index(alpha), title.index(iota),
             *(i for i, token in enumerate(title) if token == tau))
    pos_h = (0, len(companion) - 1, companion.index(iota), companion.index(tau))
    assert len(pos_t) == 4 and companion[0] == companion[-1] == alpha
    return pos_t, pos_h


def projections(body, width, wanted, independent):
    frames = defaultdict(list)
    for hole in holes(width):
        size = end(0, hole, width)
        for at in range(len(body) - size + 1):
            if independent:
                flat, _ = replay_span(body, at, hole, width)
                key = tuple(flat[i] for i in wanted)
            else:
                key = tuple(body[at + i + int(0 <= hole <= i)] for i in wanted)
            frames[(at, at + size, key)].append(hole)
    return tuple((start, stop, key, tuple(skips)) for (start, stop, key), skips in frames.items())


def compatible(p, q):
    return max(p[0], q[0]) >= min(p[1], q[1])


def demands(values):
    values = tuple(sorted(values))
    return (values, values[::-1]) if len(values) == 2 else ((values[0], None), (None, values[0]))


def index_titles(titles):
    index = defaultdict(list)
    for record in titles:
        a, i, _, _ = record[2]
        for key in ((a, i), (a, None), (None, i), (None, None)):
            index[key].append(record)
    return index


def indexed_titles(left, right, needed_a, needed_i, h, v):
    observed = set()
    for (a, b), (i, j) in product(demands(needed_a), demands(needed_i)):
        for t, u in product(left.get((a, i), ()), right.get((b, j), ())):
            if compatible(t, h) and compatible(u, v):
                observed.add((t, u))
    return observed


def direct_titles(left, right, needed_a, needed_i, h, v):
    l, pool_l = left
    r, pool_r = right
    if len(needed_a) == 2:
        a, b = needed_a
        groups = ((pool_l[a], pool_r[b]), (pool_l[b], pool_r[a]))
    else:
        a = next(iter(needed_a))
        groups = ((pool_l[a], r), ([t for t in l if t[2][0] != a], pool_r[a]))
    return ((t, u) for ts, us in groups for t, u in product(ts, us)
            if needed_i <= {t[2][1], u[2][1]} and compatible(t, h) and compatible(u, v))


def direct_index(titles):
    sharing = defaultdict(list)
    for row in titles:
        sharing[row[2][0]].append(row)
    return titles, sharing


def holdout_pairs(left, right):
    singles = [key for key in right if len(key) == 1]
    doubles = defaultdict(list)
    for key in right:
        if len(key) == 2:
            for value in key:
                doubles[value].append(key)
    for key, records in left.items():
        for other in compatible_ending_keys(key, singles, doubles, right):
            yield from product(records, right[other])


def projected_sites(bodies, words, independent=False):
    tw, hw = map(len, words)
    pos_t, pos_h = word_locations(words)
    t_rows = [projections(body, tw, pos_t, independent) for body in bodies]
    titles = [(direct_index if independent else index_titles)(rows) for rows in t_rows]
    h_rows = [projections(body, hw, pos_h, independent) for body in bodies]
    companions = []
    for records in h_rows:
        grouped = defaultdict(list)
        for window in records:
            grouped[tuple(sorted(set(window[2][:2])))].append(window)
        companions.append(grouped)
    # Independent title enumeration uses only the one-token alpha index and
    # checks iota by direct inclusion before intersecting the tau aliases.
    selector = direct_titles if independent else indexed_titles
    for p, q in combinations(range(len(bodies)), 2):
        for h, v in holdout_pairs(companions[p], companions[q]):
            needed_a = set(h[2][:2] + v[2][:2])
            needed_i = {h[2][2], v[2][2]}
            needed_tau = {h[2][3], v[2][3]}
            for t, u in selector(titles[p], titles[q], needed_a, needed_i, h, v):
                if not needed_tau <= set(t[2][2:] + u[2][2:]):
                    continue
                for ht, hh, hu, hv in product(t[3], h[3], u[3], v[3]):
                    yield (p, (t[0], ht), (h[0], hh)), (q, (u[0], hu), (v[0], hv))


def judge_frame(bodies, words, sites, independent=False):
    extract = replay_span if independent else read_span
    judgment = independent_judge if independent else member_judge
    titles, companions, extras = read_layout(bodies, words, sites, extract)
    locked, cap = judgment(words, titles, companions)
    fixed = len(set(extras)) <= 1 and not (set(extras) & set(sum(titles + companions, ())))
    return locked, cap, fixed, len(extras)


def summarize(bodies, words, frames, independent):
    counts = Counter()
    fits = []
    for sites in frames:
        (_, (t, _), (h, _)), (_, (u, _), (v, _)) = sites
        order = "same" if (t < h) == (u < v) else "mixed"
        locked, cap, fixed, added = judge_frame(bodies, words, sites, independent)
        assert locked
        counts[(order, "all_forecasts")] += 1
        if cap is not None:
            counts[(order, "fixed" if fixed else "arbitrary_only")] += 1
            fits.append((sites, order, cap, fixed, added))
    score = max(((1, -cap, int(fixed), 8, -added) for _, _, cap, fixed, added in fits),
                default=(0, 0, 0, 0, 0))
    return {"counts": sorted((*label, n) for label, n in counts.items()), "score": score,
            "witnesses": sorted(fits)}


def census(bodies, words, replay=False):
    frames = list(projected_sites(bodies, words))
    assert len(frames) == len(set(frames))
    row = summarize(bodies, words, frames, independent=False)
    if replay:
        other = list(projected_sites(bodies, words, independent=True))
        assert sorted(frames) == sorted(other)
        assert row == summarize(bodies, words, other, independent=True)
    for sites, _, cap, fixed, added in row["witnesses"]:
        assert judge_frame(bodies, words, sites, independent=True) == (True, cap, fixed, added)
    return row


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
            wanted, mode, arm, sites, packets = plant(k, normalized, lengths, geometry,
                                                    seed_start=42580000, membership=True)
            row = {"case": k, "cap": wanted, "mode": mode, "arm": arm, "sites": sites}
            local_words = normalized[arm]
            for name, packet in zip(("positive", "changed", "different_separator"), packets):
                marked = judge_frame(packet, local_words, sites)
                assert marked == judge_frame(packet, local_words, sites, independent=True)
                titles, companions, _ = read_layout(packet, local_words, sites, replay_span)
                singleton = independent_aliases(local_words, titles, companions)
                measured = census(packet, local_words, replay=True)
                assert (marked[1] is not None) == any(item[0] == sites for item in measured["witnesses"])
                row[name] = {"designated": marked, "singleton_designated": singleton,
                             **concise(measured)}
            controls.append(row)

        def verify_null(packet, forms, endpoint):
            measured = census(packet, forms, replay=endpoint)
            if not endpoint and eye["score"][0] and measured["score"] >= eye["score"]:
                assert measured == census(packet, forms, replay=True)
            return concise(measured)

        for r, (positions, forms) in enumerate(support_words(words)):
            time_check()
            nulls["source"].append({"positions": positions, **verify_null(bodies, forms, r in (0, 29))})
        for r in range(99):
            time_check()
            packet = shuffle_suffix(bodies, 42582000 + r)
            nulls["cipher"].append(verify_null(packet, words, r in (0, 98)))
    except Capped as error:
        stopped = str(error)

    score = eye["score"]
    tails = {}
    if len(nulls["source"]) == 30:
        tails["source"] = [sum(row["score"] >= score for row in nulls["source"]), 30]
    if len(nulls["cipher"]) == 99:
        tails["cipher"] = [1 + sum(row["score"] >= score for row in nulls["cipher"]), 100]
    calls = {"positive": sum(row["positive"]["designated"][:3] == (True, row["cap"], True)
                             for row in controls),
             "singleton_positive": sum(bool(row["positive"]["singleton_designated"][1])
                                       for row in controls),
             "changed": sum(bool(row["changed"]["score"][0]) for row in controls),
             "different_separator": sum(row["different_separator"]["designated"][:3] ==
                                        (True, row["cap"], False) for row in controls)}
    receipt = {"menu": menu, "eye": eye, "calls": calls, "controls": controls,
               "nulls": nulls, "tails": tails, "cap": stopped,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("separator_membership.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
