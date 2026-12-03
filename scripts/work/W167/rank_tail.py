"""Certify a no-double key bound for the sole third-X source window."""

import itertools
from fractions import Fraction

import gate
import replay
import solver


RUNE_START = 24
RUNE_STOP = 49
REQUIRED_RANK = 71
WINDOW = 136


def locate():
    texts = gate.runes()[RUNE_START:RUNE_STOP]
    symbol = replay.CHART[REQUIRED_RANK]
    copies = replay.RANKS[symbol].index(REQUIRED_RANK) + 1
    reference = []
    for rune, text in enumerate(texts, RUNE_START + 1):
        count = text[:WINDOW].count(symbol)
        for offset in range(len(text) - WINDOW + 1):
            if count >= copies:
                reference.append((rune, offset))
            if offset + WINDOW < len(text):
                count += (text[offset + WINDOW] == symbol) - (text[offset] == symbol)
    intervals = set()
    for rune, text in enumerate(texts, RUNE_START + 1):
        positions = [position for position, character in enumerate(text) if character == symbol]
        for left, right in zip(positions, positions[copies - 1:]):
            intervals.update((rune, start) for start in range(max(0, right - WINDOW + 1),
                                                             min(left, len(text) - WINDOW) + 1))
    assert len(reference) == 1 and set(reference) == intervals
    rune, offset = reference[0]
    return texts[rune - RUNE_START - 1][offset:offset + WINDOW]


def tag_ranks(text):
    seen = {symbol: 0 for symbol in replay.SYMBOLS}
    ranks = []
    for symbol in text:
        block = replay.RANKS[symbol]
        ranks.append(block[seen[symbol] % len(block)])
        seen[symbol] += 1
    assert REQUIRED_RANK in ranks
    return ranks


def path_count(columns):
    width = len(columns)
    limit = (1 << width) - 1
    path_counts = [[0] * width for _ in range(limit + 1)]
    for i in range(width):
        path_counts[1 << i][i] = 1
    for used, endings in enumerate(path_counts):
        for last, count in enumerate(endings):
            if not count:
                continue
            for destination in range(width):
                bit = 1 << destination
                if (used & bit) == 0 and columns[last][-1] != columns[destination][0]:
                    path_counts[used | bit][destination] += count
    return sum(path_counts[-1])


def count_width(ranks, width):
    options = list(itertools.permutations(range(width)))
    dp_counts, literal_counts = [], []
    internally_clean = 0
    for first in options:
        middle = [rank for column in first for rank in ranks[column::width]]
        columns = [middle[column::width] for column in range(width)]
        if all(gate.no_doubles(column) for column in columns):
            internally_clean += 1
            dp_counts.append(path_count(columns))
        else:
            dp_counts.append(0)
        middle_grid = replay.forward(ranks, first)
        literal_counts.append(sum(gate.no_doubles(replay.forward(middle_grid, second)) for second in options))
    assert dp_counts == literal_counts
    return {
        "accepted_key_pairs": sum(dp_counts), "all_key_pairs": len(options)**2,
        "internally_clean_first_orders": internally_clean, "first_orders": len(options),
    }


def run():
    census = gate.load(gate.RESULT / "source_support.json")
    for length, opportunities in census["opportunities_per_rank_by_length"].items():
        assert opportunities[REQUIRED_RANK] == (int(length) == WINDOW)
    source = locate()
    ranks = tag_ranks(source)
    windows = census["window_counts_by_length"][str(WINDOW)]
    widths, bounds = {}, []
    for width in solver.WIDTHS:
        record = count_width(ranks, width)
        probability = Fraction(record["accepted_key_pairs"], record["all_key_pairs"])
        bound = probability * Fraction(gate.WINDOW_CAP, windows)
        bounds.append(bound)
        widths[width] = {**record, "key_fraction": float(probability),
                         "case_probability_upper_bound": float(bound)}
        print(width, widths[width], flush=True)
    joint = 2 * sum(bounds)
    gate.seal(gate.RESULT / "rare_rank_bound.json", {
        "utc": gate.now(), "rank": REQUIRED_RANK, "windows": windows, "proposals_per_case": gate.WINDOW_CAP,
        "widths": widths, "any_of_four_probability_upper_bound": float(joint), "bound_rational": str(joint),
    })


if __name__ == "__main__":
    run()
