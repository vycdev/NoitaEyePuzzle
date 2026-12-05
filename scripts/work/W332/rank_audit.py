"""Census the nonconstant homogeneous chart directions at every allowed slope."""

import argparse
import hashlib
import itertools
import json
import random
import time
from collections import Counter

from fast_forest import verify_rank_ledger
from packing import direct_equations
from pair_cover import cpu
from replay import ArrowForest, used_labels
from run332 import CPU_CAP, MENUS, OUTPUT, load_menus, native, save, save_ledger, slope_proof

SEED = 2026120533206


def literal_count(p, maps, slopes):
    labels = used_labels(maps)
    count = 0
    for coordinates in itertools.product(range(p), repeat=max(0, len(labels) - 1)):
        chart = dict(zip(labels, (0, *coordinates)))
        if all(len({(chart[y] - a * chart[x]) % p for x, y in arrows.items()}) <= 1
               for a, arrows in zip(slopes, maps.values())):
            count += 1
    return count


def controls():
    start = cpu()
    rng = random.Random(SEED)
    packets = []
    for p in (5, 7):
        labels = list(range(5))
        for case in range(64):
            number = 2 if case % 2 == 0 else 3
            maps = {}
            slopes = tuple(rng.randint(1, p - 1) for _ in range(number))
            for g, slope in enumerate(slopes):
                length = (0, 1, 2, 3, 4)[(case + g) % 5]
                if case < 32:
                    b = rng.randrange(p)
                    arrows = [(x, (slope * x + b) % p) for x in labels if (slope * x + b) % p in labels]
                    maps[g] = dict(rng.sample(arrows, min(length, len(arrows))))
                else:
                    maps[g] = dict(zip(rng.sample(labels, length), rng.sample(labels, length)))
            packets.append((p, maps, [slopes], False))
    records, native_cpu = native(packets, 30, mode="rank")
    dimensions = Counter()
    for (p, maps, slopes, _), record in zip(packets, records):
        assert record["complete"] and len(record["dimensions"]) == 1
        [dimension] = record["dimensions"]
        assert p ** dimension == literal_count(p, maps, slopes[0])
        assert verify_rank_ledger(p, maps, slopes, [dimension], 3, cpu) == 1
        dimensions[(p, dimension)] += 1
    report = {"qualified": True, "cases": len(records), "seed": SEED,
              "field_and_dimension_counts": [[p, dim, n] for (p, dim), n in sorted(dimensions.items())],
              "native_cpu_seconds": native_cpu, "aggregate_cpu_seconds": cpu() - start}
    save("rank_controls.json", report)
    print(report, flush=True)


def explicit_chart(maps, slopes):
    forest = ArrowForest(83, maps)
    labels, system = direct_equations(forest, maps, slopes, anchors=False)
    assert system.consistent
    width = len(system.pivots)
    forms = [system.reduce([int(j == i) for j in range(width + 1)]) for i in range(width)]
    for index, row in enumerate(system.pivots):
        if row is not None:
            continue
        coordinate = {label: forms[i][index] for label, i in labels.items()}
        if len(set(coordinate.values())) <= 1:
            continue
        intercepts = [forms[len(labels) + g][index] for g in range(len(maps))]
        for arrows, slope, b in zip(maps.values(), slopes, intercepts):
            assert all((slope * coordinate[x] + b) % 83 == coordinate[y] for x, y in arrows.items())
        return {"coordinates_by_label": coordinate, "intercepts": intercepts, "slopes": slopes}
    raise AssertionError("positive dimension without a nonconstant chart")


def live(menu):
    assert json.loads((OUTPUT / "rank_controls.json").read_text())["qualified"]
    start = cpu()
    receipt = json.loads((OUTPUT / f"{menu}.json").read_text())
    assert receipt["verdict"] == "EXCLUDED"
    if menu == "W1-E2":
        prior = json.loads((OUTPUT / f"{menu}_cover_bounds.json").read_text())["total_cpu_upper_seconds"]
    else:
        audit = json.loads((OUTPUT / f"{menu}_collision_audit.json").read_text())
        prior = receipt["timing"]["aggregate_cpu_seconds"] + audit["cpu_seconds"]
    limit = min(180, CPU_CAP - prior - 2)
    deadline = start + limit
    maps = load_menus()[menu]
    slopes, _, _ = slope_proof(maps, time.process_time() + deadline - cpu())
    assert hashlib.sha256(json.dumps(slopes).encode()).hexdigest() == receipt["slope_domain_sha256"]
    (result,), native_cpu = native([(83, maps, slopes, False)], min(120, deadline - cpu()), mode="rank")
    dimensions = result["dimensions"]
    checked = verify_rank_ledger(83, maps, slopes, dimensions, deadline - cpu(), cpu)
    complete = result["complete"] and checked == len(dimensions) == len(slopes)
    nonconstant = next((i for i, d in enumerate(dimensions[:checked]) if d > 0), None)
    witness = explicit_chart(maps, slopes[nonconstant]) if nonconstant is not None else None
    elapsed = cpu() - start
    complete = complete and elapsed <= limit
    if dimensions:
        save_ledger(f"{menu}_rank", dimensions[:checked])
    report = {"menu": menu, "complete": complete, "checked_tuples": checked,
              "normalized_homogeneous_dimensions": dict(sorted(Counter(dimensions[:checked]).items())),
              "first_nonconstant_index": nonconstant, "first_nonconstant_chart": witness,
              "native_cpu_seconds": native_cpu, "aggregate_cpu_seconds": elapsed,
              "total_cpu_upper_seconds": prior + elapsed}
    save(f"{menu}_rank_audit.json", report)
    print({k: report[k] for k in ("menu", "complete", "checked_tuples", "normalized_homogeneous_dimensions",
                                  "aggregate_cpu_seconds", "total_cpu_upper_seconds")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("menu", choices=(*MENUS, "controls"))
    args = parser.parse_args()
    if args.menu == "controls":
        controls()
    else:
        live(args.menu)
