"""Derive representative raw-arrow identities and rule out a universal pair when possible."""

import argparse
import hashlib
import itertools
import json
import time
from collections import Counter

from replay import ArrowForest
from run332 import CPU_CAP, MENUS, OUTPUT, RowSpace, load_ledger, load_menus, save, slope_proof


def certify_pair(maps, slopes, labels, pair):
    indices = {label: i for i, label in enumerate(labels)}
    slots = {g: len(labels) + i for i, g in enumerate(maps)}
    records = [(g, x, y) for g, arrows in maps.items() for x, y in arrows.items()]
    width = len(labels) + len(slots)
    space = RowSpace(83)
    for row_index, (g, x, y) in enumerate(records):
        source = [0] * width
        source[indices[y]] += 1
        source[indices[x]] -= slopes[slots[g] - len(labels)]
        source[slots[g]] -= 1
        space.add(source, row_index)
    x, y = pair
    expected = [0] * width
    expected[indices[x]] = 1
    expected[indices[y]] = -1
    remainder, weights = space.reduce(expected)
    assert not any(remainder)
    return [(*records[i], scale) for i, scale in sorted(weights.items()) if scale]


def check_certificate(maps, slopes, pair, terms):
    scaled = dict(zip(maps, slopes))
    coordinates = Counter()
    intercepts = Counter()
    for g, x, y, coefficient in terms:
        assert maps[g][x] == y and 0 < coefficient < 83
        coordinates[y] += coefficient
        coordinates[x] -= coefficient * scaled[g]
        intercepts[g] -= coefficient
    x, y = pair
    coordinates[x] -= 1
    coordinates[y] += 1
    assert all(value % 83 == 0 for value in itertools.chain(coordinates.values(), intercepts.values()))


def refine_universal(maps, forest, slope, open_pairs):
    system, chart = forest.system(slope, anchors=False)
    assert system.consistent
    forms = {x: system.reduce(row) for x, row in chart.items()}
    intercepts = [system.reduce(tuple(int(i == g) for i in range(forest.width + 1)))
                  for g in range(len(maps))]
    selected = {}
    for left, right in sorted(open_pairs):
        coefficient = next((i for i, (a, b) in enumerate(zip(forms[left], forms[right])) if a != b), None)
        if coefficient is not None:
            assert coefficient < forest.width and system.pivots[coefficient] is None
            selected.setdefault(coefficient, []).append((left, right))
    checks = []
    for coefficient, pairs in selected.items():
        replay = {label: form[coefficient] for label, form in forms.items()}
        b = [row[coefficient] for row in intercepts]
        for arrows, a, offset in zip(maps.values(), slope, b):
            assert all((a * replay[x] + offset) % 83 == replay[y] for x, y in arrows.items())
        assert all(replay[left] != replay[right] for left, right in pairs)
        open_pairs.difference_update(pairs)
        checks.append({"slopes": slope, "intercepts": b, "chart_by_label": replay, "distinguished_pairs": pairs})
    return checks


def audit(menu):
    start = time.process_time()
    receipt = json.loads((OUTPUT / f"{menu}.json").read_text())
    assert receipt["verdict"] == "EXCLUDED" and not receipt["counts"]["E"]
    prior = receipt["timing"]["aggregate_cpu_seconds"]
    deadline = start + CPU_CAP - prior - 2
    maps = load_menus()[menu]
    slopes, _, _ = slope_proof(maps, deadline)
    assert hashlib.sha256(json.dumps(slopes).encode()).hexdigest() == receipt["slope_domain_sha256"]
    ledger = load_ledger(menu)
    assert len(ledger) == len(slopes) == receipt["verified_rejections"]
    forest = ArrowForest(83, maps)
    anchors = tuple(forest.labels[:2])
    groups = {}
    ranked = []
    for i, (kind, dimension, *proof) in enumerate(ledger):
        pair = anchors if kind == "I" else tuple(proof[0])
        record = groups.setdefault(pair, {"pair": pair, "representative_index": i, "count": 0})
        record["count"] += 1
        if kind == "C":
            ranked.append((-dimension, i))
        else:
            assert kind == "I"
    for pair, record in groups.items():
        if time.process_time() >= deadline:
            raise TimeoutError
        slope = slopes[record["representative_index"]]
        terms = certify_pair(maps, slope, forest.labels, pair)
        check_certificate(maps, slope, pair, terms)
        record["slopes"] = slope
        record["arrow_terms"] = terms

    sample = [i for _, i in sorted(ranked)[:256]]
    sample.extend(row["representative_index"] for row in groups.values())
    sample.extend(i * (len(slopes) - 1) // 255 for i in range(256))
    open_pairs = set(itertools.combinations(forest.labels, 2))
    universal_by_ledger = [pair for pair, row in groups.items() if row["count"] == len(ledger)]
    total = len(open_pairs)
    witnesses = []
    checked = 0
    for i in dict.fromkeys(sample):
        if not open_pairs or time.process_time() >= deadline:
            break
        witnesses.extend(refine_universal(maps, forest, slopes[i], open_pairs))
        checked += 1
    result = {"menu": menu, "groups": list(groups.values()), "verified_ledger_size": len(ledger),
              "candidate_pairs": total, "slope_samples_checked": checked,
              "universal_pair_excluded": not open_pairs, "remaining_pairs": sorted(open_pairs),
              "universal_pairs_certified_by_ledger": universal_by_ledger,
              "distinctness_witnesses": witnesses, "cpu_seconds": time.process_time() - start,
              "previous_cpu_upper_seconds": prior}
    save(f"{menu}_collision_audit.json", result, compact=True)
    print({"menu": menu, "collision_groups": len(groups), "pairs_remaining": len(open_pairs),
           "witnesses": len(witnesses), "cpu_seconds": result["cpu_seconds"]}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("menu", choices=MENUS)
    audit(parser.parse_args().menu)
