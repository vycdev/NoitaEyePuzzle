"""Reconstruct triangles from native rows and scatter pupils in physical space."""

import json
from collections import Counter, defaultdict
from pathlib import Path
from string import ascii_uppercase

# Priority assigned to each index by its position in the authored orb list.
PRIORITY = (2, 3, 10, 1, 4, 9, 8, 0, 6, 7, 5)
HEAD = ascii_uppercase + "ÅÄÖ "
TAIL = [chr(code) for code in range(33, 127) if chr(code) not in ascii_uppercase]
LETTERS = HEAD + "".join(TAIL[:53])


class Geometry:
    def __init__(self, lengths):
        self.lengths = tuple(lengths)
        self.stride = max(lengths)
        self.positions = [y * self.stride + x for y, length in enumerate(lengths) for x in range(length)]
        self.cells = []
        self.metadata = []
        assert len(lengths) % 2 == 0
        for y in range(0, len(lengths), 2):
            upper, lower = lengths[y:y + 2]
            base = y * self.stride
            # Consume a 2+1 window, then a 1+2 window, from each column triplet.
            for x in range(0, max(upper, lower), 3):
                top = [base + col for col in range(x, min(x + 3, upper))]
                bottom = [base + self.stride + col for col in range(x, min(x + 3, lower))]
                assert (len(top), len(bottom)) in ((3, 3), (2, 1))
                self.cells.append((top[0], top[1], bottom[0]))
                self.metadata.append((y // 2, "up"))
                if len(top) == 3:
                    self.cells.append((bottom[2], bottom[1], top[2]))
                    self.metadata.append((y // 2, "down"))
        assert sorted(cell for trio in self.cells for cell in trio) == self.positions

    def coordinate(self, point):
        return divmod(point, self.stride)

    def flatten_rows(self, rows):
        assert tuple(map(len, rows)) == self.lengths
        flat = [None] * (len(rows) * self.stride)
        for y, row in enumerate(rows):
            for x, value in enumerate(row):
                flat[y * self.stride + x] = value
        return flat

    def to_rows(self, physical):
        return [physical[y * self.stride:y * self.stride + length] for y, length in enumerate(self.lengths)]

    def extract(self, physical):
        return [int("".join(str(physical[cell]) for cell in trio), 5) for trio in self.cells]

    def lay_out(self, ranks):
        assert len(ranks) == len(self.cells)
        physical = [None] * (len(self.lengths) * self.stride)
        for value, trio in zip(ranks, self.cells):
            low, high_pair = value % 5, value // 5
            for cell, digit in zip(trio, (high_pair // 5, high_pair % 5, low)):
                physical[cell] = digit
        return physical

    def groups(self, first_raw):
        by_row_lane = defaultdict(list)
        for i, trio in enumerate(self.cells[first_raw:], first_raw):
            for lane, point in enumerate(trio):
                by_row_lane[(self.coordinate(point)[0], lane)].append(i)
        return by_row_lane

    def inventories(self, physical):
        budgets = defaultdict(Counter)
        for trio in self.cells:
            for lane, point in enumerate(trio):
                budgets[self.coordinate(point)[0], lane][physical[point]] += 1
        return dict(budgets)


class Scatter:
    def __init__(self, geometry, reset, external, rule):
        self.geometry = geometry
        self.start = 2 if external else 1
        self.moves = []
        self.inverse_at = {}
        block = []
        previous_pair = None
        for i, (trio, (pair, _)) in enumerate(zip(geometry.cells, geometry.metadata)):
            if i < self.start:
                for point in trio:
                    self.add(point, point)
                continue
            if len(block) == 11 or (reset and pair != previous_pair and block):
                self.scatter_block(block, rule)
                block = []
            block.append(trio)
            previous_pair = pair
        if block:
            self.scatter_block(block, rule)
        assert sorted(self.inverse_at) == geometry.positions
        assert sorted(self.inverse_at.values()) == geometry.positions
        self.target_from_source = {source: target for source, target in self.moves}

    def add(self, source, target):
        assert target not in self.inverse_at
        self.moves.append((source, target))
        self.inverse_at[target] = source

    def scatter_block(self, block, rule):
        # In a ragged block only the available priorities participate.
        ordered = sorted(range(len(block)), key=PRIORITY.__getitem__)
        ordinal = {index: position for position, index in enumerate(ordered)}
        for j, trio in enumerate(block):
            if rule == "identity":
                destinations = (j, j, j)
            elif rule == "whole":
                destinations = (ordinal[j],) * 3
            elif rule == "forward":
                destinations = (j, ordinal[j], ordered[j])
            else:
                assert rule == "swapped"
                destinations = (j, ordered[j], ordinal[j])
            for lane, target in enumerate(destinations):
                self.add(trio[lane], block[target][lane])

    def decode(self, physical):
        decoded = [None] * len(physical)
        for source, target in self.moves:
            decoded[target] = physical[source]
        return self.geometry.extract(decoded)

    def encode_ranks(self, decoded_ranks):
        decoded = self.geometry.lay_out(decoded_ranks)
        encoded = [None] * len(decoded)
        for source in self.geometry.positions:
            encoded[source] = decoded[self.target_from_source[source]]
        return encoded

    def encode_text(self, text, fixed_prefix):
        ranks = list(fixed_prefix) + [LETTERS.index(letter) for letter in text]
        return self.encode_ranks(ranks)


def read_json(path: Path):
    entries = json.loads(path.read_text(encoding="utf-8"))["messages"]
    data = {}
    for name, entry in entries.items():
        rows = entry["rows"]
        geometry = Geometry([len(row) for row in rows])
        physical = geometry.flatten_rows(rows)
        values = geometry.extract(physical)
        assert values == entry["values"]
        assert len(geometry.cells) == len(entry["trigrams"])
        for i, (trio, (pair, facing), declared) in enumerate(
            zip(geometry.cells, geometry.metadata, entry["trigrams"])
        ):
            assert i == declared["index"] and pair == declared["row_pair"] and facing == declared["type"]
            assert [list(geometry.coordinate(point)) for point in trio] == declared["coordinates"]
            assert [physical[point] for point in trio] == declared["digits"]
            assert values[i] == declared["value"]
        assert geometry.to_rows(physical) == rows
        data[name] = (geometry, physical, values)
    return data


def synthetic_geometry(pair_widths):
    lengths = []
    for width in pair_widths:
        groups, odd = divmod(width, 2)
        lengths.extend((3 * groups + 2 * odd, 3 * groups + odd))
    assert all(lengths)
    return Geometry(lengths)
