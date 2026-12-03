"""Frozen W179 detector and two structure-matched nulls."""

import csv
import hashlib
import json
import math
import re
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES

OUT = ROOT / "results/work/W179"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NICKNAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTH = max(LENGTHS)
DIGITS = np.array([(v // 25, v // 5 % 5, v % 5) for v in range(125)])
COORDINATES = tuple(combinations(range(3), 2))
LAGS = np.arange(1, 9)
FORK_NODES = (
    (2, ((0, 1, 2), (3, 4, 5, 6, 7, 8))),
    (5, ((3,), (5,), (4, 6, 7, 8))),
    (9, ((4,), (6, 7, 8))),
    (20, ((6,), (7,), (8,))),
    (24, ((0,), (1,), (2,))),
)
DEPTHS = {
    tuple(sorted((i, j))): depth
    for depth, children in FORK_NODES
    for a, b in combinations(children, 2)
    for i in a
    for j in b
}
CUTS = tuple(max(depth for pair, depth in DEPTHS.items() if i in pair)
             for i in range(len(NAMES)))
SPLITS = (tuple(range(6)), tuple(range(6, 9)))
EYE_NULL_SEED = 179214101
NULL_DRAWS = 399
SUFFIX_CAP = 262_144


def atlas_mask():
    mask = np.zeros((len(NAMES), WIDTH), dtype=bool)
    count = 0
    for line in ATLAS.read_text().splitlines():
        if not re.match(r"^\| P\d\d \| [EW]\d \[", line):
            continue
        endpoints = re.findall(r"([EW]\d) \[(\d+),(\d+)\)", line)
        assert len(endpoints) == 2
        for name, start, end in endpoints:
            i = NICKNAMES.index(name)
            assert 0 <= int(start) < int(end) <= LENGTHS[i]
            mask[i, int(start):int(end)] = True
        count += 1
    assert count == 18 and mask.sum() == 363
    return mask


def pack(bodies):
    assert tuple(map(len, bodies)) == LENGTHS
    packet = np.zeros((len(NAMES), WIDTH), dtype=np.int16)
    for i, body in enumerate(bodies):
        packet[i, :len(body)] = body
    return packet


def check_packet(packet):
    for (i, j), depth in DEPTHS.items():
        assert np.array_equal(packet[i, :depth], packet[j, :depth])
        assert packet[i, depth] != packet[j, depth]
    counters = [np.bincount(packet[i, :n], minlength=125) for i, n in enumerate(LENGTHS)]
    assert np.count_nonzero(np.sum(counters, axis=0)) == 83
    for i, n in enumerate(LENGTHS):
        assert np.all(packet[i, 1:n] != packet[i, :n-1])
    return counters


def read_eye():
    glyphs = {name: [] for name in NAMES}
    with CSV.open(newline="") as stream:
        for row in csv.DictReader(stream):
            values = glyphs[row["message"]]
            assert int(row["index"]) == len(values)
            value = int(row["value"])
            assert tuple(map(int, row["digits_base5"])) == tuple(DIGITS[value])
            values.append(value)
    assert all(glyphs[name][1] == 66 for name in NAMES)
    return pack([glyphs[name][1:] for name in NAMES])


def traces(packets):
    digits = DIGITS[packets]
    bits = np.zeros_like(digits, dtype=bool)
    bits[:, :, 1:] = digits[:, :, :-1] == digits[:, :, 1:]
    return bits


class Geometry:
    def __init__(self, mask):
        self.mask = mask
        self.movable = [
            np.flatnonzero(~mask[i, :n] & (np.arange(n) > cut))
            for i, (n, cut) in enumerate(zip(LENGTHS, CUTS))
        ]
        self.excess_rows = [
            rows[~mask[i, rows - 1]] for i, rows in enumerate(self.movable)
        ]
        self.excess_n = np.array(list(map(len, self.excess_rows)))
        self.windows = []
        self.denominators = []
        self.scales = []
        for split in SPLITS:
            windows = []
            for lag in LAGS:
                eligible = []
                for i, j in combinations(split, 2):
                    depth = DEPTHS[i, j]
                    start = depth + lag - 2
                    end = start + 4
                    if end <= min(LENGTHS[i], LENGTHS[j]) and not mask[
                            [i, j], start:end].any():
                        eligible.append((i, j, depth + lag))
                windows.append(eligible)
            denominators = np.array([2 * len(eligible) for eligible in windows])
            scale = math.lcm(*(int(n) for n in denominators if n)) or 1
            self.windows.append(windows)
            self.denominators.append(denominators)
            self.scales.append(scale)


class Scores:
    def __init__(self, bits, geometry):
        joint = np.stack([bits[..., a] & bits[..., b] for a, b in COORDINATES], axis=-1)
        self.margins = np.stack([bits[:, i, rows].sum(axis=1)
                                 for i, rows in enumerate(geometry.excess_rows)], axis=1)
        self.joints = np.stack([joint[:, i, rows].sum(axis=1)
                                for i, rows in enumerate(geometry.excess_rows)], axis=1)
        self.excess_num = []
        self.excess_den = []
        self.concordance = []
        self.numerator = []
        self.scaled = []
        for split, windows, den, scale in zip(
                SPLITS, geometry.windows, geometry.denominators, geometry.scales):
            n = geometry.excess_n[list(split)]
            common = math.lcm(*map(int, n))
            margins = self.margins[:, split]
            marginal_products = np.stack([margins[..., a] * margins[..., b]
                                          for a, b in COORDINATES], axis=-1)
            counts = self.joints[:, split] * n[None, :, None] - marginal_products
            self.excess_num.append((counts * (common // n)[None, :, None]).sum(axis=1))
            self.excess_den.append(common * int(n.sum()))
            concordance = np.zeros((len(bits), len(COORDINATES), len(LAGS), 3),
                                   dtype=np.int64)
            for lag_index, rows in enumerate(windows):
                if rows:
                    i, j, anchor = np.array(rows).T
                    times = anchor[:, None] + np.arange(-1, 2)
                    same = joint[:, i[:, None], times] == joint[:, j[:, None], times]
                    concordance[:, :, lag_index] = same.sum(axis=1).transpose(0, 2, 1)
            num = concordance @ np.array([-1, 2, -1])
            scaled = np.full_like(num, 2 * scale)
            present = den > 0
            scaled[:, :, present] = num[:, :, present] * (scale // den[present])
            self.concordance.append(concordance)
            self.numerator.append(num)
            self.scaled.append(scaled)

        packet = np.arange(len(bits))
        self.pair, self.lag = np.divmod(self.scaled[0].reshape(len(bits), -1).argmin(axis=1),
                                      len(LAGS))
        self.train_ok = ((self.scaled[0][packet, self.pair, self.lag] < 0)
                         & (self.excess_num[0][packet, self.pair] > 0))
        self.held_score = self.scaled[1][packet, self.pair, self.lag]
        self.held_ok = ((geometry.denominators[1][self.lag] >= 4)
                        & (self.held_score < 0)
                        & (self.excess_num[1][packet, self.pair] > 0))
        self.eligible = self.train_ok & self.held_ok

    def summary(self, geometry, index=0, full=False):
        pair, lag = int(self.pair[index]), int(self.lag[index])
        summary = {
            "pair": [axis + 1 for axis in COORDINATES[pair]], "lag": int(LAGS[lag]),
            "train_ok": bool(self.train_ok[index]), "held_ok": bool(self.held_ok[index]),
            "pre_tail_pass": bool(self.eligible[index]),
            "contrast": [
                [int(self.numerator[s][index, pair, lag]),
                 int(geometry.denominators[s][lag])] for s in range(2)
            ],
            "concordance": [self.concordance[s][index, pair, lag].tolist() for s in range(2)],
            "excess": [[int(self.excess_num[s][index, pair]), self.excess_den[s]]
                       for s in range(2)],
        }
        if full:
            summary["all_concordance"] = [rows[index].tolist() for rows in self.concordance]
            summary["all_excess"] = [[rows[index].tolist(), den]
                                     for rows, den in zip(self.excess_num, self.excess_den)]
            summary["marginals_by_body"] = self.margins[index].tolist()
            summary["joint_by_body"] = self.joints[index].tolist()
        return summary


def suffix_permutations(packet, geometry, rng, draws):
    outputs = np.broadcast_to(packet, (draws, *packet.shape)).copy()
    attempts = np.zeros((draws, len(NAMES)), dtype=int)
    for i, (n, rows) in enumerate(zip(LENGTHS, geometry.movable)):
        missing = np.arange(draws)
        while len(missing):
            attempts[missing, i] += 1
            if attempts[missing, i].max() > SUFFIX_CAP:
                raise RuntimeError(f"suffix null exhausted for {NICKNAMES[i]}")
            copies = np.broadcast_to(packet[i, :n], (len(missing), n)).copy()
            copies[:, rows] = rng.permuted(copies[:, rows], axis=1)
            legal = np.all(copies[:, :-1] != copies[:, 1:], axis=1)
            outputs[missing[legal], i, :n] = copies[legal]
            missing = missing[~legal]
    return outputs, attempts


def rotate(bits, geometry, rng, draws):
    outputs = np.broadcast_to(bits, (draws, *bits.shape)).copy()
    shifts = np.empty((draws, len(NAMES)), dtype=int)
    for i, rows in enumerate(geometry.excess_rows):
        shifts[:, i] = rng.integers(len(rows), size=draws)
        sources = (np.arange(len(rows)) - shifts[:, i, None]) % len(rows)
        outputs[:, i, rows] = bits[i, rows[sources]]
    return outputs, shifts


def tails(observed, shuffled, geometry):
    held_opportunities = geometry.denominators[1][shuffled.lag]
    comparable = held_opportunities == geometry.denominators[1][observed.lag[0]]
    assert comparable.all(), "This protocol requires a common held-out denominator"
    raw_exceed = shuffled.held_score <= observed.held_score[0]
    raw = int(raw_exceed.sum())
    exceed = int((raw_exceed & shuffled.eligible).sum()) if observed.eligible[0] else len(raw_exceed)
    return {
        "exceedances": exceed, "p": (exceed + 1) / (len(raw_exceed) + 1),
        "raw_exceedances": raw, "raw_p": (raw + 1) / (len(raw_exceed) + 1),
        "train_pass": int(shuffled.train_ok.sum()), "full_pre_tail_pass": int(shuffled.eligible.sum()),
    }


def assess(packet, geometry, seed, full=False):
    bits = traces(packet[None])
    observed = Scores(bits, geometry)
    suffix_seed, rotation_seed = seed.spawn(2)
    suffixes, retries = suffix_permutations(packet, geometry, np.random.default_rng(suffix_seed),
                                         NULL_DRAWS)
    rotations, offsets = rotate(bits[0], geometry, np.random.default_rng(rotation_seed), NULL_DRAWS)
    shuffles = Scores(traces(suffixes), geometry)
    rolls = Scores(rotations, geometry)
    assert np.all(rolls.margins == observed.margins) and np.all(rolls.joints == observed.joints)
    result = observed.summary(geometry, full=full)
    result["nulls"] = {"suffix": tails(observed, shuffles, geometry),
                       "rotation": tails(observed, rolls, geometry)}
    result["screen_pass"] = result["pre_tail_pass"] and all(
        arm["exceedances"] <= 19 for arm in result["nulls"].values())
    result["suffix_max_attempts"] = int(retries.max())
    if full:
        result["nulls"]["suffix"]["draws"] = [
            dict(shuffles.summary(geometry, i), attempts=retries[i].tolist())
            for i in range(NULL_DRAWS)
        ]
        result["nulls"]["rotation"]["draws"] = [
            dict(rolls.summary(geometry, i), shifts=offsets[i].tolist())
            for i in range(NULL_DRAWS)
        ]
    return result


def dump(name, thing):
    (OUT / name).write_text(json.dumps(thing, indent=2, allow_nan=False) + "\n")


def main():
    started = perf_counter()
    geometry = Geometry(atlas_mask())
    packet = read_eye()
    check_packet(packet)
    result = assess(packet, geometry, np.random.SeedSequence(EYE_NULL_SEED), full=True)
    result["sha256"] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in (CSV, MESSAGES, ATLAS)}
    result["excess_rows_by_body"] = geometry.excess_n.tolist()
    result["opportunities_train_held"] = [(d // 2).tolist() for d in geometry.denominators]
    result["seconds"] = perf_counter() - started
    dump("eye.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "nulls"}))
    for arm, details in result["nulls"].items():
        print(arm, {key: value for key, value in details.items() if key != "draws"})


if __name__ == "__main__":
    main()
