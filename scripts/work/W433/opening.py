"""Recheck chart and palette exclusions after removing the shared opening."""

import json
from time import perf_counter, process_time

from digit_charts import charts, decide, independent_support, mapped_support, sparse_support
import model
from palette import literal_minimum, minimum_union
from panels import close_proof, first_failure, independent_failure
import replay
from run import CARRIERS, PANELS, P, PREFIX, RESULTS, WIDTHS, carrier_rows, corpus, save, utc


PINNED_DIFFERENCES = (65, 7, 28, 10)
IDENTITY = tuple(range(P))


def selected_rows(packet, trim):
    counts = replay.counted_support(packet, trim, P)
    return [set(counts[d]) for d in PINNED_DIFFERENCES if d in counts]


def passes(packet, trim, width):
    rows = selected_rows(packet, trim)
    if not rows:
        return True
    acceptable = sparse_support(rows, P, width)
    assert acceptable == independent_support(rows, P, width)
    return acceptable


def first_crop(packet, width):
    lo, hi = 0, min(map(len, packet)) - 1
    if not passes(packet, hi, width):
        return {"first_passing_crop": None, "supported_through": hi}
    while lo < hi:
        mid = (lo + hi) // 2
        if passes(packet, mid, width):
            hi = mid
        else:
            lo = mid + 1
    minima = {}
    for trim in (hi - 1, hi):
        if trim < 0:
            continue
        selected = selected_rows(packet, trim)
        exact_size = minimum_union(selected, P)[0] if selected else 0
        assert exact_size == (literal_minimum(selected, P) if selected else 0)
        assert (exact_size <= width) == (trim == hi)
        minima[trim] = exact_size
    return {"first_passing_crop": hi, "boundary_union_minima": minima}


def supplied_controls():
    plants = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    checks = 0
    for case in plants:
        if case["replicate"] != 1:
            continue
        packet, width = case["packet"], case["width"]
        assert decide(mapped_support(packet, IDENTITY, PREFIX), width)["passing"]
        assert passes(packet, PREFIX, width)
        for body in packet:
            assert first_failure(body, PREFIX, 1, width) is None
            assert independent_failure(body, PREFIX, 1, width) is None
            checks += 1
    return checks


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    checks = supplied_controls()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    digits = {tri["value"]: tri["digits"] for panel in physical for tri in panel[1:]}
    distinct, classes = charts(digits)

    digit_cells = []
    for variants in classes.values():
        if process_time() - cpu > 900:
            break
        place, orientation, chart = variants[0]
        cell = decide(mapped_support(packet, chart, PREFIX), 29)
        digit_cells.append({"place": place, "orientation": orientation, "decision": cell})
    by_width = {}
    for width in WIDTHS:
        cells = []
        for panel, body in enumerate(packet):
            sampled = {}
            for stride in range(1, P):
                event = first_failure(body, PREFIX, stride, width)
                assert event == independent_failure(body, PREFIX, stride, width)
                sampled[stride] = event
            passing = [a for a, first in sampled.items() if first is None]
            record = {"panel": PANELS[panel], "passing": passing}
            if not passing:
                a = max(sampled, key=lambda a: sampled[a][0])
                record["last_chart"] = a
                record["suffix_cells"] = sampled[a][0] + 1 - PREFIX
                record["physical_proof"] = close_proof(
                    panel, body, physical, PREFIX, a, width, sampled[a])
            cells.append(record)
        by_width[width] = cells
    exact = {}
    for width in WIDTHS:
        exact[width] = first_crop(packet, width)
    support = selected_rows(packet, PREFIX)
    at_prefix, _ = minimum_union(support, P)
    assert at_prefix == literal_minimum(support, P)
    save("opening.json", {"trim": PREFIX, "controls": checks, "distinct_digit_charts": distinct,
                          "digit_classes": len(classes), "tested_digit_classes": digit_cells,
                          "independent_panels": by_width, "pinned_differences": PINNED_DIFFERENCES,
                          "fixed_support_union_minimum": at_prefix, "first_crop_boundaries": exact,
                          "start": start, "end": utc(), "seconds": perf_counter() - wall,
                          "cpu_seconds": process_time() - cpu})
    print("crop", PREFIX, "full pooled selected union", at_prefix, "digit survivors",
          sum(row["decision"]["passing"] for row in digit_cells), "/", len(digit_cells))
    for k, scopes in by_width.items():
        print(k, [(row["panel"], len(row["passing"]), row.get("suffix_cells")) for row in scopes])
    print("pinned width boundaries", exact)


if __name__ == "__main__":
    main()
