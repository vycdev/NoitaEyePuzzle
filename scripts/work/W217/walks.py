"""Count alphabet exceptions over the declared literal W217 ring walks."""

import json
import random
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby, product
from pathlib import Path
from string import ascii_lowercase, digits
from time import perf_counter

import replay
from paired import Schedule, coordinate_plan, serial_blocks
from trial import (
    ALPHABET, ALPHABET_HEAD, BULK, ENGLISH, FINNISH, PREFIX, RANK, RESULTS, Panel,
    dump, glyph_rows, identity, load_inputs, protocol_hash, toy_geometry,
)


BANDS = {"short": ("MGICK", "MAGICK"), "full": ("MK" + "MGICK" * 6, "MAGICK" * 4)}
SIGNS = tuple(product((1, -1), repeat=2))
UPPER = frozenset(RANK[letter] for letter in ALPHABET_HEAD)
BROAD = frozenset(RANK[letter] for letter in ALPHABET_HEAD + digits + ".,;:!?\"'()-" + "".join(
    letter for letter in ascii_lowercase if letter in ALPHABET
))
assert len(UPPER) == 30 and len(BROAD) == 66


@dataclass(frozen=True)
class Arm:
    band: str
    swapped: bool
    mode: str
    indicator: bool
    clock: str
    reset: bool

    @property
    def words(self):
        bands = BANDS[self.band]
        return bands[::-1] if self.swapped else bands

    @property
    def schedule(self):
        return Schedule(self.mode, self.indicator, self.words, self.clock)

    @property
    def label(self):
        frame = "indicator" if self.indicator else "canonical"
        assignment = "swapped" if self.swapped else "recorded"
        register = "reset" if self.reset else "carry"
        return f"{self.band}-{assignment}-{self.mode}-{frame}-{self.clock}-{register}"


ARMS = tuple(Arm(*option) for option in product(BANDS, (False, True), ("serial", "paired"),
                                               (False, True), ("row", "body"), (False, True)))


@lru_cache(None)
def walks(word):
    orders = {direction[i:] + direction[:i] for direction in (word, word[::-1])
              for i in range(len(word))}
    assert orders == {"".join(word[(start + step * i) % len(word)] for i in range(len(word)))
                      for start in range(len(word)) for step in (1, -1)}
    return tuple(tuple(RANK[letter] for letter in walk) for walk in sorted(orders))


def physical_plan(panel, arm):
    groups, plan = coordinate_plan(panel.physical, arm.schedule)
    if arm.reset:
        plan = tuple((lane, tick, driver, (
            prev if prev is not None and groups[i][0][0] == groups[prev][0][0] else None
        )) for i, (lane, tick, driver, prev) in enumerate(plan))
    return plan


def stream_plan(panel, arm):
    groups = tuple(serial_blocks(panel.sites))[int(arm.indicator):]
    latest, ticks = [None, None], [0, 0]
    plan = []
    previous_row = None
    for (row, _), group in groupby(enumerate(groups), lambda row: row[1][0]):
        if row != previous_row:
            if arm.reset:
                latest[:] = [None, None]
            if arm.clock == "row":
                ticks[:] = [0, 0]
        previous_row = row
        pending = []
        for i, (_, lane) in group:
            other = 1 - lane
            plan.append((lane, ticks[lane], other, latest[other]))
            ticks[lane] += 1
            if arm.mode == "serial":
                latest[lane] = i
            else:
                pending.append((lane, i))
        for lane, i in pending:
            latest[lane] = i
    return tuple(plan)


def observations(raw, plan, words, drop_raw, chart_rank):
    ranks = tuple(chart_rank[glyph] for glyph in raw[drop_raw:])
    lengths = tuple(map(len, words))
    assert len(ranks) == len(plan)
    return tuple((lane, tick % lengths[lane], (0 if prior is None else ranks[prior]) % lengths[other], rank)
                 for (lane, tick, other, prior), rank in zip(plan, ranks))


def mask_columns(variants):
    size = len(variants[0]) * len(variants[1])
    word_masks = []
    for lane, words in enumerate(variants):
        count_other = len(variants[1 - lane])
        masks = [defaultdict(int) for _ in words[0]]
        for index, word in enumerate(words):
            if lane == 0:
                bits = ((1 << count_other) - 1) << (index * count_other)
            else:
                bits = sum(1 << (index + i * len(words)) for i in range(count_other))
            for position, rank in enumerate(word):
                masks[position][rank] |= bits
        word_masks.append(tuple(tuple(col.items()) for col in masks))
    return size, tuple(word_masks)


