"""Check clock-only maps with a universal adjacent-output inequality."""
from itertools import combinations
import json

from fa2101_glyphs import bodies, published_sheet


def clock_overlaps(sheet):
    images = [set() for _ in range(max(map(len, sheet.values())))]
    for row in sheet.values():
        for clock, glyph in enumerate(row):
            images[clock].add(glyph)
    return [
        [clock, sorted(left & right)]
        for clock, (left, right) in enumerate(zip(images, images[1:]))
        if left & right
    ]


def periodic_witnesses(sheet, period):
    return [
        [name, left, right, row[left]]
        for name, row in sheet.items()
        for left, right in combinations(range(len(row)), 2)
        if row[left] == row[right] and (right - left) % period in {1, period - 1}
    ]


def summarize(sheet, period, historical_count):
    overlaps = clock_overlaps(sheet)
    return {
        "overlapping_clocks": len(overlaps),
        "distinct_clock_glyph_overlaps": sum(len(items) for _, items in overlaps),
        "example": overlaps[0] if overlaps else None,
        "zero_based_periodic_witnesses": periodic_witnesses(
            dict(list(sheet.items())[:historical_count]), period
        ),
    }


def main():
    # Both letters are allowed at every clock. Use two different glyphs per
    # phase, with disjoint images at adjacent phases including the wrap.
    positive = {
        "east1": [2 * (clock % 5) for clock in range(8)],
        "west1": [2 * (clock % 5) + 1 for clock in range(8)],
    }
    negative = {name: row.copy() for name, row in positive.items()}
    negative["east1"][4] = 0
    negative["west1"][1] = 0
    accepted = summarize(positive, 5, 2)
    rejected = summarize(negative, 5, 2)
    assert accepted["overlapping_clocks"] == 0 and not accepted["zero_based_periodic_witnesses"]
    assert rejected["overlapping_clocks"] and rejected["zero_based_periodic_witnesses"]
    sheet = bodies(published_sheet())
    published = summarize(sheet, 83, 8)
    omitted = {name: row for name, row in sheet.items() if name not in {"east1", "west1"}}
    sensitivity = summarize(omitted, 83, 0)
    agree = (
        published["overlapping_clocks"] == 46
        and published["distinct_clock_glyph_overlaps"] == 59
        and sensitivity["overlapping_clocks"] == 38
        and sensitivity["distinct_clock_glyph_overlaps"] == 47
        and published["zero_based_periodic_witnesses"] == [
            ["east3", 19, 101, 47], ["west3", 12, 96, 48], ["west3", 23, 107, 11]
        ]
    )
    print(json.dumps({
        "synthetic": {"satisfying": accepted, "violating": rejected},
        "published": published,
        "omit_east1_west1": sensitivity,
        "verdict": "AGREE" if agree else "DISAGREE",
    }, indent=2))


if __name__ == "__main__":
    main()
