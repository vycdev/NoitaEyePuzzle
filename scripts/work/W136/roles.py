"""Packed support unions and circular propagation of mandatory clock roles."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W093"))
from packed import Lanes, WIDTH
from screen import body_masks, load_eyes


def bits(word):
    while word:
        bit = word & -word
        yield bit
        word ^= bit


def permits(left_first, left_second, right_first, right_second):
    # Incoming roles are B,C. Outgoing roles are A,B. A zero is unassigned.
    return not (
        left_first & right_first
        or left_second & (right_first | right_second)
        or (left_first and right_second and left_first != right_second)
    )


def transfer(before, after):
    first, second = before
    outgoing_first, outgoing_second = after
    return (
        permits(first, second, outgoing_first, outgoing_second)
        | (permits(first, second, outgoing_second, outgoing_first) << 1),
        permits(second, first, outgoing_first, outgoing_second)
        | (permits(second, first, outgoing_second, outgoing_first) << 1),
    )


def advance(domain, from_first, from_second):
    return (from_first if domain & 1 else 0) | (from_second if domain & 2 else 0)


class Packed:
    def __init__(self, packet, period, alphabet):
        self.period = period
        self.alphabet = alphabet
        self.lanes = Lanes(period)
        self.check_capacity = sum((len(body) + period - 1) // period for body in packet) > alphabet
        self.tables = tuple(
            tuple(self.lanes.rotate(word, origin) for origin in range(period))
            for word in map(self.lanes.pack, body_masks(packet, period))
        )
        self.one_or_more = 127 * self.lanes.lane_starts
        self.two_or_more = 126 * self.lanes.lane_starts
        self.three_or_more = 125 * self.lanes.lane_starts
        self.over_capacity = (127 - alphabet) * self.lanes.lane_starts
        self.lane_mask = (1 << WIDTH) - 1

    @staticmethod
    def merge(left, right):
        return left | right

    def unpack(self, word):
        return tuple((word >> (WIDTH * q)) & self.lane_mask for q in range(self.period))

    def check(self, occupied):
        lanes = self.lanes
        high = lanes.high_count_bits
        if self.check_capacity and (lanes.multiply_counts(occupied) + self.over_capacity) & high:
            return "capacity"
        intersection = occupied & lanes.rotate(occupied, self.period - 1)
        counts = lanes.multiply_counts(intersection)
        if (counts + self.three_or_more) & high:
            return "intersection"

        doubles = (counts + self.two_or_more) & high
        adjacent_doubles = doubles & lanes.rotate(doubles, self.period - 1)
        if adjacent_doubles:
            triples = intersection & lanes.rotate(intersection, self.period - 1)
            for bit in bits(adjacent_doubles):
                position = bit.bit_length() - 8
                shared = (triples >> position) & self.lane_mask
                if not shared or shared & (shared - 1):
                    return "two_two"

        active = (counts + self.one_or_more) & high
        adjacent = active & lanes.rotate(active, self.period - 1)
        if not adjacent:
            return "passes"

        active = adjacent | lanes.rotate(adjacent, 1)
        positions = bits(active)
        first_position = next(positions).bit_length() - 8
        first_mask = (intersection >> first_position) & self.lane_mask
        smallest = first_mask & -first_mask
        first = smallest, first_mask ^ smallest
        previous = first
        previous_position = first_position
        path_first, path_second = 1, 2
        for bit in positions:
            position = bit.bit_length() - 8
            mask = (intersection >> position) & self.lane_mask
            smallest = mask & -mask
            pair = smallest, mask ^ smallest
            if position == previous_position + WIDTH:
                options = transfer(previous, pair)
                path_first = advance(path_first, *options)
                path_second = advance(path_second, *options)
                if not (path_first | path_second):
                    return "roles"
            else:
                # Empty boundary between components, so either current choice is available.
                path_first = 3 if path_first else 0
                path_second = 3 if path_second else 0
            previous, previous_position = pair, position
        if first_position == 0 and previous_position == WIDTH * (self.period - 1):
            options = transfer(previous, first)
            if not (advance(path_first, *options) & 1 or advance(path_second, *options) & 2):
                return "roles"
        return "passes"
