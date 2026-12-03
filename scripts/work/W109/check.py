"""Score charted attributions from disclosed rows, without access to the evaluator."""

from collections import Counter
import sys
from time import perf_counter

from common import DISCLOSED, GENERATED, ORDER, RESULTS, ROOT, digest, read_json, write_json

sys.path.insert(0, str(ROOT / "scripts"))
from work.W076.qualify import scan_square_packet
from work.W077.screen import difference_audit


def transitions(glyphs, labels):
    return list(zip(glyphs, labels, glyphs[1:]))


def field_rows(rows, chart):
    return [(chart[x], b, chart[y]) for x, b, y in rows]


def latin_columns(rows):
    projections = [{}, {}, {}]
    counts = [set(), set(), set()]
    first = [None, None, None]
    columns = {}
    for i, (x, b, y) in enumerate(rows):
        for j, (key, value) in enumerate((((x, b), y), ((x, y), b), ((b, y), x))):
            previous, index = projections[j].setdefault(key, (value, i))
            if previous != value:
                counts[j].add(key)
                if first[j] is None:
                    first[j] = (index, i)
        columns.setdefault(b, {}).setdefault(x, y)
    report = {"conflict_keys": [len(keys) for keys in counts], "first": first}
    return (None if any(counts) else columns), report


def coverage(rows):
    frequencies = Counter(b for _, b, _ in rows)
    return {
        "letters": len(frequencies),
        "letter_counts_desc": sorted(frequencies.values(), reverse=True),
        "states": len({x for x, _, _ in rows}),
        "outputs": len({y for _, _, y in rows}),
        "literal_self_loops": sum(x == y for x, _, y in rows),
        "distinct_cells": len({(x, b) for x, b, _ in rows}),
        "distinct_differences": len({(b - x) % ORDER for x, b, _ in rows}),
    }


def evaluate_candidate(rows, chart):
    ranked = field_rows(rows, chart)
    _, differences = difference_audit(ranked, ORDER)
    columns, latin = latin_columns(rows)
    passes = not any(item["count"] for item in differences.values())
    assert not passes or columns is not None
    return {
        "pass": passes, "differences": differences, "latin": latin,
        "commutator": scan_square_packet(columns) if columns is not None else None,
        "support": coverage(ranked),
    }


def score(packets):
    scored = {}
    for packet_id, packet in packets["packets"].items():
        glyphs, chart = packet["glyphs"], packet["chart"]
        assert len(glyphs) == DISCLOSED + 1 and sorted(chart) == list(range(ORDER))
        assert all(0 <= glyph < ORDER for glyph in glyphs)
        candidates = {}
        for candidate, labels in packet["candidates"].items():
            assert len(labels) == DISCLOSED and all(0 <= letter < ORDER for letter in labels)
            candidates[candidate] = evaluate_candidate(transitions(glyphs, labels), chart)
        ranking = [
            [candidate for candidate in sorted(candidates) if candidates[candidate]["pass"] == passes]
            for passes in (True, False)
        ]
        scored[packet_id] = {"candidates": candidates, "ranking": ranking}
    return scored


if __name__ == "__main__":
    start = perf_counter()
    packets = read_json(GENERATED / "main_packets.json")
    results = score(packets)
    sealed = {"input_sha256": digest(packets), "packets": results}
    write_json(RESULTS / "main_sealed.json", sealed)
    print(f"sealed rankings canonical SHA-256 {digest(sealed)}")
    print(f"{len(results)} rankings sealed in {perf_counter() - start:.3f} seconds")
