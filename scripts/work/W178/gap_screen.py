"""Extend the four-crib feasibility screen to the source gaps and all valid starts."""

import json
import random
import unicodedata
from collections import Counter
from itertools import product
from time import perf_counter

import independent
import screen


GAPS = ((0, 1, 2, 3, 11), (0, 1, 2, 3, 4, 14))
ATTESTED = (11, 14)
FIELDS = screen.FIELDS
NULL_COUNT = 199
OUTPUT = screen.OUTPUT.with_name("gap_screen.json")


def site_width(fields, gap):
    return sum(map(len, fields)) + gap


def menu_geometry(lengths):
    counts = {}
    for gap_a, gap_b in product(*GAPS):
        wa = site_width(FIELDS[:2], gap_a)
        wb = site_width(FIELDS[2:], gap_b)
        distinct = sum(max(0, na - wa + 1) * max(0, nb - wb + 1)
                       for a, na in enumerate(lengths) for b, nb in enumerate(lengths) if a != b)
        residuals = [n - wa - wb for n in lengths if n >= wa + wb]
        same = sum((n + 1) * (n + 2) // 2 for n in residuals)
        by_starts = sum(max(0, n - (start + wa) - wb + 1)
                        for n in lengths for start in range(max(0, n - wa + 1)))
        assert same == by_starts
        counts[gap_a, gap_b] = (same, distinct)
    return counts


def primary_sites(bodies, fields, gaps):
    sites = {}
    counts = Counter()
    for body_index, body in enumerate(bodies):
        for gap in gaps:
            for start in range(len(body) - site_width(fields, gap) + 1):
                second = start + len(fields[0]) + gap
                chunks = (body[start:start + len(fields[0])],
                          body[second:second + len(fields[1])])
                partial = screen.chart_for("".join(fields), chunks[0] + chunks[1])
                cap = screen.chart_cap(partial)
                if cap is not None and cap <= 3:
                    sites[body_index, start, gap] = (cap, partial, chunks)
                    counts[gap, cap] += 1
    return sites, counts


def census(bodies, fields=FIELDS):
    heads, local_a = primary_sites(bodies, fields[:2], GAPS[0])
    tails, local_b = primary_sites(bodies, fields[2:], GAPS[1])
    accepted = {}
    for (a, (_, head, _)), (b, (_, tail, chunks)) in product(heads.items(), tails.items()):
        if a[0] == b[0] and a[1] + site_width(fields[:2], a[2]) > b[1]:
            continue
        forecast = screen.forecast(head[0], fields[2:], chunks)
        if forecast is None:
            continue
        cap = screen.merged_cap(head, tail)
        if cap <= 3:
            long, short = forecast
            accepted[a + b] = (cap, len(long), len(short), len(long | short))
    return local_a, local_b, accepted


def replay_census(bodies, fields=FIELDS):
    sites = []
    counts = []
    for section, gaps in enumerate(GAPS):
        words = fields[2 * section:2 * section + 2]
        first, second = map(len, words)
        valid = {}
        counter = Counter()
        for body_index, body in enumerate(bodies):
            for start, gap in product(range(len(body)), gaps):
                end = start + first + gap + second
                if end > len(body):
                    continue
                columns = list(range(start, start + first)) + list(range(end - second, end))
                chunk = tuple(body[i] for i in columns)
                cap = independent.incidence("".join(words), chunk)
                if cap in (1, 2, 3):
                    valid[body_index, start, gap] = (end, chunk)
                    counter[gap, cap] += 1
        sites.append(valid)
        counts.append(counter)
    matches = {}
    letters = "".join(fields)
    for (a, (end, head)), (b, (_, tail)) in product(sites[0].items(), sites[1].items()):
        if a[0] == b[0] and end > b[1]:
            continue
        needed = independent.incidence(letters, head + tail)
        if needed in (1, 2, 3):
            known = set(head)
            long = known.intersection(tail[:len(fields[2])])
            short = known.intersection(tail[len(fields[2]):])
            matches[a + b] = (needed, len(long), len(short), len(long | short))
    return *counts, matches


def qualified(row):
    _, long, short, total = row
    return long > 0 and short > 0 and total >= 4


def score(result):
    return max((row[3] for row in result[2].values() if qualified(row)), default=0)


def record_census(result):
    counts = Counter((layout[2], layout[5], "same" if layout[0] == layout[3] else "distinct",
                      row[0], qualified(row)) for layout, row in result[2].items())
    return {"score": score(result), "exact": len(result[2]),
            "by_stratum": [[*key, value] for key, value in sorted(counts.items())],
            "local": [[[gap, cap, count] for (gap, cap), count in sorted(side.items())]
                      for side in result[:2]]}


def make_planted_layout(case, rng):
    lengths = screen.BODY_LENGTHS
    a = rng.randrange(len(lengths))
    same = case % 2 == 0
    b = a if same else rng.choice([i for i in range(len(lengths)) if i != a])
    head_width, tail_width = (site_width(FIELDS[2 * i:2 * i + 2], gap)
                              for i, gap in enumerate(ATTESTED))
    start = rng.randrange(lengths[a] - head_width - (tail_width if same else 0) + 1)
    heldout = rng.randrange(start + head_width if same else 0, lengths[b] - tail_width + 1)
    return (a, start, ATTESTED[0], b, heldout, ATTESTED[1]), tail_width


def fill_source(rng, layout, cap):
    fixed = [{} for _ in screen.NAMES]
    head = set("".join(FIELDS[:2]))
    occurrence = [Counter(), Counter()]
    for index, ((body, start), letters) in enumerate(zip(screen.field_coordinates(layout), FIELDS)):
        part = index // 2
        for position, letter in enumerate(letters, start):
            slot = occurrence[part][letter] % cap
            if part == 1 and letter in head:
                slot = 0
            fixed[body][position] = (letter, slot)
            occurrence[part][letter] += 1
    packet = []
    for length, word in zip(screen.BODY_LENGTHS, fixed):
        text = []
        prior = None
        for i in range(length):
            if i in word:
                letter, slot = word[i]
            else:
                following, _ = word.get(i + 1, (None, None))
                letter = rng.choice([c for c in screen.GREEK if c not in (prior, following)])
                slot = 0
            assert prior != letter
            text.append((letter, slot))
            prior = letter
        packet.append(tuple(text))
    return packet


def plant(case):
    rng = random.Random(178110000 + case)
    layout, tail_width = make_planted_layout(case, rng)
    cap = 1 if case < 8 else 3
    source = fill_source(rng, layout, cap)
    shared = screen.draw_chart(random.Random(178120000 + case), cap)
    positive = tuple(tuple(shared[c][j] for c, j in text) for text in source)
    _, _, _, b, start, _ = layout
    stop = start + tail_width
    split_rng = random.Random(178130000 + case)
    for attempt in range(1, 257):
        tail_chart = screen.draw_chart(split_rng, cap)
        altered = tuple(tail_chart[c][j] for c, j in source[b][start:stop])
        body = positive[b][:start] + altered + positive[b][stop:]
        if screen.SUFFIX_SAMPLER.no_doubles(body):
            split = positive[:b] + (body,) + positive[b + 1:]
            break
    else:
        raise RuntimeError("UNKNOWN: split chart reached its no-double cap")
    planted, foil = census(positive), census(split)
    assert replay_census(positive) == planted
    assert replay_census(split) == foil
    for packet, use_split in ((positive, False), (split, True)):
        checked = independent.literal_replay(packet, FIELDS, layout, cap, split=use_split)
        assert all(g in (tail_chart if use_split and i >= 2 else shared)[c]
                   for i, field in enumerate(checked)
                   for c, g in zip(field["letters"], field["glyphs"]))
    designated = planted[2].get(layout)
    return {"case": case, "cap": cap, "layout": layout, "attempts": attempt,
            "designated": designated,
            "plant_pass": bool(designated and designated[0] == cap and qualified(designated)),
            "shared": record_census(planted), "split": record_census(foil)}


def source_shuffle(draw):
    rng = random.Random(178140000 + draw)
    for attempt in range(1, 10_001):
        fields = []
        for i, words in enumerate(screen.WORDS):
            reordered = []
            for j, word in enumerate(words):
                letters = list(reordered[0]) if i == 3 and j == 2 else list(word)
                if (i, j) != (3, 2):
                    rng.shuffle(letters)
                assert Counter(letters) == Counter(word)
                reordered.append("".join(letters))
            fields.append("".join(reordered))
        if all(screen.SUFFIX_SAMPLER.no_doubles(field) for field in fields):
            assert fields[3][:2] == fields[3][-2:]
            return tuple(fields), attempt
    raise RuntimeError("UNKNOWN: source shuffle reached its no-double cap")


def main():
    start_utc, started = screen.utc_now(), perf_counter()
    gaps = ("ὁ σὸς ἀδελφὸς", "τάδε καὶ ποιῆσαι")
    spans = tuple("".join(c for c in unicodedata.normalize("NFD", value).upper()
                          if c in screen.GREEK) for value in gaps)
    assert spans == ("ΟΣΟΣΑΔΕΛΦΟΣ", "ΤΑΔΕΚΑΙΠΟΙΗΣΑΙ")
    assert tuple(map(len, spans)) == ATTESTED
    geometry = menu_geometry(screen.BODY_LENGTHS)
    positives = [plant(k) for k in range(16)]
    power = Counter((p["cap"], "same" if p["case"] % 2 == 0 else "distinct")
                    for p in positives if p["plant_pass"])
    split_passes = sum(p["split"]["score"] > 0 for p in positives)
    qualified_power = all(power[(cap, leg)] >= 3 for cap, leg in product((1, 3), ("same", "distinct")))
    bodies = tuple(map(bytes, screen.csv_bodies(screen.CSV_PATH)))
    assert tuple(map(bytes, screen.physical_bodies(screen.JSON_PATH, screen.NAMES))) == bodies
    eye = census(bodies)
    assert replay_census(bodies) == eye
    for layout, row in eye[2].items():
        independent.literal_replay(bodies, FIELDS, layout, row[0])
    nulls = {"source": [], "suffix": []}
    for r in range(NULL_COUNT):
        fields, source_attempts = source_shuffle(r)
        shuffled, suffix_attempts = screen.SUFFIX_SAMPLER.shuffled_packet(
            bodies, random.Random(178150000 + r)
        )
        for name, packet, words, attempts in (
            ("source", bodies, fields, source_attempts),
            ("suffix", shuffled, FIELDS, suffix_attempts),
        ):
            result = census(packet, words)
            value = score(result)
            if r in (0, NULL_COUNT - 1) or value > 0:
                assert replay_census(packet, words) == result
            nulls[name].append({"score": value, "exact": len(result[2]), "attempts": attempts})
    tails = {k: (1 + sum(r["score"] >= score(eye) for r in rows), NULL_COUNT + 1)
             for k, rows in nulls.items()}
    verdict = "UNCLEAR"
    if qualified_power and split_passes <= 2:
        if not eye[2]:
            verdict = "NOTHING"
        elif score(eye) > 0 and all(a / b <= .05 for a, b in tails.values()):
            verdict = "SIGNAL"
    receipt = {"start_utc": start_utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "verdict": verdict,
               "normalized_gap_texts": spans,
               "geometry": [[*key, *row] for key, row in sorted(geometry.items())],
               "total_layouts": sum(sum(row) for row in geometry.values()),
               "eye": record_census(eye), "power": [[*key, n] for key, n in sorted(power.items())],
               "eye_layouts": [[*layout, *row] for layout, row in sorted(eye[2].items())],
               "split_passes": split_passes, "controls": positives, "tails": tails, "nulls": nulls}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({k: receipt[k] for k in ("elapsed_seconds", "verdict", "total_layouts",
                                             "eye", "power", "split_passes", "tails")}, indent=2))


if __name__ == "__main__":
    main()
