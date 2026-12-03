"""Check literal alternate-order implementations against the April tally."""

import itertools
import json

from compare import EXPECTED, count_windows, count_windows_by_gap, load_inputs, select, viewer_totals, write_json
from recipe import alphabetize, column_hits, examples, report

ORDERS = ("forward", "reverse_within_row", "reverse_row_order", "reverse_whole")


def tracks(panels, values, split):
    partitions = []
    for panel, row in zip(panels, values):
        first, second = [], []
        for _, group in itertools.groupby(panel["trigrams"], key=lambda t: t["row_pair"]):
            strip = tuple(row[triangle["index"]] for triangle in group)
            if split == "parity":
                first.append(strip[::2])
                second.append(strip[1::2])
            else:
                midpoint = (len(strip) + 1) // 2
                first.append(strip[:midpoint])
                second.append(strip[midpoint:])
        partitions.append((first, second))
    return partitions


def order(blocks, rule):
    if rule == "reverse_within_row":
        blocks = [block[::-1] for block in blocks]
    if rule == "reverse_row_order":
        blocks = blocks[::-1]
    row = tuple(itertools.chain.from_iterable(blocks))
    return row[::-1] if rule == "reverse_whole" else row


def scan(rows):
    joins = (0,) * len(rows)
    counted = count_windows(rows, joins)
    assert counted == count_windows_by_gap(rows, joins)
    displayed = select(counted.candidates, rows, True)
    tally = report(rows, displayed)
    assert tally["totals"] == viewer_totals(displayed, counted.candidates, rows)
    return displayed, tally


def reversal_check(rows, original, summary):
    reversed_rows = tuple(row[::-1] for row in rows)
    actual, reversed_tally = scan(reversed_rows)
    expected = {}
    for key, sites in original.items():
        reverse_key = alphabetize([None if character == "." else character for character in key[::-1]])
        expected[reverse_key] = sorted(
            (stream, len(rows[stream]) - start - len(key)) for stream, start in sites
        )
    assert actual == expected
    assert reversed_tally == summary
    return len(expected), sum(map(len, expected.values()))


def main():
    panels, values, _, _, _ = load_inputs()
    diagnostics = []
    for split in ("parity", "contiguous"):
        streams = tracks(panels, values, split)
        for d, u in itertools.product(ORDERS, repeat=2):
            rows = tuple(order(track, rule) for pair in streams for track, rule in zip(pair, (d, u)))
            displayed, tally = scan(rows)
            failed = examples(rows)
            same_columns = column_hits(rows)["pairwise_matches"]
            hits = tally["totals"] == EXPECTED["A18"]
            shapes_match = tally["multiplicity"].get(3) == 2 and max(tally["multiplicity"]) == 3
            diagnostics.append({"split": split, "d": d, "u": u, "tally": tally,
                                "matching_examples": 28 - len(failed), "pairwise_columns": same_columns,
                                "totals_match": hits, "multiplicity_matches": shapes_match,
                                "all_checks_match": hits and shapes_match and not failed and same_columns == 390})
            if (split, d, u) == ("parity", "forward", "reverse_within_row"):
                control = reversal_check(rows, displayed, tally)
    data = {"reversal_control": control, "declarations": diagnostics}
    write_json("reversal.json", data)
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    main()
