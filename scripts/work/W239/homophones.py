"""W239 exact homophone and shared-root compatibility at physical starts."""

import itertools
import json
import random
import sys
import time
from collections import Counter, defaultdict

from distance import ANCHOR_SEED, virtual_menu
from replay import physical_replay, source_replay
from screen import ROOT, Panel, literal_words, load_csv, placement_menu, sites, source_controls, variants, write_json

sys.path.insert(0, str(ROOT))
from scripts.work.W115.screen import fit, pairwise_fit


MODES = ("exact", "within_word", "across_words")
CAPS = (3, 83)
SEED = 239031


def chart_forecast(a, glyphs_a, b, glyphs_b):
    chart = dict(zip(glyphs_a, a.letters))
    predicted = {i for i, glyph in enumerate(glyphs_b) if chart.get(glyph) == b.letters[i]}
    wrong = sum(glyph in chart and chart[glyph] != letter for letter, glyph in zip(b.letters, glyphs_b))
    return len(predicted), sum(i in predicted for i in b.root), wrong


def positional_forecast(a, glyphs_a, b, glyphs_b):
    known = []
    wrong = 0
    for i, glyph in enumerate(glyphs_b):
        repeats = [j for j, first in enumerate(glyphs_a) if first == glyph]
        if repeats:
            if all(a.letters[j] == b.letters[i] for j in repeats):
                known.append(i)
            else:
                wrong += 1
    return len(known), len(set(known).intersection(b.root)), wrong


def count_roots(quote_a, spans_a, quote_b, spans_b):
    matching = defaultdict(list)
    for where, glyphs in spans_b.items():
        matching[tuple(glyphs[i] for i in quote_b.root)].append(where)
    return sum(
        key_a[0] != key_b[0]
        for key_a, glyphs in spans_a.items() for key_b in matching[tuple(glyphs[i] for i in quote_a.root)]
    )


def replay_roots(quote_a, spans_a, quote_b, spans_b):
    return sum(
        key_a[0] != key_b[0] and all(x[i] == y[j] for i, j in zip(quote_a.root, quote_b.root))
        for (key_a, x), (key_b, y) in itertools.product(spans_a.items(), spans_b.items())
    )


def verify_scan(panels, quotes):
    spans_a, spans_b = placement_menu(panels, quotes)
    a, b = quotes
    root_count = count_roots(a, spans_a, b, spans_b)
    assert root_count == replay_roots(a, spans_a, b, spans_b)
    return root_count, {cap: scan(spans_a, spans_b, a, b, cap) for cap in CAPS}


def scan(spans_a, spans_b, a, b, cap):
    solo = ({}, {})
    for spans, quote, charts in zip((spans_a, spans_b), (a, b), solo):
        for where, glyphs in spans.items():
            chart, reason = fit(quote.letters, glyphs, cap=cap)
            assert reason == pairwise_fit(quote.letters, glyphs, cap=cap)
            if chart is not None:
                charts[where] = chart
    compatible = []
    confirmed = []
    triple = []
    forecast = Counter()
    eligible = 0
    for where_a, chart in solo[0].items():
        glyphs_a = spans_a[where_a]
        for where_b, glyphs_b in spans_b.items():
            if where_b[0] == where_a[0]:
                continue
            eligible += 1
            predictions = chart_forecast(a, glyphs_a, b, glyphs_b)
            assert predictions == positional_forecast(a, glyphs_a, b, glyphs_b)
            joint, reason = fit(b.letters, glyphs_b, chart, cap=cap)
            assert reason == pairwise_fit(a.letters + b.letters, glyphs_a + glyphs_b, cap=cap)
            if joint is None:
                continue
            compatible.append((where_a, where_b))
            forecast[predictions] += 1
            correct, root_correct, wrong = predictions
            if correct < 6 or root_correct != 4 or wrong:
                continue
            confirmed.append((where_a, where_b))
            for i, (spans, quote) in enumerate(zip((spans_a, spans_b), (a, b))):
                for where_c in solo[i]:
                    if len({where_a[0], where_b[0], where_c[0]}) != 3:
                        continue
                    glyphs_c = spans[where_c]
                    third, reason = fit(quote.letters, glyphs_c, joint, cap=cap)
                    assert reason == pairwise_fit(
                        a.letters + b.letters + quote.letters, glyphs_a + glyphs_b + glyphs_c, cap=cap
                    )
                    if third is not None:
                        triple.append((where_a, where_b, i, where_c))
    return {
        "menu": [len(spans_a), len(spans_b)],
        "solo": [tuple(chart) for chart in solo],
        "forecast_opportunities": eligible,
        "functional_pairs": compatible,
        "compatible_forecasts": [(k, v) for k, v in sorted(forecast.items())],
        "qualified_pairs": confirmed,
        "triples": triple,
    }