@lru_cache(None)
def accept_masks(variants, signs):
    size, word_masks = mask_columns(variants)
    own_sign, feed_sign = signs
    upper_bits = sum(1 << rank for rank in UPPER)
    broad_bits = sum(1 << rank for rank in BROAD)

    @lru_cache(None)
    def accept(lane, tick, history, cipher):
        upper = broad = 0
        for own, left in word_masks[lane][tick]:
            base = cipher - own_sign * own
            for previous, right in word_masks[1 - lane][history]:
                bit = 1 << ((base - feed_sign * previous) % 83)
                if bit & broad_bits:
                    same_setting = left & right
                    broad |= same_setting
                    if bit & upper_bits:
                        upper |= same_setting
        return upper, broad

    return size, accept


def failure_planes(eligibility, width):
    """Accumulate each setting's exception count in binary bit planes."""
    whole = (1 << width) - 1
    planes = []
    for bits in eligibility:
        carry = bits ^ whole
        for i, plane in enumerate(planes):
            if not carry:
                break
            planes[i] = plane ^ carry
            carry &= plane
        if carry:
            planes.append(carry)
    return tuple(planes)


def expand(planes, width):
    values = [0] * width
    for shift, plane in enumerate(planes):
        bit = 1 << shift
        while plane:
            low = plane & -plane
            values[low.bit_length() - 1] |= bit
            plane ^= low
    return values


def minimum(planes, width):
    survivors = (1 << width) - 1
    best = 0
    for i in reversed(range(len(planes))):
        without = survivors & ~planes[i]
        if without:
            survivors = without
        else:
            best += 1 << i
    return best


def direct_costs(cells, variants, signs, suffix_start):
    """At each literal shift, test forward labels from every allowed plaintext rank."""
    own_sign, feed_sign = signs
    shifts = range(-24, 25)
    allowed = {
        shift: (sum(1 << ((rank + shift) % 83) for rank in UPPER),
                sum(1 << ((rank + shift) % 83) for rank in BROAD))
        for shift in shifts
    }
    indexed = tuple((lane, tick, previous, 1 << cipher, i >= suffix_start)
                    for i, (lane, tick, previous, cipher) in enumerate(cells))
    results = ([], [], [])
    for words in product(*variants):
        up, broad, suffix = 0, 0, 0
        for lane, tick, previous, bit, is_suffix in indexed:
            shift = own_sign * words[lane][tick] + feed_sign * words[1 - lane][previous]
            first, second = allowed[shift]
            up += not first & bit
            if not second & bit:
                broad += 1
                suffix += is_suffix
        results[0].append(up)
        results[1].append(broad)
        results[2].append(suffix)
    return results


def prove_bit_counts():
    rng = random.Random(217003)
    for _ in range(96):
        width, rows = rng.randrange(1, 150), rng.randrange(1, 70)
        bits = [rng.getrandbits(width) for _ in range(rows)]
        expected = [sum(not (mask & (1 << i)) for mask in bits) for i in range(width)]
        planes = failure_planes(bits, width)
        assert expand(planes, width) == expected
        assert minimum(planes, width) == min(expected)


def positive_controls():
    verified = 0
    for index, arm in enumerate(ARMS):
        rows, vertices = toy_geometry((5, 26, 13, 26, 17, 26))
        blank = replay.rebuild(rows, vertices)
        sites = tuple(tri.site for tri in blank[1:])
        panel = Panel("plant", (), sites, blank)
        plan = stream_plan(panel, arm)
        assert physical_plan(panel, arm) == plan
        variants = tuple(walks(word) for word in arm.words)
        option = tuple((index * multiplier + 1) % len(choices)
                       for choices, multiplier in zip(variants, (3, 5)))
        words = tuple(choices[i] for choices, i in zip(variants, option))
        own_sign, feed_sign = signs = SIGNS[index % len(SIGNS)]
        source = (ENGLISH if index % 2 == 0 else FINNISH).replace(".", " ")[:len(plan)]
        assert len(source) == len(plan) and set(source) <= set(ALPHABET_HEAD)
        chart = tuple(range(16, 99))
        chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
        cipher = []
        for letter, (lane, tick, driver, previous) in zip(source, plan):
            own, other = words[lane], words[driver]
            prior_rank = 0 if previous is None else cipher[previous]
            cipher.append((RANK[letter] + own_sign * own[tick % len(own)]
                           + feed_sign * other[prior_rank % len(other)]) % 83)
        fixed = (117, 66) if arm.indicator else (117,)
        raw = (*fixed, *(chart[rank] for rank in cipher))
        filled = replay.rebuild(glyph_rows(rows, vertices, raw), vertices)
        assert tuple(tri.value for tri in filled) == raw
        obs = observations(raw, physical_plan(Panel("plant", raw, sites, filled), arm),
                           arm.words, arm.schedule.drop_raw, chart_rank)
        size, allow = accept_masks(variants, signs)
        bit = 1 << (option[0] * len(variants[1]) + option[1])
        accept = [allow(*cell) for cell in obs]
        assert all(up & bit and broad & bit for up, broad in accept)
        assert minimum(failure_planes((up for up, _ in accept), size), size) == 0
        verified += 1
    return verified


