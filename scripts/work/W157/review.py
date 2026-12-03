"""Independent CSV framing, Hall certificates, and literal offset replay."""

from collections import Counter
import csv
from itertools import combinations, permutations
from pathlib import Path


def csv_rows(file: Path, names):
    indexed = {name: {} for name in names}
    with file.open(newline="", encoding="utf-8") as stream:
        for record in csv.DictReader(stream):
            name = record["message"]
            if name in indexed:
                index = int(record["index"])
                digits = record["digits_base5"]
                value = int(record["value"])
                if index in indexed[name] or len(digits) != 3 or int(digits, 5) != value:
                    raise ValueError(f"Bad CSV record at {name}[{index}]")
                indexed[name][index] = value
    return [[name, [items[i] for i in range(len(items))]] for name, items in indexed.items()]


def frame(rows, size):
    first_cards = {values[0] for _, values in rows}
    if len(first_cards) != 1:
        raise ValueError("CSV first body cards disagree")
    hold = first_cards.pop()
    times = {label: set() for label in range(size) if label != hold}
    frames = []
    for name, values in rows:
        deck = list(range(size))
        selected = []
        for tick, card in enumerate(values[1:]):
            position = deck.index(card)
            if position == hold:
                raise ValueError("CSV replay selected the hold")
            times[position].add(tick)
            selected.append(position)
            deck[hold], deck[position] = card, deck[hold]
        frames.append([name, selected])
    return hold, times, frames


def hall_sets(times, groups, fixed):
    """Capacitated Hall via all subsets of the group side."""
    allowed = {
        label: {
            index for index, (length, _, budget) in enumerate(groups)
            if len({tick % length for tick in ticks}) <= budget
            and (label not in fixed or fixed[label] == index)
        }
        for label, ticks in times.items()
    }
    cuts = {}
    for count in range(len(groups) + 1):
        for subset in combinations(range(len(groups)), count):
            capacity = sum(groups[index][0] * groups[index][1] for index in subset)
            confined = [label for label, neighbors in allowed.items() if neighbors.issubset(subset)]
            if len(confined) > capacity:
                cuts[subset] = {"groups": list(subset), "capacity": capacity, "labels": sorted(confined)}
    return allowed, cuts


def triple(length, time_sets):
    """Literal occupancy gives the intersection sum and exact union minimum."""
    max_pairs = -1
    min_union = length + 1
    witness = None
    union_witness = None
    for shifts in permutations(range(1, length), 2):
        counts = Counter(
            (tick + shift) % length
            for times, shift in zip(time_sets, (0, *shifts))
            for tick in {t % length for t in times}
        )
        pairs = sum(count * (count - 1) // 2 for count in counts.values())
        if pairs > max_pairs:
            max_pairs, witness = pairs, shifts
        if len(counts) < min_union:
            min_union, union_witness = len(counts), shifts
    return max_pairs, witness, min_union, union_witness


class GroupMoments:
    """Set-based replay of both one-cycle overlap floors."""

    def __init__(self, times, length):
        self.length = length
        self.residues = {label: {tick % length for tick in ticks} for label, ticks in times.items()}
        translated = {
            label: [{(value + shift) % length for value in values} for shift in range(1, length)]
            for label, values in self.residues.items()
        }
        self.pair = {
            tuple(sorted((left, right))): max(
                (len(self.residues[left] & shifted) for shifted in translated[right]), default=0
            )
            for left, right in combinations(times, 2)
        }

    def terms(self, members, fillers):
        count = self.length - len(members)
        size = {label: len(values) for label, values in self.residues.items()}
        incidence = sum(size[label] for label in members)
        pairs = sum(self.pair[tuple(sorted(pair))] for pair in combinations(members, 2))
        fillers_size = sorted(size[label] for label in fillers)[:count]
        cross = sorted(
            (sum(self.pair[tuple(sorted((label, head)))] for head in members) for label in fillers),
            reverse=True,
        )[:count]
        tail = sorted(
            (self.pair[tuple(sorted(pair))] for pair in combinations(fillers, 2)),
            reverse=True,
        )[:count * (count - 1) // 2]
        return incidence, pairs, incidence + sum(fillers_size), pairs + sum(cross) + sum(tail)

    @staticmethod
    def floor(incidence, pairs):
        # The smallest integer >= I^2 / (I + 2P), without the producer's rounding formula.
        return next(
            candidate for candidate in range(incidence + 1)
            if candidate * (incidence + 2 * pairs) >= incidence ** 2
        )


def check_matching(allowed, groups, witness):
    if set(witness) != set(allowed):
        raise ValueError("Matching omitted a label")
    if any(group not in allowed[label] for label, group in witness.items()):
        raise ValueError("Matching uses a forbidden edge")
    counts = Counter(witness.values())
    if any(counts[i] != length * copies for i, (length, copies, _) in enumerate(groups)):
        raise ValueError("Matching violates capacities")
