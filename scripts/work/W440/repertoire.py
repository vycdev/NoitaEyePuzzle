"""Exact support and continuation bounds for arbitrary native-row permutations."""

import itertools
import random
import time
from collections import Counter

from work.W440 import trial


PUNCTUATION = ".,;:!?-'\"()"
FIXED_CHARACTERS = {
    30: trial.ALPHABET[:30],
    41: trial.ALPHABET[:30] + PUNCTUATION,
    66: trial.ALPHABET[:30] + PUNCTUATION + "0123456789" + trial.ALPHABET[-15:],
}
BUDGETS = (27, 30, 41, 56, 66, 74, 78, 82)
WINDOW = 32


def partition(values, widths):
    rows = []
    start = trial.FRAME
    for width in widths:
        rows.append(values[start:start + width])
        start += width
    assert start == len(values)
    return tuple(rows)


def span_bound(widths, legal):
    longest = max(legal)
    for first in range(len(widths)):
        if not legal[first]:
            continue
        inside = 0
        for last in range(first + 1, len(widths)):
            if legal[last]:
                longest = max(longest, legal[first] + inside + legal[last])
            if legal[last] != widths[last]:
                break
            inside += widths[last]
    return longest


def explicit_run(rows, allowed):
    offsets = tuple(itertools.accumulate((0, *map(len, rows))))
    capacity = [sum(label in allowed for label in row) for row in rows]
    best = 0
    for start in range(offsets[-1]):
        for stop in range(start + best + 1, offsets[-1] + 1):
            for left, right, cap in zip(offsets, offsets[1:], capacity):
                if min(right, stop) - max(left, start) > cap:
                    break
            else:
                best = stop - start
    return best


def chart_bound(rows_by_panel, palettes, audit=False):
    counts = {}
    for size, allowed in palettes.items():
        counts[size] = []
        for rows in rows_by_panel:
            widths = tuple(map(len, rows))
            legal = [sum(label in allowed for label in row) for row in rows]
            best = span_bound(widths, legal)
            if audit:
                assert best == explicit_run(rows, allowed)
            counts[size].append({"outside": sum(widths) - sum(legal), "longest_possible_run": best,
                                 "tail_outside": widths[-1] - legal[-1]})
    return counts


def as_mask(symbols):
    return sum(1 << value for value in set(symbols))


def count_bits(value):
    return bin(value).count("1")


def collect_spans(rows, target):
    counts = [Counter(row) for row in rows]
    masks = [as_mask(row) for row in rows]
    spans = []
    for first, row in enumerate(rows):
        if len(row) >= target:
            spans.append((0, 0, tuple(counts[first].items())))
        inside_mask = inside_size = 0
        for last in range(first + 1, len(rows)):
            if inside_size + len(row) + len(rows[last]) >= target:
                ends = counts[first] + counts[last]
                spans.append((inside_mask, inside_size, tuple(ends.items())))
            inside_mask |= masks[last]
            inside_size += len(rows[last])
    return spans


def alphabetical_minimum(anchor, spans, target):
    best = trial.MOD
    for interior, length, endpoints in spans:
        forced = anchor | interior
        size = count_bits(forced)
        if size >= best:
            continue
        available = length
        extra_counts = []
        for value, count in endpoints:
            if (forced >> value) & 1:
                available += count
            else:
                extra_counts.append(count)
        for count in sorted(extra_counts, reverse=True):
            if available >= target:
                break
            size += 1
            available += count
        assert available >= target
        best = min(best, size)
    return best


def replay_spans(rows, target):
    spans = []
    for start in range(len(rows)):
        for end in range(start + 1, len(rows) + 1):
            if sum(map(len, rows[start:end])) < target:
                continue
            interior = tuple(itertools.chain.from_iterable(rows[start + 1:end - 1]))
            endpoints = rows[start] if start == end - 1 else rows[start] + rows[end - 1]
            spans.append((set(interior), len(interior), endpoints))
    return spans


def knapsack_minimum(anchor, spans, target):
    best = trial.MOD
    for interior, length, endpoints in spans:
        forced = anchor | interior
        if len(forced) >= best:
            continue
        remaining = target - length - sum(value in forced for value in endpoints)
        if remaining <= 0:
            best = len(forced)
            continue
        gains = set(endpoints) - forced
        unreachable = trial.MOD + 1
        choices = [0] + [unreachable] * remaining
        for value in gains:
            gain = endpoints.count(value)
            for step in range(remaining - 1, -1, -1):
                end = min(step + gain, remaining)
                choices[end] = min(choices[end], choices[step] + 1)
        assert choices[-1] < unreachable
        best = min(best, len(forced) + choices[-1])
    return best


def unnamed_bound(rows_by_panel, target, audit=False):
    fast = [collect_spans(rows, target) for rows in rows_by_panel]
    symbols = [set(itertools.chain.from_iterable(rows)) for rows in rows_by_panel]
    masks = list(map(as_mask, symbols))
    if audit:
        independent = [replay_spans(rows, target) for rows in rows_by_panel]
    pairs, continuations = {}, {}
    for first, second in itertools.combinations(range(len(rows_by_panel)), 2):
        pair = masks[first] | masks[second]
        pairs[first, second] = count_bits(pair)
        if audit:
            forced = symbols[first] | symbols[second]
            assert pairs[first, second] == len(forced)
        for third in range(len(rows_by_panel)):
            if third in (first, second):
                continue
            size = alphabetical_minimum(pair, fast[third], target)
            if audit:
                assert size == knapsack_minimum(forced, independent[third], target)
            continuations[first, second, third] = size
    return pairs, continuations


def longest_run(marked):
    return max((sum(1 for _ in run) for allowed, run in itertools.groupby(marked) if allowed), default=0)


