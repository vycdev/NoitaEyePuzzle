"""Count adjacency violations in every W060 held-out corpus window."""

from collections import Counter
import math
import time

from work.W440 import inverse, literal, trial


MENU = trial.PRIMARY + inverse.INVERSE + (trial.BASELINES[0], trial.BASELINES[-1])


def path_indexed(widths, setting):
    path = []
    for start, order in trial.route_blocks(widths, setting):
        if setting.inverse:
            inverse_order = [None] * len(order)
            for wire, source in enumerate(order):
                inverse_order[source] = wire
            order = inverse_order
        path.extend(start + site for site in order)
    return tuple(path)


def path_literal(widths, setting):
    # Give each site a distinct known label within its pair and then add the pair's offset.
    identity_chart = tuple(range(trial.MOD))
    result = []
    start = 0
    for width in widths:
        body = trial.ALPHABET[:width]
        phase = setting.phase + (start if setting.carry else 0)
        result.extend(start + site for site in literal.forward(
            body, (width,), setting.counts, setting.direction, False, identity_chart, (),
            setting.inverse, phase))
        start += width
    return tuple(result)


def equality_arrays(text, max_lag):
    data = int.from_bytes(text, "little")
    low_bits = int.from_bytes(b"\x7f" * len(text), "little")
    high_bits = int.from_bytes(b"\x80" * len(text), "little")
    arithmetic, independent = {}, {}
    for lag in range(1, max_lag + 1):
        unequal = data ^ (data >> (8 * lag))
        # A nonzero byte sets its high bit directly, or sets it when 127 is added to its low seven bits.
        equal = ~(((unequal & low_bits) + low_bits) | unequal) & high_bits
        arithmetic[lag] = equal >> 7
        independent[lag] = int.from_bytes(bytes(x == y for x, y in zip(text, text[lag:])), "little")
    return arithmetic, independent


def edges(path):
    for x, y in zip(path, path[1:]):
        low, high = sorted((x, y))
        yield low, high - low


def restricted_edges(path, group, last_width):
    if group == "tail":
        return edges(path[-last_width:])
    if group == "seam":
        first_tail_cell = len(path) - last_width
        return edges(path[first_tail_cell - 1:first_tail_cell + 1])
    return edges(path)


def counts_at_starts(path, last_width, arrays, windows, mask, group):
    # Each byte accumulates a different start's count. At most 134 edges contribute to a byte.
    counts = 0
    for lower, lag in restricted_edges(path, group, last_width):
        counts += arrays[lag] >> (8 * lower)
    return (counts & mask).to_bytes(windows, "little")


def bitset_zeros(literal_path, last_width, bits, position_mask, boundaries, group):
    any_double = 0
    for lower, lag in restricted_edges(literal_path, group, last_width):
        any_double |= bits[lag] >> (8 * lower)
    admissible = position_mask & ~any_double
    return bin(admissible).count("1"), bin(admissible & boundaries).count("1")


def audit_direct(data, length, path, tail, groups):
    starts = range(0, len(groups["whole"]), 257)
    for start in starts:
        wire = tuple(data[start + source] for source in path)
        double = tuple(left == right for left, right in zip(wire, wire[1:]))
        assert groups["whole"][start] == sum(double)
        assert groups["tail"][start] == sum(double[length - tail:])
        assert groups["seam"][start] == double[length - tail - 1]
    return len(starts)


def score_shapes(heldout, shapes):
    test_groups = ("whole", "tail", "seam")
    # A seam can span at most a full pair on either side.
    max_lag = max(x + y - 1 for widths in shapes for x, y in zip(widths, widths[1:]))
    summary, checks = {}, Counter()
    for language, data in heldout.items():
        arrays, bits = equality_arrays(data, max_lag)
        space = trial.ALPHABET_RANKS[" "]
        boundaries = bytes(character != space and previous == space
                           for previous, character in zip(bytes((space,)) + data, data))
        boundary_bits = int.from_bytes(boundaries, "little")
        for setting in MENU:
            result = []
            for label, widths in zip(trial.LABELS, shapes):
                length, tail = sum(widths), widths[-1]
                windows = len(data) - length + 1
                window_mask = (1 << (8 * windows)) - 1
                position_mask = int.from_bytes(b"\x01" * windows, "little")
                word_start = boundaries[:windows]
                path = path_indexed(widths, setting)
                independent = path_literal(widths, setting)
                assert path == independent
                groups = {group: counts_at_starts(path, tail, arrays, windows, window_mask, group)
                          for group in test_groups}
                record = {"panel": label, "windows": windows, "word_starts": sum(word_start),
                          "tail_width": tail, "groups": {}}
                for group, values in groups.items():
                    frequencies = Counter(values)
                    distribution = [frequencies[i] for i in range(max(frequencies) + 1)]
                    boundary_count = sum(count == 0 and is_word_start for count, is_word_start
                                         in zip(values, word_start))
                    assert (distribution[0], boundary_count) == bitset_zeros(
                        independent, tail, bits, position_mask, boundary_bits, group)
                    record["groups"][group] = {"counts": distribution, "min": min(frequencies),
                                               "zero_at_word_start": boundary_count}
                result.append(record)
                checks["sampled_encodes"] += audit_direct(data, length, independent, tail, groups)
                checks["full_population_comparisons"] += len(groups)
                checks["curve_starts"] += windows
            source_log10 = {}
            for group in test_groups:
                probabilities = [record["groups"][group]["counts"][0] / record["windows"] for record in result]
                source_log10[group] = sum(map(math.log10, probabilities)) if all(probabilities) else None
            summary.setdefault(language, {})[setting.name] = {
                "panels": result, "independent_uniform_starts_log10": source_log10}
    return summary, checks


def main():
    started, start = trial.utc(), time.perf_counter()
    heldout = {language: trial.w060.halves(language)[1] for language in trial.w060.EDITIONS}
    panels, _ = trial.load_eyes()
    summary, checks = score_shapes(heldout, tuple(panel.widths for panel in panels))
    receipt = {"start_utc": started, "end_utc": trial.utc(), "elapsed_seconds": time.perf_counter() - start,
               "checks": checks, "results": summary}
    print(trial.write_json(trial.RESULTS / "source_windows.json", receipt), receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
