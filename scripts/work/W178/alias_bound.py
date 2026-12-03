"""Census the smallest alias cap for an exact, forecast-qualified W178 layout."""

import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

import all_gaps
import gap_screen
import independent
import screen


FIELDS = screen.FIELDS
NUMBER_OF_DRAWS = 199
MAX_CAP = max(Counter("".join(FIELDS)).values())
MISSING = MAX_CAP + 1
OUTPUT = screen.OUTPUT.with_name("alias_bound.json")


def exact_indexed_pairs(bodies, fields):
    heads = all_gaps.local_sites(bodies, fields[:2])
    tails = all_gaps.local_sites(bodies, fields[2:])
    by_glyph = all_gaps.byte_masks(tails, lambda item: item.chart[0])
    by_meaning = all_gaps.byte_masks(tails, lambda item: item.chart[0].items())
    starts = all_gaps.compatible_ending(tails, list(map(len, bodies)))
    every = (1 << len(tails)) - 1
    head_length = len(fields[0]) + len(fields[1])
    for head in heads:
        body, at, gap = head.place
        compatible = (every ^ starts[body][0]) | starts[body][at + head_length + gap]
        for glyph, letter in head.chart[0].items():
            compatible &= ~(by_glyph.get(glyph, 0) ^ by_meaning.get((glyph, letter), 0))
            if not compatible:
                break
        while compatible:
            bit = compatible & -compatible
            yield head, tails[bit.bit_length() - 1]
            compatible ^= bit


def accumulate(matches):
    exact, qualified = Counter(), Counter()
    witnesses = {}
    for layout, cap, first, second in matches:
        count = len(first | second)
        side = "same" if layout[0] == layout[3] else "distinct"
        exact[cap, side] += 1
        if first and second and count >= 4:
            qualified[cap, side] += 1
            witnesses[layout] = (cap, len(first), len(second), count)
    needed = min((row[0] for row in witnesses.values()), default=MISSING)
    counts = {
        "exact": [[*key, value] for key, value in sorted(exact.items())],
        "qualified": [[*key, value] for key, value in sorted(qualified.items())],
        "min_qualified_cap": needed,
    }
    return counts, witnesses


def indexed(bodies, fields=FIELDS):
    def matches():
        for head, tail in exact_indexed_pairs(bodies, fields):
            cap = screen.merged_cap(head.chart, tail.chart)
            known = head.chart[0].keys()
            yield (head.place + tail.place, cap, known & set(tail.glyphs[0]),
                   known & set(tail.glyphs[1]))
    return accumulate(matches())


def replay(bodies, fields=FIELDS):
    heads = all_gaps.exhaustive_sites(bodies, fields[:2])
    tails = all_gaps.exhaustive_sites(bodies, fields[2:])
    split = len(fields[2])

    def matches():
        for a, first, left_pairs, _, end in heads:
            known = dict(left_pairs)
            for b, second, right_pairs, _, _ in tails:
                if a[0] == b[0] and b[1] < end:
                    continue
                if any(known.get(g, c) != c for g, c in right_pairs):
                    continue
                aliases = Counter(c for _, c in left_pairs | right_pairs)
                yield a + b, max(aliases.values()), known.keys() & set(second[:split]), known.keys() & set(second[split:])
    return accumulate(matches())


def chart(rng, widths):
    pool = iter(rng.sample(range(83), sum(widths.values())))
    return {c: tuple(next(pool) for _ in range(width)) for c, width in widths.items()}


def encode(body, mapping):
    return tuple(mapping[c][slot] for c, slot in body)