def validate_small():
    rng = random.Random(20261211440)
    for _ in range(128):
        symbols = tuple(range(rng.randint(2, 5)))
        panels = tuple(tuple(tuple(rng.choice(symbols) for _ in range(rng.randint(1, 3)))
                             for _ in range(rng.randint(1, 3))) for _ in range(3))
        target = rng.randint(1, min(sum(map(len, rows)) for rows in panels))
        _, computed = unnamed_bound(panels, target, audit=True)
        for configuration, actual in computed.items():
            first, second, third = configuration
            required = set(itertools.chain.from_iterable(panels[first] + panels[second]))
            ready = False
            for width in range(len(required), len(symbols) + 1):
                for chosen in itertools.combinations(symbols, width):
                    if not required.issubset(chosen):
                        continue
                    marked = [tuple(label in chosen for label in row) for row in panels[third]]
                    permutations = (set(itertools.permutations(row)) for row in marked)
                    literal = max(longest_run(itertools.chain.from_iterable(rows))
                                  for rows in itertools.product(*permutations))
                    assert literal == span_bound(tuple(map(len, marked)), list(map(sum, marked)))
                    if literal >= target:
                        ready = True
                        break
                if ready:
                    break
            assert ready and actual == width
    return 128


def validate_plants(panels, chart, palettes):
    heldout = {language: trial.w060.halves(language)[1] for language in trial.w060.EDITIONS}
    filtered = {language: bytes(rank for rank in text if rank < 30) for language, text in heldout.items()}
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = 0
    for packet in range(8):
        rows_by_panel = []
        for i, panel in enumerate(panels):
            language = ("EN", "FI")[(packet + i) % 2]
            start = 1101 + 211 * (len(panels) * packet + i)
            expected = filtered[language][start:start + trial.LENGTHS[i]]
            text = trial.text_for(expected)
            setting = trial.PRIMARY[(packet + i) % len(trial.PRIMARY)]
            framing = panel.values[:trial.FRAME]
            wire = trial.literal_encode(text, panel.widths, setting, chart, framing)
            assert wire == trial.encode(text, panel.widths, setting, chart, framing)
            assert trial.decode(wire, panel.widths, setting, ranks) == expected
            rows_by_panel.append(partition(wire, panel.widths))
            checked += 1
        fixed = chart_bound(rows_by_panel, {30: palettes[30]}, audit=True)[30]
        assert all(record["outside"] == 0 and record["longest_possible_run"] == size
                   for record, size in zip(fixed, trial.LENGTHS))
        pairs, continuations = unnamed_bound(rows_by_panel, WINDOW, audit=True)
        assert max(pairs.values()) <= 30 and max(continuations.values()) <= 30
    return checked


def task_counts(packet, widths, palettes, audit=False, retain_detail=False):
    rows = tuple(partition(ranks, shape) for ranks, shape in zip(packet, widths))
    fixed = chart_bound(rows, palettes, audit=audit)
    pairs, continuations = unnamed_bound(rows, WINDOW, audit=audit)
    summary = {"fixed_chart": fixed, "minimum_pair_size": min(pairs.values()),
               "minimum_pair_and_continuation_size": min(continuations.values()),
               "feasible_pairs": {size: sum(count <= size for count in pairs.values()) for size in BUDGETS},
               "feasible_triples": {size: sum(count <= size for count in continuations.values()) for size in BUDGETS}}
    if retain_detail:
        summary["pair_table"] = {" ".join(trial.LABELS[i] for i in key): size for key, size in pairs.items()}
        summary["pair_and_third_table"] = {" ".join(trial.LABELS[i] for i in key): size
                                           for key, size in continuations.items()}
    return summary


def main():
    started, start = trial.utc(), time.perf_counter()
    tiny_checks = validate_small()
    panels, chart = trial.load_eyes()
    widths = tuple(panel.widths for panel in panels)
    palettes = {size: {chart[trial.ALPHABET_RANKS[character]] for character in characters}
                for size, characters in FIXED_CHARACTERS.items()}
    assert all(len(allowed) == size for size, allowed in palettes.items())
    plants = validate_plants(panels, chart, palettes)
    eye = tuple(panel.values for panel in panels)
    eye_summary = task_counts(eye, widths, palettes, audit=True, retain_detail=True)
    controls = {arm: [] for arm in trial.ARMS}
    for arm, draw, packet, _ in trial.sample_controls(eye):
        result = task_counts(packet, widths, palettes, audit=(draw <= 4))
        assert result["feasible_pairs"] == eye_summary["feasible_pairs"]
        controls[arm].append(result)
    fixed_outputs = {}
    for path, get_eye in ((trial.RESULTS / "trial.json", lambda receipt: receipt["eye"]),
                          (trial.RESULTS / "inverse.json", lambda receipt: receipt["inverse"]["eye"])):
        for name, result in get_eye(trial.json.loads(path.read_text(encoding="utf-8"))).items():
            fixed_outputs[name] = {}
            for size, characters in FIXED_CHARACTERS.items():
                spans = [longest_run(character in characters for character in text) for text in result["texts"]]
                assert all(n <= record["longest_possible_run"]
                           for n, record in zip(spans, eye_summary["fixed_chart"][size]))
                fixed_outputs[name][size] = spans
    receipt = {"start_utc": started, "end_utc": trial.utc(), "elapsed_seconds": time.perf_counter() - start,
               "tiny_cases": tiny_checks, "plant_panels": plants, "window": WINDOW,
               "eye": eye_summary, "fixed_output_runs": fixed_outputs, "controls": controls}
    print(trial.write_json(trial.RESULTS / "repertoire.json", receipt), receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
