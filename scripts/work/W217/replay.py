"""Rebuild lanes from eye coordinates and independently encrypt fixed settings."""

from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from string import ascii_uppercase


ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(codepoint) for codepoint in range(33, 127)
    if chr(codepoint) not in ascii_uppercase
)[:53]


@dataclass(frozen=True)
class Triangle:
    row_pair: int
    lane: int
    left: int
    coordinates: tuple
    digits: str

    @property
    def value(self):
        return int(self.digits, 5)

    @property
    def site(self):
        return self.row_pair, self.lane


def rebuild(rows, coordinates):
    """Classify by base/apex geometry without using labels, indices or parity of the weave."""
    assert len(rows) % 2 == 0
    eyes = {
        (row, column): digit
        for row, digits in enumerate(rows)
        for column, digit in enumerate(digits)
    }
    unused = set(eyes)
    triangles = []
    for vertices in coordinates:
        by_row = defaultdict(list)
        for row, column in vertices:
            unused.remove((row, column))
            by_row[row].append(column)
        top, bottom = sorted(by_row)
        assert top % 2 == 0 and bottom == top + 1
        base_row = top if len(by_row[top]) == 2 else bottom
        apex_row = bottom if base_row == top else top
        lane = int(base_row == bottom)
        base_left, base_right = sorted(by_row[base_row])
        apex_column, = by_row[apex_row]
        left_x2 = 2 * base_left + base_row % 2
        right_x2 = 2 * base_right + base_row % 2
        apex_x2 = 2 * apex_column + apex_row % 2
        assert right_x2 - left_x2 == 2 and 2 * apex_x2 == left_x2 + right_x2
        base = ((base_row, base_left), (base_row, base_right))
        ordered = (*base[::1 if lane == 0 else -1], (apex_row, apex_column))
        digits = "".join(str(eyes[vertex]) for vertex in ordered)
        triangles.append(Triangle(top // 2, lane, left_x2, ordered, digits))
    assert not unused
    return tuple(sorted(triangles, key=lambda tri: (tri.row_pair, tri.left)))


def build_plan(sites, clock, feed):
    """Use location lists to find clock indices and strictly earlier feed sites."""
    lane_sites = ([], [])
    for position, (_, lane) in enumerate(sites):
        lane_sites[lane].append(position)
    row_starts = {}
    for position, (row_pair, _) in enumerate(sites):
        row_starts.setdefault(row_pair, position)
    plan = []
    for position, (row_pair, lane) in enumerate(sites):
        own = lane_sites[lane]
        tick = bisect_left(own, position)
        if clock == "row":
            tick -= bisect_left(own, row_starts[row_pair])
        driver = 1 - lane if feed == "cross" else lane
        predecessor = None
        if feed != "zero":
            prior = bisect_left(lane_sites[driver], position)
            if prior:
                predecessor = lane_sites[driver][prior - 1]
        plan.append((lane, tick, driver, predecessor))
    return tuple(plan)


def forward(text, frame, sites, chart, rings, clock, feed, plan=None):
    if plan is None:
        plan = build_plan(sites, clock, feed)
    assert len(text) == len(sites) == len(plan)
    own_words = tuple(tuple(ALPHABET.index(letter) for letter in word) for word in rings)
    ranks, trace = [], []
    for letter, (lane, tick, driver, predecessor) in zip(text, plan):
        word = own_words[lane]
        base_rank = word[tick % len(word)]
        if feed == "zero":
            feedback = 0
        else:
            previous_rank = 0 if predecessor is None else ranks[predecessor]
            drive_word = own_words[driver]
            feedback = drive_word[previous_rank % len(drive_word)]
        ranks.append((ALPHABET.index(letter) + base_rank + feedback) % len(chart))
        trace.append((lane, tick, predecessor, base_rank, feedback))
    return (frame, *(chart[rank] for rank in ranks)), tuple(trace)
