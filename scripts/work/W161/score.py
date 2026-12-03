"""Exhaust the registered source menu without opening the edit manifest."""

import time
from collections import Counter

from design import (BOUNDARY, OBSERVED, RESULTS, STAGES, WORK, candidates, load,
                    record, save, script_count, tagged, utc)
from source_certificates import fit


def chart_prefix(entries):
    """Keep provenance for both directions of the known chart."""
    forward, reverse = {}, {}
    for kind, glyph, coordinate in entries:
        old = forward.get(kind)
        if old is not None and old[0] != glyph:
            return None, [old[1], coordinate]
        old = reverse.get(glyph)
        if old is not None and old[0] != kind:
            return None, [old[1], coordinate]
        forward.setdefault(kind, (glyph, coordinate))
        reverse.setdefault(glyph, (kind, coordinate))
    return (forward, reverse), None


def compare(kinds, glyphs, seed, start):
    """Return one pair of physical coordinates if the partial chart fails."""
    maps, conflict = seed
    if conflict:
        return conflict
    forward, reverse = maps
    local_forward, local_reverse = {}, {}
    for i, (kind, glyph) in enumerate(zip(kinds, glyphs), start):
        fixed = forward.get(kind)
        if fixed is None:
            fixed = local_forward.setdefault(kind, (glyph, ["B", i]))
        if fixed[0] != glyph:
            return [fixed[1], ["B", i]]
        fixed = reverse.get(glyph)
        if fixed is None:
            fixed = local_reverse.setdefault(glyph, (kind, ["B", i]))
        if fixed[0] != kind:
            return [fixed[1], ["B", i]]
    return None


def assess(text, alphabet, a, b, c, boundary=BOUNDARY, sites=(0, 1, 2, 3),
           levels=(0, BOUNDARY, BOUNDARY + OBSERVED, BOUNDARY + 24)):
    intact_kinds = tagged(text)
    _, problem = fit(intact_kinds[:len(a)], a)
    assert problem is None and 2 <= boundary < len(text)
    base = [(kind, glyph, ["B", i])
            for i, (kind, glyph) in enumerate(zip(intact_kinds[:boundary], b))]
    clean = [(kind, glyph, ["C", i]) for i, (kind, glyph) in enumerate(zip(intact_kinds, c))]
    charts = [chart_prefix(base + clean[:limit]) for limit in levels]
    menu = candidates(text, alphabet, boundary, sites)
    survivors = {stage: [] for stage in STAGES}
    rejected = {key: Counter() for key in ("double", *STAGES)}
    witness = {key: {} for key in rejected}
    for variant, kind in menu.items():
        # Two preceding letters supply the exact W099 tag history at the seam.
        suffix = tagged(variant[boundary - 2:])[2:]
        previous = intact_kinds[boundary - 1]
        double = next((i for i, (x, y) in enumerate(zip((previous,) + suffix, suffix), boundary)
                       if x == y), None)
        if double is not None:
            rejected["double"][kind] += 1
            witness["double"].setdefault(kind, [variant, [["B", double - 1], ["B", double]]])
            continue
        assert len(suffix) >= len(b) - boundary
        for stage, chart in zip(STAGES, charts):
            conflict = compare(suffix, b[boundary:], chart, boundary)
            if conflict:
                rejected[stage][kind] += 1
                witness[stage].setdefault(kind, [variant, conflict])
                break
            survivors[stage].append([kind, variant])
    assert len(menu) == sum(map(sum, (counter.values() for counter in rejected.values()))) + len(survivors["C24"])
    calls = {}
    for stage, rows in survivors.items():
        types = Counter(kind for kind, _ in rows)
        calls[stage] = {"call": next(iter(types)) if len(types) == 1 else None,
                        "counts": types, "survivors": rows}
    return {"script_menu": script_count(alphabet, sites), "distinct_sources": len(menu),
            "calls": calls, "first_exclusion": rejected, "certificate_examples": witness}


def main():
    utc_begin, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    packet_path = WORK / "packets.json"
    assert inputs["packets"] == record(packet_path)
    packets = load(packet_path)
    predictions = {
        ident: assess(row["intact"], row["alphabet"], *row["observed"])
        for ident, row in packets.items()
    }
    seal = {
        "packets": record(packet_path),
        "predictions": save(WORK / "calls.json", predictions, compact=True),
        "script_menu_total": sum(row["script_menu"] for row in predictions.values()),
        "distinct_source_total": sum(row["distinct_sources"] for row in predictions.values()),
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "seal.json", seal)
    print({"cases": len(packets), **seal})


if __name__ == "__main__":
    main()