def plant_homophones(panels, quotes, rng, third_type):
    a, b = quotes
    alphabet = sorted(set(a.letters + b.letters))
    glyphs = rng.sample(range(83), 3 * len(alphabet))
    bank = {letter: tuple(glyphs[3 * i:3 * i + 3]) for i, letter in enumerate(alphabet)}
    occurrence = Counter()
    first = []
    for letter in a.letters:
        first.append(bank[letter][occurrence[letter] % 2])
        occurrence[letter] += 1
    second = [rng.choice(bank[letter]) for letter in b.letters]
    for i, j in zip(a.root, b.root):
        second[j] = first[i]
    other = [i for i, letter in enumerate(b.letters) if i not in b.root and letter in a.letters][:2]
    for i in other:
        second[i] = first[a.letters.index(b.letters[i])]

    missed = second.copy()
    miss_site = rng.choice(b.root)
    missed[miss_site] = bank[b.letters[miss_site]][2]
    crossed = second.copy()
    collision_site = next(i for i, letter in enumerate(b.letters) if letter not in a.letters)
    clash = next(letter for letter in a.letters if letter not in b.letters)
    crossed[collision_site] = first[a.letters.index(clash)]

    used = set()
    locations = []
    patches = {}
    for quote_id in (0, 1, third_type):
        which = rng.choice([site for site in sites(panels, len(quotes[quote_id].letters)) if site[0] not in used])
        panel_id, start = which
        used.add(panel_id)
        locations.append(which)
        patches[panel_id] = (start, (first, first, first) if quote_id == 0 else (second, missed, crossed))
    arms = ([], [], [])
    for panel_id, panel in enumerate(panels):
        start, sequences = patches.get(panel_id, (-1, ((), (), ())))
        stop = start + len(sequences[0])
        filled = ([], [], [])
        for j in range(len(panel.values)):
            if start <= j < stop:
                for dest, sequence in zip(filled, sequences):
                    dest.append(sequence[j - start])
            else:
                prohibited = {dest[-1] for dest in filled if dest}
                if j == start - 1:
                    prohibited.update(sequence[0] for sequence in sequences)
                next_glyph = rng.choice([value for value in range(83) if value not in prohibited])
                for dest in filled:
                    dest.append(next_glyph)
        for arm, stream in zip(arms, filled):
            assert all(x != y for x, y in zip(stream, stream[1:]))
            arm.append(Panel(tuple(stream), panel.starts))
    return tuple(tuple(arm) for arm in arms), (*locations[:2], third_type, locations[-1]), (first, second, missed, crossed)


def controls(panels, forms):
    rng = random.Random(SEED)
    rows = []
    for case in range(24):
        actual = forms[case % 2]
        arms, triple, (first, second, missed, crossed) = plant_homophones(panels, actual, rng, (case // 2) % 2)
        a, b = actual
        for index, (arm, b_glyphs) in enumerate(zip(arms, (second, missed, crossed))):
            assert pairwise_fit(a.letters, first, cap=3) == "legal"
            assert pairwise_fit(b.letters, b_glyphs, cap=3) == "legal"
            assert pairwise_fit(a.letters + b.letters, (*first, *b_glyphs), cap=3) == (
                "functionality" if index == 2 else "legal"
            )
            predictions = positional_forecast(a, first, b, b_glyphs)
            assert predictions[1:] == ((4, 0), (3, 0), (4, 1))[index]
            for subject in forms:
                _, results = verify_scan(arm, subject)
                for response in results.values():
                    if subject == actual:
                        assert (triple in response["triples"]) == (index == 0)
                    if index != 0:
                        assert not response["triples"]
        rows.append({
            "form": case % 2, "placement": triple,
            "forecasts": [positional_forecast(a, first, b, x) for x in (second, missed, crossed)],
        })
    return rows


def modes(words):
    return tuple(dict.fromkeys(variants(words, MODES).values()))


def evaluate(panels, literals):
    results = [verify_scan(panels, quotes) for quotes in literals]
    for _, scans in results:
        assert set(scans[3]["triples"]) <= set(scans[83]["triples"])
        assert set(scans[3]["qualified_pairs"]) <= set(scans[83]["qualified_pairs"])
    return results


def score(responses):
    return tuple(sum(len(result[83][kind]) for _, result in responses) for kind in ("triples", "qualified_pairs"))


def main():
    start = time.perf_counter()
    words, line_numbers = literal_words()
    source_replay(variants(words, MODES), line_numbers)
    literal = modes(words)
    panels, csv_rows = load_csv()
    physical_replay(panels, csv_rows)
    plants = controls(panels, literal)
    observed = evaluate(panels, literal)
    draws, proposals = source_controls(words)
    nulls = []
    for source in draws:
        null = evaluate(panels, modes(source))
        nulls.append({"score": score(null), "bare": [[len(s[c]["functional_pairs"]) for c in CAPS] for _, s in null]})
    rng = random.Random(ANCHOR_SEED)
    roots_null = []
    all_quotes = tuple(itertools.chain.from_iterable(literal))
    for _ in range(399):
        anchor = virtual_menu(panels, all_quotes, rng)
        count = []
        for quotes in literal:
            a, b = quotes
            spans_a, spans_b = placement_menu(anchor, quotes)
            direct = count_roots(a, spans_a, b, spans_b)
            assert direct == replay_roots(a, spans_a, b, spans_b)
            count.append(direct)
        roots_null.append(sum(count))
    eye_score = score(observed)
    root_count = sum(count for count, _ in observed)
    tails = [1 + sum(r["score"] >= eye_score for r in nulls), 1 + sum(x >= root_count for x in roots_null)]
    report = {
        "eye": observed,
        "eye_score": eye_score,
        "source_tail": (tails[0], 400),
        "root_count": root_count,
        "root_tail": (tails[1], 400),
        "matched_plant_cases": plants,
        "source_proposals": proposals,
        "source_nulls": nulls,
        "virtual_root_nulls": roots_null,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json("homophones.json", report)
    print(json.dumps({
        "eye_score": eye_score, "tails": tails, "root_count": root_count,
        "bare_eye_counts": [[len(scan[cap]["functional_pairs"]) for cap in CAPS] for _, scan in observed],
        "elapsed": report["elapsed_seconds"],
    }))


if __name__ == "__main__":
    main()