def plant(case):
    rng = random.Random(178510000 + case)
    layout, tail_width = gap_screen.make_planted_layout(case, rng)
    cap = 4 if case < 8 else 5
    head_counts = Counter("".join(FIELDS[:2]))
    tail_counts = Counter("".join(FIELDS[2:]))
    widths = {c: min(cap, head_counts[c] or tail_counts[c] or 1) for c in screen.GREEK}
    source = gap_screen.fill_source(rng, layout, cap)
    shared = chart(random.Random(178520000 + case), widths)
    positive = tuple(encode(body, shared) for body in source)
    split_rng = random.Random(178530000 + case)
    b, start = layout[3:5]
    stop = start + tail_width
    for attempt in range(1, 257):
        separate = chart(split_rng, widths)
        new = positive[b][:start] + encode(source[b][start:stop], separate) + positive[b][stop:]
        if screen.SUFFIX_SAMPLER.no_doubles(new):
            control = positive[:b] + (new,) + positive[b + 1:]
            break
    else:
        raise RuntimeError("UNKNOWN: cap-ladder split control reached its cap")
    planted, witnesses = indexed(positive)
    split, _ = indexed(control)
    for packet, use_split in ((positive, False), (control, True)):
        details = independent.literal_replay(packet, FIELDS, layout, cap, split=use_split)
        for i, row in enumerate(details):
            known = separate if use_split and i >= 2 else shared
            decode = {g: c for c, glyphs in known.items() for g in glyphs}
            assert row["letters"] == "".join(decode[g] for g in row["glyphs"])
    designated = witnesses.get(layout)
    return {"case": case, "layout": layout, "cap": cap, "attempts": attempt,
            "desired": designated, "pass": designated is not None and designated[0] == cap,
            "shared": planted, "split": split}


def report_witnesses(bodies, witnesses):
    output = []
    for layout, (cap, first, second, unique) in sorted(witnesses.items()):
        fields = independent.literal_replay(bodies, FIELDS, layout, cap)
        groups = {}
        for field in fields:
            for letter, glyph in zip(field["letters"], field["glyphs"]):
                groups.setdefault(letter, set()).add(glyph)
        assert max(map(len, groups.values())) == cap
        forcing = {letter: sorted(values) for letter, values in groups.items() if len(values) == cap}
        output.append({"layout": layout, "min_cap": cap, "forecast": [first, second, unique],
                       "forcing": forcing, "fields": fields})
    return output


def main():
    utc, started = screen.utc_now(), perf_counter()
    controls = [plant(k) for k in range(16)]
    power = Counter((row["cap"], "same" if row["case"] % 2 == 0 else "distinct")
                    for row in controls if row["pass"])
    false = sum(row["split"]["min_qualified_cap"] <= 5 for row in controls)
    qualified = false <= 2 and all(power[(cap, geom)] >= 3
                                  for cap, geom in product((4, 5), ("same", "distinct")))
    bodies = tuple(map(bytes, screen.csv_bodies(screen.CSV_PATH)))
    physical = tuple(map(bytes, screen.physical_bodies(screen.JSON_PATH, screen.NAMES)))
    assert bodies == physical
    observed, eye_witnesses = indexed(bodies)
    independent_counts = replay(physical)
    assert independent_counts == (observed, eye_witnesses)
    nulls = {"source": [], "suffix": []}
    for draw in range(NUMBER_OF_DRAWS):
        if perf_counter() - started > 1500:
            print(f"UNKNOWN: alias-bound comparison capped after {draw} draws", flush=True)
            break
        source, _ = gap_screen.source_shuffle(draw + 400_000)
        suffix, _ = screen.SUFFIX_SAMPLER.shuffled_packet(bodies, random.Random(178550000 + draw))
        for kind, packet, fields in (("source", bodies, source), ("suffix", suffix, FIELDS)):
            result = indexed(packet, fields)
            if draw in (0, NUMBER_OF_DRAWS - 1):
                assert replay(packet, fields) == result
            nulls[kind].append(result[0])
    minimum = observed["min_qualified_cap"]
    tails = {kind: [1 + sum(row["min_qualified_cap"] <= minimum for row in rows), 1 + len(rows)]
             for kind, rows in nulls.items()}
    complete = all(len(rows) == NUMBER_OF_DRAWS for rows in nulls.values())
    lead = bool(complete and qualified and eye_witnesses and all(a / b <= .05 for a, b in tails.values()))
    receipt = {"start_utc": utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "power": [[*key, n] for key, n in sorted(power.items())],
               "split_cap_five_or_less": false, "eye": observed, "controls": controls,
               "nulls": nulls, "tails": tails, "max_source_cap": MAX_CAP,
               "witnesses": report_witnesses(physical, eye_witnesses), "lead": lead, "complete": complete}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("elapsed_seconds", "power", "split_cap_five_or_less",
                                                  "eye", "max_source_cap", "tails", "lead")}, indent=2))


if __name__ == "__main__":
    main()
