#!/usr/bin/env python3
"""Check W345's common words with adjectives and continuations masked."""

from collections import Counter
from itertools import combinations, product
import json
import random
from time import perf_counter

import replay
import screen

PANELS = screen.NAMES[:6]
STARTS = (14, 15, 16)
POLICIES = ("injective", "homophones")


def word_occurrences(panels, anchors):
    noun, terminal = anchors
    result = []
    for name in PANELS:
        values = panels[name].values
        n = tuple(zip(values[1:1 + len(noun)], noun))
        result.append(tuple((n, tuple(zip(values[start:start + len(terminal)], terminal)))
                            for start in STARTS))
    return tuple(result)


def extend(forward, reverse, pairs, injective):
    glyph_chart, letter_chart = forward.copy(), reverse.copy()
    for symbol, letter in pairs:
        if glyph_chart.get(symbol, letter) != letter:
            return None
        if injective and letter_chart.get(letter, symbol) != symbol:
            return None
        glyph_chart[symbol] = letter
        letter_chart[letter] = symbol
    return glyph_chart, letter_chart


def prepare(windows):
    prepared = {}
    for policy in POLICIES:
        charts = []
        for i, j in product(range(len(STARTS)), repeat=2):
            pairs = windows[0][i][0] + windows[0][i][1] + windows[1][j][0] + windows[1][j][1]
            chart = extend({}, {}, pairs, policy == "injective")
            if chart is not None:
                glyph_chart, letter_chart = chart
                charts.append((i, j, tuple(sorted(glyph_chart.items())), tuple(sorted(letter_chart.items()))))
        prepared[policy] = tuple(charts)
    return prepared


def score(windows, prepared):
    results = {}
    for policy, trained in prepared.items():
        best, qualified_windows = 0, 0
        for _, _, glyph_chart, letter_chart in trained:
            training_glyphs, training_letters = dict(glyph_chart), dict(letter_chart)
            legal_by_panel = []
            for variants in windows[2:]:
                accepted = []
                for noun, terminal in variants:
                    if all(sum(glyph in training_glyphs for glyph, _ in word) >= 2
                           for word in (noun, terminal)):
                        pairs = noun + terminal
                        if extend(training_glyphs, training_letters, pairs, policy == "injective") is not None:
                            accepted.append(pairs)
                qualified_windows += len(accepted)
                legal_by_panel.append(accepted)

            def maximum(panel, charts):
                if panel == len(legal_by_panel):
                    return 0
                best_here = maximum(panel + 1, charts)
                for pairs in legal_by_panel[panel]:
                    extension = extend(*charts, pairs, policy == "injective")
                    if extension is not None:
                        best_here = max(best_here, 1 + maximum(panel + 1, extension))
                return best_here

            best = max(best, maximum(0, (training_glyphs, training_letters)))
        results[policy] = {"trains": len(trained), "eligible_holdout_windows": qualified_windows,
                           "best_joint_holdouts": best}
    return results


def compatible(pairs, injective):
    return all((a != b or x == y) and (not injective or x != y or a == b)
               for (a, x), (b, y) in combinations(pairs, 2))


def replay_scores(windows, expected):
    for policy in POLICIES:
        injective = policy == "injective"
        best, chart_count, called = 0, 0, 0
        for east, west in product(*windows[:2]):
            base = sum(east + west, ())
            if not compatible(base, injective):
                continue
            chart_count += 1
            base_glyphs = {glyph for glyph, _ in base}
            options = []
            for panel in windows[2:]:
                valid = [
                    sum(candidate, ()) for candidate in panel
                    if min(sum(glyph in base_glyphs for glyph, _ in word) for word in candidate) >= 2
                    and compatible(base + sum(candidate, ()), injective)
                ]
                called += len(valid)
                options.append([()] + valid)
            for picked in product(*options):
                count = sum(bool(option) for option in picked)
                if count > best and all(compatible(a + b, injective)
                                        for a, b in combinations(picked, 2)):
                    best = count
        assert expected[policy] == {"trains": chart_count, "eligible_holdout_windows": called,
                                    "best_joint_holdouts": best}


def max_score(results):
    return max(row["best_joint_holdouts"] for row in results.values())


def describe_holdouts(windows, prepared, scored):
    observed = {}
    for policy, trained in prepared.items():
        rows = []
        for i, j, glyph_chart, _ in trained:
            east, west = windows[0][i], windows[1][j]
            trained_glyphs = {glyph for glyph, _ in glyph_chart}
            for name, options in zip(PANELS[2:], windows[2:]):
                for at, (noun, terminal) in zip(STARTS, options):
                    counts = [sum(glyph in trained_glyphs for glyph, _ in word) for word in (noun, terminal)]
                    if min(counts) >= 2 and compatible(sum(east + west, ()) + noun + terminal,
                                                       policy == "injective"):
                        rows.append({"panel": name, "trainer_terminal_starts": [STARTS[i], STARTS[j]],
                                     "heldout_terminal_start": at, "predicted_occurrences": counts,
                                     "both_anchors_copy_east1": (noun, terminal) == east})
        assert len(rows) == scored[policy]["eligible_holdout_windows"]
        observed[policy] = rows
    return observed


