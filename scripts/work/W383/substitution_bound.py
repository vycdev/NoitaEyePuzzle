"""Lower bounds from mismatching, disjoint half-row repeat patterns."""

from array import array
from collections import Counter, defaultdict
from time import perf_counter

from constraints import bitset_count, equality_masks, groups, number_of_ones, pair_constraints, signature
from model import ALPHABET, MODULUS, PREFIXES, RESULTS, chart_orders, from_rows
from physical_replay import replace_values, synthetic_wire, turn_forward
from trial import edition_halves, read_carriers, write_json


def half_rows(panel):
    return [(offset, signature(values)) for _, _, offset, values in groups(panel.cells[2:])]


def bitset_histogram(text_length, payload_length, blocks, masks):
    total = max(0, text_length - payload_length + 1)
    all_starts = (1 << total) - 1
    counts = [all_starts]
    for offset, pattern in blocks:
        good = bitset_count(text_length, payload_length, masks, pair_constraints([(0, 0, offset, pattern)]))
        bad = all_starts ^ good
        following = [0] * (len(counts) + 1)
        for failures, state in enumerate(counts):
            following[failures] |= state & good
            following[failures + 1] |= state & bad
        counts = following
    return [number_of_ones(state) for state in counts]


def index_source(text, patterns):
    requested = defaultdict(set)
    for pattern in patterns:
        requested[len(pattern)].add(pattern)
    locators = {pattern: array("I") for pattern in patterns}
    for size, desired in sorted(requested.items()):
        by_first_repeat = defaultdict(set)
        for pattern in desired:
            first = next((i for i, value in enumerate(pattern) if i != value), size)
            by_first_repeat[first].add(pattern)
        for start in range(len(text) - size + 1):
            block = text[start:start + size]
            visited = set()
            first = size
            for i, char in enumerate(block):
                if char in visited:
                    first = i
                    break
                visited.add(char)
            if first in by_first_repeat:
                pattern = signature(block)
                if pattern in by_first_repeat[first]:
                    locators[pattern].append(start)
    return locators


def indexed_histogram(text_length, payload_length, blocks, locators):
    total = max(0, text_length - payload_length + 1)
    hits = bytearray(total)
    for offset, pattern in blocks:
        for anchor in locators[pattern]:
            start = anchor - offset
            if 0 <= start < total:
                hits[start] += 1
    counted = Counter(len(blocks) - value for value in hits)
    return [counted[failures] for failures in range(len(blocks) + 1)]


def histograms(text, panels):
    shape = {name: half_rows(panel) for name, panel in panels.items()}
    patterns = {pattern for blocks in shape.values() for _, pattern in blocks}
    masks = equality_masks(text, range(1, max(map(len, patterns))))
    locators = index_source(text, patterns)
    checked = {}
    for name, blocks in shape.items():
        length = len(panels[name].cells) - 2
        first = bitset_histogram(len(text), length, blocks, masks)
        second = indexed_histogram(len(text), length, blocks, locators)
        if first != second or sum(first) != max(0, len(text) - length + 1):
            raise AssertionError(f"{name}: mismatching source substitution histogram")
        checked[name] = first
    return checked


def controls():
    text = "ABACDEDF"
    wire = synthetic_wire((2, 8))
    values, rows = turn_forward(wire, text, chart_orders(PREFIXES),
                                list(range(MODULUS)), ALPHABET)
    panel = from_rows(rows)
    renamed_wire = replace_values(wire, values[:2] + [(n + 11) % MODULUS for n in values[2:]])
    renamed = from_rows(renamed_wire.rows)
    tests = []
    for name, candidate, bound in (
        ("exact", text, 0),
        ("two-changes-in-one-half", "XYACDEDF", 1),
        ("two-changes-in-two-halves", "XBACYEDF", 2),
    ):
        results = histograms(candidate, {"ciphertext": panel, "renamed": renamed})
        if results["ciphertext"] != results["renamed"] or results["ciphertext"][bound] != 1:
            raise AssertionError(f"Bad substitution bound: {name}")
        tests.append({"control": name, "lower_bound": bound})
    return tests


def main():
    start = perf_counter()
    fixtures = controls()
    panels, _, _ = read_carriers()
    output = {}
    for language in ("EN", "FI"):
        _, spaced = edition_halves(language)
        letters = "".join(c for c in spaced if c in ALPHABET[:29])
        for normalized, text in (("spaced", spaced), ("letters", letters)):
            census = histograms(text, panels)
            modes = {}
            for name, counts in census.items():
                modes[name] = {
                    "histogram": counts, "min_incompatible_halves": next(i for i, n in enumerate(counts) if n),
                    "at_most": {k: sum(counts[:k + 1]) for k in (0, 1, 2, 5)},
                }
            output[f"{language}-{normalized}"] = modes
            print(language, normalized,
                  [row["min_incompatible_halves"] for row in modes.values()], flush=True)
    write_json(RESULTS / "substitution_bound.json",
               {"fixture_controls": fixtures, "census": output, "wall_seconds": perf_counter() - start})


if __name__ == "__main__":
    main()
