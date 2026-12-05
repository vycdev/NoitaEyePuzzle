"""Find the best replayed boundary repair within two chart changes."""

from collections import defaultdict
from itertools import combinations, product

from common import ANCHOR, LABELS, RESULTS, cpu, load, prefix_check, reference, replay, save, sha, tapes
from fixed_chart import history
from frontier import direct


def variants(chart):
    movable = [g for g in LABELS if g != ANCHOR]
    yield ()
    for distance in (1, 2):
        for changed in combinations(movable, distance):
            alternatives = [tuple(c for c in range(3) if c != chart[g]) for g in changed]
            for colors in product(*alternatives):
                yield tuple(zip(changed, colors, strict=True))


def best_row(earlier, later, chart):
    preceding = history(earlier, chart)
    if preceding is not None:
        return 0, preceding
    suffix = history(later, chart) if earlier != later else None
    if suffix is not None:
        return 1, suffix
    return None


def main():
    start = cpu()
    packet, physical, _ = reference()
    source = RESULTS / "accepted_upper.json"
    original = load(source)
    cutoff, phase = original["cutoff"], original["phase"]
    assert (cutoff, phase) == (62, 0)
    chart = {int(g): c for g, c in original["chart"].items()}
    earlier = direct(physical, phase, cutoff - 1)
    later = direct(physical, phase, cutoff)
    assert earlier == tapes(packet, phase, cutoff - 1)
    assert later == tapes(packet, phase, cutoff)
    occurrences = defaultdict(set)
    baseline = {}
    for key, row in earlier.items():
        for _, triple in row:
            for glyph in triple:
                occurrences[glyph].add(key)
        baseline[key] = best_row(row, later.get(key, ()), chart)
    assert all(value is not None for value in baseline.values())
    original_cost = sum(drop for drop, _ in baseline.values())
    best = None
    best_changes = ()
    admissible = count = 0
    histogram = defaultdict(int)
    seen = set()
    for changes in variants(chart):
        if cpu() - start > 99:
            break
        assert changes not in seen and all(chart[g] != color for g, color in changes)
        seen.add(changes)
        count += 1
        candidate = {**chart, **dict(changes)}
        affected = {key for glyph, _ in changes for key in occurrences[glyph]}
        revised = {key: best_row(earlier[key], later.get(key, ()), candidate) for key in affected}
        if any(value is None for value in revised.values()):
            continue
        admissible += 1
        cost = original_cost + sum(value[0] - baseline[key][0] for key, value in revised.items())
        histogram[cost] += 1
        if best is None or cost < best:
            best, best_changes = cost, changes
    selected_chart = {**chart, **dict(best_changes)}
    selected = {}
    states = {}
    omitted = []
    for key, row in earlier.items():
        cut, state = best_row(row, later.get(key, ()), selected_chart)
        if cut:
            omitted.append(key)
        if row[cut:]:
            selected[key] = row[cut:]
            states[key] = state
    assert len(omitted) == best
    checked = replay(selected, selected_chart, states)
    raw = tapes(packet, phase, cutoff - 1)
    csv_matched = {key: kept for key, row in raw.items()
                   if (kept := tuple((start, word) for start, word in row
                                     if key not in omitted or start != cutoff - 1))}
    assert csv_matched == selected
    checked.update(prefix_check(csv_matched, {"chart": selected_chart, "states": states}))
    target = RESULTS / ("nearby_chart_witness.json" if best_changes else "fixed_chart_witness.json")
    witness = {"phase": phase, "predecessor": cutoff - 1, "omitted_rows": omitted,
               "chart": selected_chart, "states": states}
    if best_changes:
        save(target, witness)
    else:
        prior = load(target)
        prior["chart"] = {int(g): c for g, c in prior["chart"].items()}
        assert prior == witness
    result = {"source_witness_sha256": sha(source), "expected": 13449, "tested": count,
              "admissible": admissible, "histogram": dict(histogram), "minimum_omissions_found": best,
              "changes": best_changes, "omitted_rows": omitted, "status": "complete" if count == 13449 else "capped",
              "witness": target.name, "witness_sha256": sha(target), "replay": checked,
              "cpu_seconds": cpu() - start}
    save(RESULTS / "nearby_charts.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    main()