def synthetic(anchors, i):
    rng = random.Random(20261205345300 + i)
    alphabet = sorted(set("".join(anchors)))
    labels = rng.sample(screen.LABELS, 2 * len(alphabet))
    selected, rival_labels = labels[:len(alphabet)], labels[len(alphabet):]
    chart = dict(zip(alphabet, selected))
    panels = {}
    for j, name in enumerate(PANELS):
        cells = [66] + [None] * 89
        for start, word in zip((1, STARTS[(i + j) % len(STARTS)]), anchors):
            cells[start:start + len(word)] = [chart[ch] for ch in word]
        for k in range(1, len(cells)):
            if cells[k] is None:
                forbidden = {cells[k - 1], cells[k + 1] if k + 1 < len(cells) else None}
                cells[k] = rng.choice([glyph for glyph in screen.LABELS if glyph not in forbidden])
        assert all(a != b for a, b in zip(cells, cells[1:]))
        panels[name] = screen.Panel(tuple(cells), (-1, 25, 51, 77))
    rival = panels.copy()
    mapping = dict(zip(selected + rival_labels, rival_labels + selected))
    west = panels["west3"]
    rival["west3"] = screen.Panel(tuple(mapping.get(g, g) for g in west.values), west.row_starts)
    return panels, rival


def nulls(anchors):
    rng = random.Random(20261205345399)
    accepted = attempted = 0
    while accepted < screen.N_SHUFFLES:
        attempted += 1
        candidate = tuple("".join(rng.sample(word, len(word))) for word in anchors)
        if any(a == b for word in candidate for a, b in zip(word, word[1:])):
            continue
        assert tuple(map(Counter, candidate)) == tuple(map(Counter, anchors))
        accepted += 1
        yield candidate, attempted


def run():
    t0, started = perf_counter(), screen.utc()
    words, _ = screen.source_text(screen.SOURCE.read_bytes())
    normalized = [screen.normal_form(words, arm) for arm in screen.ARMS]
    anchors = normalized[0][0][::2]
    assert all(anchors == form[i][::2] for form in normalized for i in (0, 2))
    controls = []
    for i in range(24):
        row = []
        for panels in synthetic(anchors, i):
            windows = word_occurrences(panels, anchors)
            scored = score(windows, prepare(windows))
            replay_scores(windows, scored)
            row.append(max_score(scored))
        controls.append(row)
    positive = sum(p == 4 for p, _ in controls)
    false_calls = sum(r == 4 for _, r in controls)
    assert positive >= 18 and false_calls <= 2

    csv_raw = screen.CSV.read_bytes()
    physical = replay.PHYSICAL.read_bytes()
    panels = screen.csv_panels(csv_raw)
    independent = replay.physical_panels(physical, csv_raw)
    assert all(panels[name].values == independent[name][0] for name in PANELS)
    windows = word_occurrences(panels, anchors)
    for name, options in zip(PANELS, windows):
        values = independent[name][0]
        for at, (noun, terminal) in zip(STARTS, options):
            assert noun == tuple(zip(values[1:8], anchors[0]))
            assert terminal == tuple(zip(values[at:at + len(anchors[1])], anchors[1]))
    trained = prepare(windows)
    screen.write("anchor_seal.json", {"charts": trained, "sha256": screen.digest(screen.canonical_bytes(trained))})
    eye = score(windows, trained)
    replay_scores(windows, eye)
    score_eye = max_score(eye)
    scores = []
    for decoy, attempts in nulls(anchors):
        null_windows = word_occurrences(panels, decoy)
        scored = score(null_windows, prepare(null_windows))
        replay_scores(null_windows, scored)
        scores.append(max_score(scored))
    numerator = 1 + sum(value >= score_eye for value in scores)
    isolated = {policy: {
        "noun": [compatible(panel[0][0], policy == "injective") for panel in windows],
        "terminal": [[compatible(terminal, policy == "injective") for _, terminal in panel]
                     for panel in windows]
    } for policy in POLICIES}
    screen.write("anchors.json", {
        "started_utc": started, "finished_utc": screen.utc(), "elapsed_seconds": perf_counter() - t0,
        "eye": eye, "eye_holdouts": describe_holdouts(windows, trained, eye),
        "isolated_anchor_tests": isolated, "null_scores": scores, "null_attempts": attempts,
        "tail": [numerator, 400], "controls": controls,
    })
    print(json.dumps({"eye": eye, "tail": [numerator, 400], "controls": [positive, false_calls]}))


if __name__ == "__main__":
    run()
