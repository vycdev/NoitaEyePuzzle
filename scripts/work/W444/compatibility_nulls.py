"""W444 follow-up B: two calibrated references for digraph compatibility."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
import random
from time import perf_counter

import replay
import screen


WIDTH = 25
BITS = {pair: 1 << k for k, pair in enumerate(combinations(range(WIDTH), 2))}


def repeated_groups(sequence):
    groups = defaultdict(list)
    for i, value in enumerate(sequence):
        groups[value].append(i)
    return [indices for indices in groups.values() if len(indices) > 1]


def pair_mask(sequence):
    bits = 0
    for group in repeated_groups(sequence):
        for pair in combinations(group, 2):
            bits |= BITS[pair]
    return bits


def compatible(tokens, groups):
    return all(all(tokens[index] == tokens[group[0]] for index in group[1:]) for group in groups)


def windows(tapes):
    for name, tape in tapes.items():
        for start in range(len(tape) - WIDTH + 1):
            wire = tape[start:start + WIDTH]
            yield name, start, pair_mask(wire), repeated_groups(wire)


def companions(choices, tokens):
    pattern = pair_mask(tokens)
    hits = []
    for panel, start, required, repeats in choices:
        hit = (required & pattern) == required
        assert hit == compatible(tokens, repeats)
        if hit:
            hits.append((panel, start))
    return hits


def contract(quote):
    return (*quote.opportunities, tuple(sorted(Counter(quote.tokens).values())),
            sum(tag for _, tag in quote.tokens))


def reorder_terms(choices, base):
    halves = [[word.upper() for word in half] for half in replay.source_terms()]
    permutations_by_half = [sorted(set(permutations(part))) for part in halves]
    assert [len(group) for group in permutations_by_half] == [360, 24]
    histogram = Counter()
    patterns = set()
    for permuted in product(*permutations_by_half):
        quote = screen.quote_for(*permuted, 2)
        if contract(quote) != contract(base):
            continue
        assert (quote.tokens, quote.cut, quote.forecasts) == replay.source_units(permuted, 2)
        patterns.add(pair_mask(quote.tokens))
        histogram[len(companions(choices, quote.tokens))] += 1
    return {"orders": sum(histogram.values()), "distinct_patterns": len(patterns),
            "histogram": sorted(histogram.items())}


def physical_intervals():
    data = json.loads((screen.ROOT / "data/derived/messages.json").read_text())["messages"]
    intervals = {}
    for name, entry in data.items():
        spans = []
        start_raw = 0
        for i in range(0, len(entry["rows"]), 2):
            pair = entry["rows"][i:i + 2]
            eyes = sum(map(len, pair))
            assert eyes % 3 == 0
            stop_raw = start_raw + eyes // 3
            spans.append((max(0, start_raw - 1), stop_raw - 1))
            start_raw = stop_raw
        assert [spans[0][0], spans[-1][1]] == [0, len(entry["values"]) - 1]
        intervals[name] = spans
    return intervals


def matched_tapes(tapes, intervals, rng):
    shuffled = {}
    attempts = 0
    for panel, original in tapes.items():
        tape = list(original)
        for start, stop in intervals[panel]:
            lo = max(start + 1, 24)
            hi = stop - 1
            if lo >= hi:
                continue
            letters = original[lo:hi].copy()
            for _ in range(10_000):
                attempts += 1
                rng.shuffle(letters)
                candidate = [original[lo - 1], *letters, original[hi]]
                if all(a != b for a, b in zip(candidate, candidate[1:])):
                    tape[lo:hi] = letters
                    break
            else:
                raise RuntimeError("matched-tape cap; calibration UNKNOWN")
        assert tape[:24] == original[:24]
        assert all(a != b for a, b in zip(tape, tape[1:]))
        for start, stop in intervals[panel]:
            assert Counter(tape[start:stop]) == Counter(original[start:stop])
            assert (tape[start], tape[stop - 1]) == (original[start], original[stop - 1])
        shuffled[panel] = tape
    return shuffled, attempts


def rotate_labels(quote, rng, start):
    types = sorted(set(quote.tokens))
    chart = dict(zip(types, rng.sample([g for g in range(83) if g != 66], len(types))))
    th = ("TH", 0)
    if start == 0:
        assert quote.tokens[0] == th
        chart[th] = 66
    second = rng.choice([glyph for glyph in range(83) if glyph not in chart.values()])
    seen_th = 0
    wire = []
    for token in quote.tokens:
        if token == th:
            wire.append(chart[th] if seen_th % 2 == 0 else second)
            seen_th += 1
        else:
            wire.append(chart[token])
    assert seen_th >= 4
    return wire


def controls(quote):
    rng = random.Random(44431)
    report = []
    for i in range(24):
        start = rng.randint(0, 112 - WIDTH)
        wire = rotate_labels(quote, rng, start)
        true = screen.make_tape(rng, wire, start)
        pairs = sum(len(group) * (len(group) - 1) // 2 for group in repeated_groups(wire))
        assert pairs >= 3
        replacements = [(j, wire[k]) for j in range(1, WIDTH - 1) for k in range(WIDTH)
                        if quote.tokens[j] != quote.tokens[k] and wire[k] not in wire[j - 1:j + 2]]
        j, label = rng.choice(replacements)
        false = true.copy()
        false[start + j] = label
        assert all(a != b for a, b in zip(false, false[1:]))
        outcomes = []
        for tape in (true, false):
            data = list(windows({"plant": tape}))
            outcomes.append(("plant", start) in companions(data, quote.tokens))
        assert outcomes == [True, False]
        report.append({"index": i, "start": start, "repeat_pairs": pairs, "changed_offset": j})
    return report


def main():
    started = perf_counter()
    tapes, _, _ = replay.physical()
    quote = screen.get_arms()[2]
    observed_windows = list(windows(tapes))
    observed = companions(observed_windows, quote.tokens)
    assert len(observed_windows) == 811
    historical = json.loads((screen.RESULTS / "positions.json").read_text())
    assert observed == [(panel, start) for panel, start, loss in historical["arms"]["2"]["full"]["rows"] if loss[1] == 0]
    term_order = reorder_terms(observed_windows, quote)
    term_order["inclusive_tail"] = sum(freq for score, freq in term_order["histogram"] if score >= len(observed)) / term_order["orders"]
    intervals = physical_intervals()
    matched_counts = []
    attempts = 0
    rng = random.Random(44430)
    for _ in range(399):
        shuffle, draws = matched_tapes(tapes, intervals, rng)
        matched_counts.append(len(companions(windows(shuffle), quote.tokens)))
        attempts += draws
    glyph_shuffle = {"counts": matched_counts, "conditional_draw_attempts": attempts,
                     "inclusive_tail": (1 + sum(score >= len(observed) for score in matched_counts)) / 400}
    result = {"windows": len(observed_windows), "eye_hits": observed, "term_order": term_order,
              "matched_rows": glyph_shuffle, "controls": controls(quote), "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "compatibility_nulls.json", result)
    print(f"Eye {len(observed)} fits, {len({name for name, _ in observed})} panels")
    print(term_order)
    print(f"Row-matched tail {glyph_shuffle['inclusive_tail']}, range {min(matched_counts)}–{max(matched_counts)}, "
          f"mean {sum(matched_counts) / len(matched_counts):.3f}")
    print(f"{len(result['controls'])} paired controls, {result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
