"""Fixed wheel framing and prefix-XOR solver for W165."""

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W165"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SOURCES = tuple(("east" if name[0] == "E" else "west") + name[1] for name in NAMES)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TRAIN = 6
SIZE = 83


def charts():
    return {
        label: tuple(dict.fromkeys([ord(c) - ord("A") for c in head] + list(range(SIZE))))
        for label, head in (
            ("ascending", ""),
            ("KANTELE", "KANTELE"),
            ("HAUINSUURENLEUKALUUSTA", "HAUINSUURENLEUKALUUSTA"),
        )
    }


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def frame(raw):
    assert set(raw) == set(SOURCES)
    bodies = tuple(tuple(raw[name][1:]) for name in SOURCES)
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 for body in bodies)
    assert {glyph for body in bodies for glyph in body} == set(range(SIZE))
    assert all(len(body) - 1 == sum(a != b for a, b in zip(body, body[1:])) for body in bodies)
    return bodies


def read_csv():
    raw = {name: [] for name in SOURCES}
    with CSV.open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            row = raw[record["message"]]
            assert int(record["index"]) == len(row)
            value = int(record["value"])
            assert int(record["digits_base5"], 5) == value
            row.append(value)
    return frame(raw)


def unpack_ranks(cells, chart):
    position = {glyph: idx for idx, glyph in enumerate(chart)}
    k = len(chart) // 2
    traces = []
    for body in cells:
        trace = []
        for left, right in zip(body, body[1:]):
            delta = (position[right] - position[left] + k) % len(chart) - k
            assert delta != 0
            trace.append((abs(delta), int(delta < 0)))
        traces.append(tuple(trace))
    return tuple(traces)


def distances(traces):
    return tuple(tuple(distance for distance, _ in trace) for trace in traces)


def observed(traces, training, phase):
    known = {}
    for body, trace in enumerate(traces):
        if body < training or phase == "all":
            known.update({(body, j): sign for j, (_, sign) in enumerate(trace)})
        elif phase == "anchored":
            known[body, 0] = trace[0][1]
    return known


def count_variables(magnitudes, half, common):
    return 2 * half + (1 if common else len(magnitudes))


def masks(magnitudes, half, common):
    """Place orientations first, then toggles, then start bits."""
    equations = {}
    for body, values in enumerate(magnitudes):
        running = 1 << (2 * half + (0 if common else body))
        for jump, distance in enumerate(values):
            equations[body, jump] = running ^ (1 << (distance - 1))
            running ^= 1 << (half + distance - 1)
    return equations


class BinarySystem:
    """Highest-pivot basis carrying each reduced row's source-row indices."""

    def __init__(self, equations, known, variables):
        self.basis = {}
        self.locations = sorted(known)
        self.variables = variables
        self.contradiction = None
        self.inconsistent_rows = 0
        for index, location in enumerate(self.locations):
            bits, sign = equations[location], known[location]
            proof = 1 << index
            while bits:
                pivot = bits.bit_length() - 1
                if pivot not in self.basis:
                    self.basis[pivot] = bits, sign, proof
                    break
                row_bits, row_sign, row_proof = self.basis[pivot]
                bits ^= row_bits
                sign ^= row_sign
                proof ^= row_proof
            else:
                if sign:
                    self.inconsistent_rows += 1
                    if self.contradiction is None:
                        self.contradiction = [
                            source for i, source in enumerate(self.locations) if (proof >> i) & 1
                        ]

    @property
    def rank(self):
        return len(self.basis)

    @property
    def feasible(self):
        return self.contradiction is None

    @property
    def solutions(self):
        return (1 << (self.variables - self.rank)) if self.feasible else 0

    def forced_sign(self, bits):
        assert self.feasible
        sign = 0
        while bits:
            pivot = bits.bit_length() - 1
            if pivot not in self.basis:
                return None
            row_bits, row_sign, _ = self.basis[pivot]
            bits ^= row_bits
            sign ^= row_sign
        return sign

    def witness(self):
        assert self.feasible
        vector = 0
        for pivot, (bits, sign, _) in sorted(self.basis.items()):
            parity = bin(bits & vector).count("1") % 2
            vector |= (sign ^ parity) << pivot
        return vector

    def record(self):
        return {
            "rows": len(self.locations),
            "rank": self.rank,
            "solutions": self.solutions,
            "first_proof": self.contradiction,
        }


def replay_bits(traces, half, common, vector):
    for body, trace in enumerate(traces):
        direction = (vector >> (2 * half + (0 if common else body))) & 1
        for distance, sign in trace:
            assert ((vector >> (distance - 1)) & 1) ^ direction == sign
            direction ^= (vector >> (half + distance - 1)) & 1


def forecast(equations, known, system, training):
    forecasts = []
    if system.feasible:
        for location, bits in equations.items():
            body, jump = location
            if body >= training and location not in known:
                sign = system.forced_sign(bits)
                if sign is not None:
                    forecasts.append([body, jump, sign])
    return forecasts


def evaluate_phase(magnitudes, known, half, common):
    equations = masks(magnitudes, half, common)
    system = BinarySystem(equations, known, count_variables(magnitudes, half, common))
    if system.contradiction:
        lhs = rhs = 0
        for location in system.contradiction:
            lhs ^= equations[location]
            rhs ^= known[location]
        assert lhs == 0 and rhs == 1
    return system, equations