def score_arms(panels, chart, nulls):
    chart_rank = {glyph: i for i, glyph in enumerate(chart)}
    summaries, null_minima = [], [10**9] * len(nulls)
    compared_values = 0
    for arm in ARMS:
        suffix_start = PREFIX - int(arm.indicator)
        drop = arm.schedule.drop_raw
        plans_phys = [physical_plan(panel, arm) for panel in panels]
        plans_csv = [stream_plan(panel, arm) for panel in panels]
        assert plans_phys == plans_csv
        eye = [observations(panel.raw, plan, arm.words, drop, chart_rank)
               for panel, plan in zip(panels, plans_phys)]
        eye_csv = [observations(panel.raw, plan, arm.words, drop, chart_rank)
                   for panel, plan in zip(panels, plans_csv)]
        shuffled = [[observations(raw, plan, arm.words, drop, chart_rank)
                     for raw, plan in zip(draw["raw"], plans_phys)] for draw in nulls]
        variants = tuple(walks(word) for word in arm.words)
        for signs in SIGNS:
            size, allow = accept_masks(variants, signs)
            packet_totals = [[0] * size for _ in range(3)]
            bodies = {}
            for panel, cells, cells_csv in zip(panels, eye, eye_csv):
                masks = [allow(*obs) for obs in cells]
                check = direct_costs(cells_csv, variants, signs, suffix_start)
                options = (tuple(head for head, _ in masks), tuple(broad for _, broad in masks),
                           tuple(broad for _, broad in masks[suffix_start:]))
                body = []
                for tally, bits, expected in zip(packet_totals, options, check):
                    observed = expand(failure_planes(bits, size), size)
                    assert expected == observed
                    compared_values += size
                    for j, count in enumerate(observed):
                        tally[j] += count
                    body.append({"minimum": min(observed), "zero": observed.count(0)})
                bodies[panel.name] = body
            suffix_cases = []
            for index, packet in enumerate(shuffled):
                mask_stream = (allow(*obs)[1] for body in packet for obs in body[suffix_start:])
                planes = failure_planes(mask_stream, size)
                floor = minimum(planes, size)
                null_minima[index] = min(null_minima[index], floor)
                suffix_cases.append(floor)
                if index == 0:
                    counts = [0] * size
                    for raw, plan in zip(nulls[0]["raw"], plans_csv):
                        cells = observations(raw, plan, arm.words, drop, chart_rank)
                        direct = direct_costs(cells, variants, signs, suffix_start)[2]
                        for k, count in enumerate(direct):
                            counts[k] += count
                    assert counts == expand(planes, size)
                    compared_values += size
            summaries.append({"arm": arm.label, "signs": signs, "settings": size,
                              "bodies": bodies, "packet": [{"minimum": min(row), "zero": row.count(0)}
                                                           for row in packet_totals],
                              "null_suffix_minima": suffix_cases})
    return summaries, null_minima, compared_values


def main():
    start = perf_counter()
    prove_bit_counts()
    control_count = positive_controls()
    panels, chart = load_inputs()
    source = BULK / "typed_nulls.jsonl"
    with source.open(encoding="utf-8") as file:
        nulls = [json.loads(next(file)) for _ in range(12)]
    summaries, null_minima, comparisons = score_arms(panels, chart, nulls)
    distinct_count = sum(row["settings"] for row in summaries)
    best_eye_suffix = min(row["packet"][2]["minimum"] for row in summaries)
    receipt = {"protocol_sha256": protocol_hash(
                   "### Follow-up 3 — Bound exceptions across literal ring walks"),
               "files": [identity(p) for p in (Path(__file__), source)],
               "positive_controls": control_count, "random_mask_controls": 96,
               "independently_matched_costs": comparisons,
               "settings": distinct_count, "alphabet_sizes": [len(UPPER), len(BROAD)],
               "walk_counts": {key: [len(walks(word)) for word in words] for key, words in BANDS.items()},
               "comparisons": summaries, "eye_suffix_minimum": best_eye_suffix, "null_minima": null_minima}
    dump(RESULTS / "walks.json", receipt)
    print(json.dumps({"wall_seconds": perf_counter() - start, "settings": distinct_count,
                      "eye_suffix_minimum": best_eye_suffix, "null_minima": null_minima,
                      "independently_matched_costs": comparisons}))


if __name__ == "__main__":
    main()
