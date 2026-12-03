"""Exhaust forward placements using an index of legal placeholder charts."""

import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from time import perf_counter

import gap_screen
import independent
import screen


FIELDS = screen.FIELDS
CAPS = (1, 3, 83)
NULL_COUNT = 99
OUTPUT = screen.OUTPUT.with_name("all_gaps.json")
POP_COUNTS = bytes(bin(i).count("1") for i in range(256))


@dataclass
class Site:
    place: tuple
    glyphs: tuple
    chart: tuple
    cap: int


def total_menu(lengths):
    head, tail = (sum(map(len, FIELDS[i:i + 2])) for i in (0, 2))
    same = sum(math.comb(length - head - tail + 4, 4)
               for length in lengths if length >= head + tail)
    distinct = sum(math.comb(a - head + 2, 2) * math.comb(b - tail + 2, 2)
                   for i, a in enumerate(lengths) for j, b in enumerate(lengths) if i != j)
    # Independently sum over spacings and all positions of the start of the head.
    by_gaps = sum(max(0, length - head - g - start - tail - h + 1)
                  for length in lengths for g in range(length - head + 1)
                  for start in range(length - head - g + 1)
                  for h in range(max(0, length - head - g - start - tail + 1)))
    assert by_gaps == same
    return same, distinct


def local_sites(bodies, fields):
    first, second = map(len, fields)
    literals = "".join(fields)
    sites = []
    for body_index, body in enumerate(bodies):
        windows = []
        for word in fields:
            windows.append([
                (at, body[at:at + len(word)]) for at in range(len(body) - len(word) + 1)
                if screen.chart_for(word, body[at:at + len(word)]) is not None
            ])
        for (start, left), (next_start, right) in product(*windows):
            gap = next_start - start - first
            if gap < 0:
                continue
            chart = screen.chart_for(literals, left + right)
            if chart is not None:
                sites.append(Site((body_index, start, gap), (left, right),
                                  chart, screen.chart_cap(chart)))
    return sites


def byte_masks(sites, getter):
    width = (len(sites) + 7) // 8
    masks = defaultdict(lambda: bytearray(width))
    for i, site in enumerate(sites):
        byte, bit = divmod(i, 8)
        need = 1 << bit
        for key in getter(site):
            masks[key][byte] |= need
    return {key: int.from_bytes(mask, "little") for key, mask in masks.items()}


def compatible_ending(tails, lengths):
    by_at = byte_masks(tails, lambda s: ((s.place[0], s.place[1]),))
    onward = []
    for b, width in enumerate(lengths):
        from_end = [0] * (width + 1)
        for start in range(width - 1, -1, -1):
            from_end[start] = from_end[start + 1] | by_at.get((b, start), 0)
        onward.append(from_end)
    return onward


