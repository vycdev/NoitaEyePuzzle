"""Census how many labels the loop-allowed W1–E2 relaxed charts can distinguish."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter

from pair_cover import cpu
from rank_audit import explicit_chart
from replay import ArrowForest, used_labels
from run332 import CPU_CAP, OUTPUT, load_ledger, load_menus, native, save, save_ledger, slope_proof

SEED = 2026120533207


def chart_classes(forest, slopes):
    system, chart = forest.system(slopes, anchors=False)
    assert system.consistent
    chart_dimension = forest.width - sum(row is not None for row in system.pivots) - forest.empty_generators
    assert chart_dimension <= 2
    return len({system.reduce(row) for row in chart.values()})


def literal_max(p, maps, slopes):
    labels = used_labels(maps)
    result = 0
    for coordinates in itertools.product(range(p), repeat=len(labels) - 1):
        chart = dict(zip(labels, (0, *coordinates)))
        if all(len({(chart[y] - a * chart[x]) % p for x, y in arrows.items()}) <= 1
               for a, arrows in zip(slopes, maps.values())):
            result = max(result, len(set(chart.values())))
    return result


def qualify():
    rng = random.Random(SEED)
    packets = []
    for p in (5, 7):
        for case in range(24):
            length = 3 + case % 3
            path = rng.sample(range(p), length)
            arrows = dict(zip(path, path[1:]))
            if case % 2:
                arrows[path[-1]] = path[0]
            packets.append((p, {0: arrows}, [(rng.randint(1, p - 1),)], False))
    records, native_cpu = native(packets, 30, mode="distinct")
    census = Counter()
    for (p, maps, slopes, _), record in zip(packets, records):
        assert record["complete"] and len(record["distinct_coordinates"]) == 1
        [maximum] = record["distinct_coordinates"]
        assert maximum == chart_classes(ArrowForest(p, maps), slopes[0]) == literal_max(p, maps, slopes[0])
        census[(p, maximum)] += 1
    return {"cases": len(records), "seed": SEED, "native_cpu_seconds": native_cpu,
            "field_and_distinct_counts": [[p, n, k] for (p, n), k in sorted(census.items())]}


def run():
    controls = qualify()
    start = cpu()
    menu = "W1-E2"
    base = json.loads((OUTPUT / f"{menu}.json").read_text())
    rank = json.loads((OUTPUT / f"{menu}_rank_audit.json").read_text())
    assert rank["complete"]
    prior = rank["total_cpu_upper_seconds"]
    limit = min(120, CPU_CAP - prior - 2)
    deadline = start + limit
    maps = load_menus()[menu]
    slopes, _, _ = slope_proof(maps, time.process_time() + deadline - cpu())
    assert hashlib.sha256(json.dumps(slopes).encode()).hexdigest() == base["slope_domain_sha256"]
    dimensions = load_ledger(f"{menu}_rank")
    assert len(dimensions) == len(slopes)
    zero = dimensions.count(0)
    indices = [i for i, d in enumerate(dimensions) if d == 1]
    assert zero + len(indices) == len(dimensions)
    kept = [slopes[i] for i in indices]
    (record,), native_cpu = native([(83, maps, kept, False)], deadline - cpu(), mode="distinct")
    forest = ArrowForest(83, maps)
    maxima = record["distinct_coordinates"]
    checked = 0
    for slope, maximum in zip(kept, maxima):
        if cpu() >= deadline:
            break
        assert maximum == chart_classes(forest, slope)
        checked += 1
    census = Counter(maxima[:checked])
    census[1] += zero
    complete = record["complete"] and checked == len(kept)
    maximum = max(census) if complete else None
    best = None
    if complete and maximum > 1:
        p = maxima.index(maximum)
        witness = explicit_chart(maps, kept[p])
        assert len(set(witness["coordinates_by_label"].values())) == maximum
        best = {"index": indices[p], "chart": witness}
    elapsed = cpu() - start
    complete = complete and elapsed <= limit
    if maxima:
        save_ledger(f"{menu}_distinct", maxima[:checked])
    report = {"menu": menu, "complete": complete, "dimension_one_tuples_checked": checked,
              "max_distinct_census": dict(sorted(census.items())),
              "maximum_distinct": maximum if complete else None, "witness": best if complete else None,
              "controls": controls, "native_cpu_seconds": native_cpu, "cpu_seconds": elapsed,
              "total_cpu_upper_seconds": prior + elapsed}
    save(f"{menu}_distinct_profile.json", report)
    print({k: report[k] for k in ("complete", "dimension_one_tuples_checked", "max_distinct_census",
                                  "maximum_distinct", "cpu_seconds", "total_cpu_upper_seconds")}, flush=True)


if __name__ == "__main__":
    run()
