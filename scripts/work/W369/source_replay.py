"""Regenerate both parent cohorts with an independent Python random engine."""

from itertools import chain
import json
from pathlib import Path
import struct
import sys

from primary_report import read_table


MASK = (1 << 64) - 1
LOW = (1 << 31) - 1
HIGH = MASK ^ LOW
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
BLOCK = sum(LENGTHS)
PREFIX = (66, *(item for i in range(12) for item in (i, i + 41)))
RANKS = frozenset(range(83))


def mix(key):
    key = (key + 0x9E3779B97F4A7C15) & MASK
    key = ((key ^ (key >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    key = ((key ^ (key >> 27)) * 0x94D049BB133111EB) & MASK
    return key ^ (key >> 31)


class MT64:
    """Reference state transition and tempering for mt19937_64."""

    def __init__(self, value):
        self.state = [value]
        for j in range(1, 312):
            previous = self.state[-1]
            self.state.append((6364136223846793005 * (previous ^ (previous >> 62)) + j) & MASK)
        self.index = 312

    def draw(self):
        if self.index == 312:
            for j in range(312):
                x = (self.state[j] & HIGH) | (self.state[(j + 1) % 312] & LOW)
                shifted = (x >> 1) ^ (0xB5026F5AA96619E9 if x & 1 else 0)
                self.state[j] = self.state[(j + 156) % 312] ^ shifted
            self.index = 0
        y = self.state[self.index]
        self.index += 1
        y ^= (y >> 29) & 0x5555555555555555
        y ^= (y << 17) & 0x71D67FFFEDA60000
        y ^= (y << 37) & 0xFFF7EEE000000000
        return y ^ (y >> 43)

    def choose(self, n):
        cutoff = (1 << 64) % n
        while True:
            sample = self.draw()
            if sample >= cutoff:
                return sample % n


ALL_LEGAL = [tuple(g for g in range(83) if g != previous) for previous in range(83)]
LOWER_LEGAL = [tuple(g for g in range(41) if g != previous) for previous in range(83)]
UPPER_LEGAL = [tuple(g for g in range(41, 83) if g != previous) for previous in range(83)]


def synthesize(master, arm, phase, index):
    serial = struct.pack(">IBBH", master, arm, phase, index)
    rng = MT64(mix(int.from_bytes(serial, "big")))
    components = (2, 20, 11)
    for attempt in range(1, 1025):
        rate = rng.choose(2) if arm == 0 else (2 if arm == 1 else -1)
        panels = []
        for length in LENGTHS:
            panel = list(PREFIX)
            if rate < 0:
                while len(panel) < length:
                    panel.append(ALL_LEGAL[panel[-1]][rng.choose(82)])
            else:
                state = rng.choose(2)
                for j in range(length - len(PREFIX)):
                    if j and rng.choose(200) < components[rate]:
                        state = 1 - state
                    given = panel[-1]
                    lowest = LOWER_LEGAL[given]
                    highest = UPPER_LEGAL[given]
                    lower_mass = (3 if state == 0 else 1) * len(lowest)
                    upper_mass = (1 if state == 0 else 3) * len(highest)
                    group = lowest if rng.choose(lower_mass + upper_mass) < lower_mass else highest
                    panel.append(group[rng.choose(len(group))])
            panels.append(panel)
        if set(chain.from_iterable(panel[1:] for panel in panels)) == RANKS:
            return bytes(chain.from_iterable(panels)), rate, attempt
    raise AssertionError("independent source replay reached its coverage cap")


def replay(table, binary, master, stride):
    rows = read_table(table)
    total_rejections = 0
    with open(binary, "rb") as stream:
        for i, record in enumerate(rows):
            stream.seek(i * BLOCK * stride)
            actual = stream.read(BLOCK)
            generated, rate, count = synthesize(master, *(int(record[k]) for k in ("arm", "phase", "index")))
            assert actual == generated
            assert rate == int(record["component"])
            assert count == int(record["attempts"])
            total_rejections += count - 1
    assert Path(binary).stat().st_size == BLOCK * len(rows) * stride
    return {"parent_packets": len(rows), "bytes": len(rows) * BLOCK, "rejected_proposals": total_rejections}


def main():
    primary, primary_binary, equal, equal_binary, destination = sys.argv[1:]
    known_engine = MT64(5489)
    assert known_engine.draw() == 14514284786278117030
    result = {
        "primary": replay(primary, primary_binary, 369120503, 200),
        "equal_size": replay(equal, equal_binary, 369120511, 1),
    }
    Path(destination).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