def population(mask):
    binary = mask.to_bytes((mask.bit_length() + 7) // 8, "little")
    return sum(binary.translate(POP_COUNTS))


def prediction_masks(compatible, head, long_mask, short_mask):
    atleast = [compatible]
    has_long, has_short = 0, 0
    for glyph in head.chart[0]:
        long = long_mask.get(glyph, 0) & compatible
        short = short_mask.get(glyph, 0) & compatible
        has_long |= long
        has_short |= short
        used = long | short
        if not used:
            continue
        new_peak = atleast[-1] & used
        for i in range(len(atleast) - 1, 0, -1):
            atleast[i] |= atleast[i - 1] & used
        if new_peak:
            atleast.append(new_peak)
    has_both = has_long & has_short
    return [mask & has_both for mask in atleast]


def summary():
    return {str(cap): {"exact": [0, 0], "qualified": [0, 0], "score": 0,
                       "best": None, "first": None} for cap in CAPS}


def record_first(stage, key):
    if stage["first"] is None or key < stage["first"]:
        stage["first"] = key


def record_best(stage, value, key):
    if value > stage["score"] or (value == stage["score"] and key < stage["best"]):
        stage["score"] = value
        stage["best"] = key


def count_results(stats, head, tails, legal, predictions, same_mask):
    if not legal:
        return
    stats["exact"][0] += population(legal & same_mask)
    stats["exact"][1] += population(legal & ~same_mask)
    i = (legal & -legal).bit_length() - 1
    record_first(stats, head.place + tails[i].place)
    if len(predictions) > 4:
        qualified = legal & predictions[4]
        stats["qualified"][0] += population(qualified & same_mask)
        stats["qualified"][1] += population(qualified & ~same_mask)
        for power in range(len(predictions) - 1, 3, -1):
            best = legal & predictions[power]
            if best:
                k = (best & -best).bit_length() - 1
                record_best(stats, power, head.place + tails[k].place)
                break


def indexed_scan(bodies, fields=FIELDS):
    heads = local_sites(bodies, fields[:2])
    tails = local_sites(bodies, fields[2:])
    stats = summary()
    all_tails = (1 << len(tails)) - 1
    glyph_mask = byte_masks(tails, lambda s: s.chart[0])
    pair_mask = byte_masks(tails, lambda s: s.chart[0].items())
    long_mask = byte_masks(tails, lambda s: s.glyphs[0])
    short_mask = byte_masks(tails, lambda s: s.glyphs[1])
    cap3 = byte_masks(tails, lambda s: (s.cap <= 3,)).get(True, 0)
    endings = compatible_ending(tails, list(map(len, bodies)))
    named_width = sum(map(len, fields[:2]))
    for head in heads:
        b, start, gap = head.place
        same = endings[b][0]
        valid = (all_tails ^ same) | endings[b][start + gap + named_width]
        for glyph, letter in head.chart[0].items():
            invalid = glyph_mask.get(glyph, 0) ^ pair_mask.get((glyph, letter), 0)
            valid &= ~invalid
            if not valid:
                break
        if not valid:
            continue
        predictions = prediction_masks(valid, head, long_mask, short_mask)
        count_results(stats["83"], head, tails, valid, predictions, same)
        if head.cap <= 3:
            small = cap3 & valid
            one, three = 0, 0
            while small:
                bit = small & -small
                i = bit.bit_length() - 1
                needed = screen.merged_cap(head.chart, tails[i].chart)
                if needed <= 3:
                    three |= bit
                    if needed == 1:
                        one |= bit
                small ^= bit
            count_results(stats["1"], head, tails, one, predictions, same)
            count_results(stats["3"], head, tails, three, predictions, same)
    return stats, (Counter(s.cap for s in heads), Counter(s.cap for s in tails))


def exhaustive_sites(bodies, fields):
    """Use direct coordinate equations. Retain all local charts, with no cap."""
    first, second = map(len, fields)
    letters = "".join(fields)
    records = []
    for b, row in enumerate(bodies):
        for at in range(len(row) - first - second + 1):
            for other in range(at + first, len(row) - second + 1):
                glyphs = tuple(row[i] for i in range(at, at + first))
                glyphs += tuple(row[i] for i in range(other, other + second))
                pairs = set(zip(glyphs, letters))
                if len({g for g, _ in pairs}) != len(pairs):
                    continue
                count = Counter(c for _, c in pairs)
                records.append(((b, at, other - at - first), glyphs,
                                frozenset(pairs), max(count.values()), other + second))
    return records


def scalar_scan(bodies, fields=FIELDS):
    heads = exhaustive_sites(bodies, fields[:2])
    tails = exhaustive_sites(bodies, fields[2:])
    stats = summary()
    width = len(fields[2])
    for a, first, left, ca, end in heads:
        a_chart = dict(left)
        known = set(first)
        for b, second, right, cb, _ in tails:
            geom = int(a[0] != b[0])
            if not geom and b[1] < end:
                continue
            if any(a_chart.get(g, c) != c for g, c in right):
                continue
            needed = 83
            if max(ca, cb) <= 3:
                needed = max(Counter(c for _, c in left | right).values())
            long = known.intersection(second[:width])
            short = known.intersection(second[width:])
            n = len(long | short)
            for cap in CAPS:
                if needed > cap:
                    continue
                stage = stats[str(cap)]
                stage["exact"][geom] += 1
                if long and short and n >= 4:
                    stage["qualified"][geom] += 1
                    record_best(stage, n, a + b)
                record_first(stage, a + b)
    return stats, (Counter(r[3] for r in heads), Counter(r[3] for r in tails))


def check_targets(bodies, layout, cap):
    targets = screen.field_coordinates(layout)
    glyphs = [bodies[b][i:i + len(word)] for (b, i), word in zip(targets, FIELDS)]
    head = screen.chart_for("".join(FIELDS[:2]), glyphs[0] + glyphs[1])
    tail = screen.chart_for("".join(FIELDS[2:]), glyphs[2] + glyphs[3])
    assert max(map(screen.chart_cap, (head, tail))) <= cap
    predictions = screen.forecast(head[0], FIELDS[2:], glyphs[2:])
    return (predictions is not None and all(predictions)
            and len(predictions[0] | predictions[1]) >= 4
            and screen.merged_cap(head, tail) == cap)


def plant(case):
    rng = random.Random(178210000 + case)
    lengths = screen.BODY_LENGTHS
    for _ in range(10_000):
        a = rng.randrange(len(lengths))
        b = a if case % 2 == 0 else rng.choice([i for i in range(len(lengths)) if a != i])
        at, bt = (rng.randrange(max(lengths)) for _ in range(2))
        ag, bg = (rng.randrange(5, max(lengths)) for _ in range(2))
        end = at + gap_screen.site_width(FIELDS[:2], ag)
        stop = bt + gap_screen.site_width(FIELDS[2:], bg)
        if (ag != 11 and bg != 14 and end <= lengths[a] and stop <= lengths[b]
                and (a != b or end <= bt)):
            break
    else:
        raise RuntimeError("UNKNOWN: arbitrary-gap plant layout attempt cap")
    cap = 1 if case < 8 else 3
    layout = a, at, ag, b, bt, bg
    source = gap_screen.fill_source(rng, layout, cap)
    shared = screen.draw_chart(random.Random(178220000 + case), cap)
    positive = tuple(tuple(shared[c][j] for c, j in text) for text in source)
    split_rng = random.Random(178230000 + case)
    for attempt in range(1, 257):
        split_chart = screen.draw_chart(split_rng, cap)
        altered = tuple(split_chart[c][j] for c, j in source[b][bt:stop])
        segment = positive[b][:bt] + altered + positive[b][stop:]
        if screen.SUFFIX_SAMPLER.no_doubles(segment):
            split = positive[:b] + (segment,) + positive[b + 1:]
            break
    else:
        raise RuntimeError("UNKNOWN: arbitrary-gap plant split attempt cap")
    correct, _ = indexed_scan(positive)
    split_stats, _ = indexed_scan(split)
    for packet, use_split in ((positive, False), (split, True)):
        details = independent.literal_replay(packet, FIELDS, layout, cap, split=use_split)
        for i, row in enumerate(details):
            supplied = split_chart if use_split and i >= 2 else shared
            decoded = {g: c for c, group in supplied.items() for g in group}
            assert row["letters"] == "".join(decoded[g] for g in row["glyphs"])
    caps_with_target = local_sites(positive, FIELDS[:2]), local_sites(positive, FIELDS[2:])
    assert all(any(site.place == key for site in sites)
               for key, sites in zip((layout[:3], layout[3:]), caps_with_target))
    return {"case": case, "cap": cap, "layout": layout, "plant_pass": check_targets(positive, layout, cap),
            "shared": correct, "split": split_stats}


def replay_selected(bodies, stats):
    witnesses = []
    for cap, row in stats.items():
        for which in ("first", "best"):
            layout = row[which]
            if layout is None:
                continue
            fields = independent.literal_replay(bodies, FIELDS, layout, int(cap))
            seen = set(fields[0]["glyphs"] + fields[1]["glyphs"])
            first = seen.intersection(fields[2]["glyphs"])
            second = seen.intersection(fields[3]["glyphs"])
            witnesses.append({"cap": cap, "which": which, "layout": layout,
                              "forecast": [len(first), len(second), len(first | second)],
                              "fields": fields})
    return witnesses


def main():
    start_utc, started = screen.utc_now(), perf_counter()
    geometry = total_menu(screen.BODY_LENGTHS)
    controls = [plant(k) for k in range(16)]
    power = Counter((r["cap"], "same" if r["case"] % 2 == 0 else "distinct")
                    for r in controls if r["plant_pass"])
    positive_power = all(power[(cap, geom)] >= 3 for cap, geom in product((1, 3), ("same", "distinct")))
    split_counts = {str(cap): sum(r["split"][str(cap)]["score"] > 0 for r in controls) for cap in CAPS}
    bodies = tuple(map(bytes, screen.csv_bodies(screen.CSV_PATH)))
    assert tuple(map(bytes, screen.physical_bodies(screen.JSON_PATH, screen.NAMES))) == bodies
    eye = indexed_scan(bodies)
    assert scalar_scan(bodies) == eye
    nulls = {"source": [], "suffix": []}
    for r in range(NULL_COUNT):
        if perf_counter() - started > 1200:
            print(f"UNKNOWN: arbitrary-gap null budget hit after {r} paired draws", flush=True)
            break
        source, _ = gap_screen.source_shuffle(r + 100_000)
        suffix, _ = screen.SUFFIX_SAMPLER.shuffled_packet(bodies, random.Random(178250000 + r))
        for name, packet, fields in (("source", bodies, source), ("suffix", suffix, FIELDS)):
            result = indexed_scan(packet, fields)
            if r in (0, NULL_COUNT - 1):
                assert scalar_scan(packet, fields) == result
            nulls[name].append({cap: {"score": row["score"], "exact": row["exact"],
                                      "qualified": row["qualified"]}
                                for cap, row in result[0].items()})
    tails = {}
    verdicts = {}
    for cap, row in eye[0].items():
        enough = all(len(results) == NULL_COUNT for results in nulls.values())
        tails[cap] = {name: (1 + sum(r[cap]["score"] >= row["score"] for r in rows),
                             1 + len(rows)) for name, rows in nulls.items()}
        verdicts[cap] = "UNCLEAR"
        if enough and positive_power and split_counts[cap] <= 2:
            if not sum(row["exact"]):
                verdicts[cap] = "NOTHING"
            elif row["score"] and all(n / d <= .05 for n, d in tails[cap].values()):
                verdicts[cap] = "SIGNAL"
    receipt = {"start_utc": start_utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "geometry": geometry,
               "verdicts": verdicts, "caps": CAPS, "eye": eye,
               "eye_witnesses": replay_selected(bodies, eye[0]),
               "power": [[*key, n] for key, n in sorted(power.items())],
               "split_counts": split_counts, "controls": controls, "tails": tails, "nulls": nulls}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in (
        "elapsed_seconds", "geometry", "verdicts", "eye", "power", "split_counts", "tails",
    )}, indent=2))


if __name__ == "__main__":
    main()
