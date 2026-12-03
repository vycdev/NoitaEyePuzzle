"""Count adjacent Eye squares and check the private-hold lag-two implication."""

import hashlib
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet  # noqa: E402

ARM_LENGTHS = range(3, 9)
KINDS = ("double", "literal", "multiset", "reordered", "ABAB")
RECEIPT = ROOT / "results/work/W010/square_screen.json"


def scan(values):
    hits = {kind: [] for kind in KINDS}
    for start in range(len(values)):
        if start + 1 < len(values) and values[start] == values[start + 1]:
            hits["double"].append((start, 1))
        quartet = values[start:start + 4]
        if len(quartet) == 4 and quartet[0] != quartet[1] and quartet[:2] == quartet[2:]:
            hits["ABAB"].append((start, 2))
        for half in range(2, (len(values) - start) // 2 + 1):
            middle = start + half
            left = values[start:middle]
            right = values[middle:middle + half]
            equal = left == right
            if equal:
                hits["literal"].append((start, half))
            if half in ARM_LENGTHS and sorted(left) == sorted(right):
                hits["multiset"].append((start, half))
                if not equal:
                    hits["reordered"].append((start, half))
    return hits


def replay(values):
    hits = {kind: [] for kind in KINDS}
    for lag in range(1, len(values) // 2 + 1):
        run = 0
        for index, (left, right) in enumerate(zip(values, values[lag:])):
            run = run + 1 if left == right else 0
            if run >= lag:
                start = index + 1 - lag
                kind = "double" if lag == 1 else "literal"
                hits[kind].append((start, lag))
                if lag == 2 and values[start] != values[start + 1]:
                    hits["ABAB"].append((start, lag))

    literal = set(hits["literal"])
    for half in ARM_LENGTHS:
        for middle in range(half, len(values) - half + 1):
            if Counter(values[middle - half:middle]) == Counter(values[middle:middle + half]):
                location = (middle - half, half)
                hits["multiset"].append(location)
                if location not in literal:
                    hits["reordered"].append(location)
    return {kind: sorted(locations) for kind, locations in hits.items()}


def check_scanners():
    words = 0
    no_double_words = 0
    abab_words = 0
    for length in range(9):
        for word in product(range(3), repeat=length):
            hits = scan(word)
            assert hits == replay(word), word
            words += 1
            if not hits["double"]:
                no_double_words += 1
                abab_words += bool(hits["ABAB"])

    distinct_eight = tuple(range(8))
    fixtures = (
        ("distinct_ABAB", (7, 8, 7, 8), {"literal": [(0, 2)], "ABAB": [(0, 2)]}),
        ("different_order", (0, 1, 2, 1, 0, 2), {"multiset": [(0, 3)], "reordered": [(0, 3)]}),
        ("same_set_only", (0, 1, 0, 1, 0, 1), {
            "literal": [(0, 2), (1, 2), (2, 2)], "ABAB": [(0, 2), (1, 2), (2, 2)],
        }),
        ("split_panel_first", (7, 8), {}),
        ("split_panel_second", (7, 8), {}),
        ("last_cell_h8", (8,) + distinct_eight * 2, {"literal": [(1, 8)], "multiset": [(1, 8)]}),
    )
    for name, word, expected in fixtures:
        full_expected = {kind: expected.get(kind, []) for kind in KINDS}
        assert scan(word) == replay(word) == full_expected, name
    return {
        "arbitrary_words": words,
        "arbitrary_no_double_words": no_double_words,
        "arbitrary_no_double_words_with_ABAB": abab_words,
        "fixtures": [name for name, _, _ in fixtures],
    }


def physical_outputs(size, readers, holders, source):
    deck = list(range(size + len(set(holders))))
    outputs = []
    for letter in source:
        site, hold = readers[letter], holders[letter]
        outputs.append(deck[site])
        deck[site], deck[hold] = deck[hold], deck[site]
        deck[:size] = deck[size - 1:size] + deck[:size - 1]
    return tuple(outputs)


def traced_outputs(size, readers, holders, source):
    # Undo earlier moves at each queried site to locate its initial card.
    paths = [(readers[letter], holders[letter]) for letter in source]
    outputs = []
    for index, (position, _) in enumerate(paths):
        for reader, hold in reversed(paths[:index]):
            if position < size:
                position = (position - 1) % size
            if position == reader:
                position = hold
            elif position == hold:
                position = reader
        outputs.append(position)
    return tuple(outputs)


def check_rings():
    totals = Counter()
    grid = []
    first_shared = None
    first_private_aba = None
    for size in range(2, 6):
        for letters in range(1, 4):
            counts = dict(cases=0, private_ABA=0, private_ABAB=0, shared_ABAB=0)
            private = tuple(range(size, size + letters))
            shared = (size,) * letters
            for readers in product(range(size), repeat=letters):
                for source in product(range(letters), repeat=4):
                    counts["cases"] += 1
                    output = physical_outputs(size, readers, private, source)
                    assert output == traced_outputs(size, readers, private, source)
                    assert all(a != b for a, b in zip(output, output[1:]))
                    for start in range(2):
                        if output[start] == output[start + 2]:
                            x, y, z = source[start:start + 3]
                            assert x == y and readers[z] == (readers[x] + 1) % size
                            counts["private_ABA"] += 1
                            if first_private_aba is None:
                                first_private_aba = dict(
                                    ring_slots=size, readers=readers, source=source,
                                    output=output, start=start,
                                )
                    counts["private_ABAB"] += output[:2] == output[2:]

                    control = physical_outputs(size, readers, shared, source)
                    assert control == traced_outputs(size, readers, shared, source)
                    if control[:2] == control[2:] and control[0] != control[1]:
                        counts["shared_ABAB"] += 1
                        if first_shared is None:
                            first_shared = dict(ring_slots=size, readers=readers, source=source, output=control)
            grid.append(dict(ring_slots=size, letters=letters, **counts))
            totals.update(counts)

    one_site = physical_outputs(1, (0,), (1,), (0, 0, 0, 0))
    assert one_site == traced_outputs(1, (0,), (1,), (0, 0, 0, 0)) == (0, 1, 0, 1)
    assert totals["private_ABA"] > 0 and totals["private_ABAB"] == 0 and totals["shared_ABAB"] > 0
    return dict(grid=grid, totals=dict(totals), first_shared_ABAB=first_shared,
                first_private_ABA=first_private_aba, one_site_private_output=one_site)


def first_witness(values, locations):
    if not locations:
        return None
    start, half = locations[0]
    return {
        "body_start": start,
        "raw_start": start + 1,
        "half_length": half,
        "left": values[start:start + half],
        "right": values[start + half:start + 2 * half],
    }


def eye_census():
    sheet = published_sheet()
    companion = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert set(sheet) == set(companion) == set(ORDER)
    panel_rows = {}
    totals = {kind: Counter() for kind in KINDS}
    first = {}
    menu = Counter()
    for name in ORDER:
        raw = sheet[name]
        assert raw == companion[name]["values"]
        body = raw[1:]
        assert body[0] == 66
        panel = name[0].upper() + name[-1]
        hits = scan(body)
        assert hits == replay(companion[name]["values"][1:]), panel
        length = len(body)
        comparisons = {
            "double": length - 1,
            "literal": sum(length - 2 * half + 1 for half in range(2, length // 2 + 1)),
            "multiset": sum(length - 2 * half + 1 for half in ARM_LENGTHS),
            "ABAB": length - 3,
        }
        menu.update(comparisons)
        panel_rows[panel] = {"body_length": length, "comparisons": comparisons, "hits": {}}
        for kind, locations in hits.items():
            by_half = Counter(half for _, half in locations)
            totals[kind].update(by_half)
            witness = first_witness(body, locations)
            panel_rows[panel]["hits"][kind] = dict(
                count=len(locations), by_half_length=dict(sorted(by_half.items())),
                smallest_half_length=min(by_half, default=None), first_witness=witness,
            )
            if witness is not None:
                first.setdefault(kind, dict(panel=panel, **witness))
    return {
        "inputs_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        "panels": panel_rows,
        "comparisons": dict(menu),
        "hits": {
            kind: dict(count=sum(counter.values()), by_half_length=dict(sorted(counter.items())),
                       smallest_half_length=min(counter, default=None), first_witness=first.get(kind))
            for kind, counter in totals.items()
        },
    }


def main():
    start = perf_counter()
    scanners = check_scanners()
    rings = check_rings()
    after_controls = perf_counter()
    eye = eye_census()
    seconds = dict(controls=after_controls - start, eye=perf_counter() - after_controls)
    receipt = dict(scanner_controls=scanners, ring_controls=rings, eye=eye, seconds=seconds)
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"seconds": seconds, "comparisons": eye["comparisons"], "hits": eye["hits"],
                      "ring_totals": rings["totals"], "scanner_controls": scanners}, indent=2))


if __name__ == "__main__":
    main()
