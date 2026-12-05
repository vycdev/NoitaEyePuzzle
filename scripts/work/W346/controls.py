"""Eye corpus cross-checks, matched Euler trails, and exact support counts."""

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles
from lag4_isomorph_precision import EulerSampler

PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CUT = 24
ATLAS_TABLE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
ATLAS_JSON = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"


def load_corpus():
    derived = ROOT / "data/derived"
    messages = json.loads((derived / "messages.json").read_text())["messages"]
    tables = defaultdict(list)
    with (derived / "trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            tables[row["message"]].append(row)
    assert tuple(NAMES) == tuple("east" + p[1] if p[0] == "E" else "west" + p[1] for p in PANELS)
    result = []
    for name in NAMES:
        message = messages[name]
        values = tuple(message["values"])
        assert values[1] == 66 and len(values) == len(tables[name])
        physical = triangles(message["rows"])
        assert len(physical) == len(values)
        for i, (row, glyph) in enumerate(zip(tables[name], physical)):
            digits = row["digits_base5"]
            v = sum(int(digit) * 5 ** (2 - j) for j, digit in enumerate(digits))
            assert len(digits) == 3 and glyph["digits"] == list(map(int, digits))
            assert i == int(row["index"]) == glyph["index"]
            assert v == int(row["value"]) == glyph["value"] == values[i]
        assert no_doubles(values)
        result.append(values[1:])
    assert sum(map(len, result)) == 1027
    assert len(set().union(*map(set, result))) == 83
    return tuple(result)


def load_atlas():
    rows = json.loads(ATLAS_JSON.read_text())["rows"]
    data = {row["id"]: tuple((PANELS.index(panel), lo, hi)
                            for panel, (lo, hi) in zip(row["bodies"], row["coordinates"]))
            for row in rows}
    table = re.findall(r"(?m)^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|",
                       ATLAS_TABLE.read_text())
    replay = {pid: ((PANELS.index(a), int(lo), int(hi)), (PANELS.index(b), int(lb), int(hb)))
              for pid, a, lo, hi, b, lb, hb in table}
    assert len(rows) == len(table) == len(data) == 18 and data == replay
    return data, replay


def protected_positions(bodies, atlas):
    masks = [set(range(CUT)) for _ in bodies]
    for pair in atlas.values():
        for panel, lo, hi in pair:
            assert 0 <= lo < hi <= len(bodies[panel])
            masks[panel].update(range(lo, hi))
    return masks


def free_intervals(length, protected):
    boundaries = [-1, *sorted(protected), length]
    return [(lo + 1, hi) for lo, hi in zip(boundaries, boundaries[1:]) if hi > lo + 1]


def bigrams(word):
    return Counter(zip(word, word[1:]))


def no_doubles(word):
    return all(a != b for a, b in zip(word, word[1:]))


def equality_kernel(word):
    return tuple(a == b for i, a in enumerate(word) for b in word[:i])


def determinant(matrix):
    """Integer Bareiss elimination, pivoting only when necessary."""
    if not matrix:
        return 1
    previous_pivot = sign = 1
    for i in range(len(matrix) - 1):
        if matrix[i][i] == 0:
            j = next((j for j in range(i + 1, len(matrix)) if matrix[j][i]), None)
            if j is None:
                return 0
            matrix[i], matrix[j] = matrix[j], matrix[i]
            sign *= -1
        for row in matrix[i + 1:]:
            for j in range(i + 1, len(matrix)):
                numerator = row[j] * matrix[i][i] - row[i] * matrix[i][j]
                row[j], remainder = divmod(numerator, previous_pivot)
                assert remainder == 0
            row[i] = 0
        previous_pivot = matrix[i][i]
    return sign * matrix[-1][-1]


def trail_support(word):
    """Count visible endpoint-fixed Euler trails, including the input sequence."""
    root = word[-1]
    other = sorted(set(word) - {root})
    degrees = Counter(word[:-1])
    edges = bigrams(word)
    laplacian = [[degrees[u] * (u == v) - edges[u, v] for v in other] for u in other]
    labelled = determinant(laplacian) * math.factorial(degrees[root])
    labelled *= math.prod(math.factorial(degrees[v] - 1) for v in other)
    multiplicity = math.prod(math.factorial(edge_count) for edge_count in edges.values())
    quotient, remainder = divmod(labelled, multiplicity)
    assert quotient >= 1 and remainder == 0
    return quotient


def finite_trail_checks():
    counts = []
    for length in range(1, 8):
        by_signature = defaultdict(list)
        for word in product(range(3), repeat=length):
            if no_doubles(word):
                by_signature[(word[0], word[-1], tuple(sorted(bigrams(word).items())))].append(word)
        for words in by_signature.values():
            assert trail_support(words[0]) == len(words)
        counts.append([sum(map(len, by_signature.values())), len(by_signature)])
    return counts


class EulerReference:
    def __init__(self, bodies, masks, support=False):
        self.bodies = bodies
        self.intervals = [free_intervals(len(body), protected) for body, protected in zip(bodies, masks)]
        self.inventory = []
        self.samplers = []
        for body, spans, protected in zip(bodies, self.intervals, masks):
            inventory = []
            samplers = []
            for lo, hi in spans:
                sequence = body[lo:hi]
                count = trail_support(sequence) if support else None
                inventory.append({"start": lo, "end": hi, "distinct_trails": count})
                if hi - lo >= 3 and count != 1:
                    samplers.append((lo, hi, EulerSampler(sequence)))
            self.inventory.append({"protected": len(protected), "intervals": inventory})
            self.samplers.append(samplers)

    def draw(self, rng):
        packet = []
        for body, samplers in zip(self.bodies, self.samplers):
            mutated = list(body)
            for lo, hi, sampler in samplers:
                mutated[lo:hi] = sampler.draw(rng, verify=False)
            packet.append(tuple(mutated))
        return tuple(packet)


class ProtectionReplay:
    """Generate constraints from coordinate lists, separate from interval construction."""

    def __init__(self, bodies, independently_parsed_atlas):
        coords = [set(range(CUT)) for _ in bodies]
        for legs in independently_parsed_atlas.values():
            for panel, start, stop in legs:
                coords[panel].update(range(start, stop))
        self.fixed = []
        self.subpaths = []
        self.counts = []
        for row, protected in zip(bodies, coords):
            fixed = set(protected)
            subpaths = []
            for i in range(len(row)):
                if i not in protected and (i == 0 or i - 1 in protected):
                    j = i
                    while j + 1 < len(row) and j + 1 not in protected:
                        j += 1
                    fixed.update((i, j))
                    subpaths.append((i, j + 1, bigrams(row[i:j + 1])))
            self.fixed.append({i: row[i] for i in fixed})
            self.subpaths.append(subpaths)
            self.counts.append((len(row), Counter(row), bigrams(row)))

    def verify(self, packet):
        assert len(packet) == len(self.fixed)
        checks = 0
        for row, fixed, subpaths, expected in zip(packet, self.fixed, self.subpaths, self.counts):
            assert all(row[i] == label for i, label in fixed.items())
            assert all(bigrams(row[lo:hi]) == edges for lo, hi, edges in subpaths)
            assert (len(row), Counter(row), bigrams(row)) == expected and no_doubles(row)
            checks += len(fixed)
        return checks
