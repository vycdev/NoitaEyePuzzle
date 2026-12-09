"""Exact contiguous-palette projection thresholds and deletion margins."""

from collections import Counter
import json
import random
from time import perf_counter, process_time

import model
import replay
from run import CARRIERS, P, RESULTS, SEED, WIDTHS, carrier_rows, corpus, observation_edges, save, utc


def shortest_arc(predecessors, p):
    ranks = sorted(predecessors)
    gaps = [b - a for a, b in zip(ranks, ranks[1:])] + [p + ranks[0] - ranks[-1]]
    return p + 1 - max(gaps)


def sliding_max(counts, p, width):
    weights = [counts.get(s, 0) for s in range(p)]
    active = max_weight = sum(weights[:width])
    for end in range(width, width + p - 1):
        active += weights[end % p] - weights[end - width]
        max_weight = max(active, max_weight)
    return max_weight


def direct_window_max(counts, p, width):
    return max(sum(c for s, c in counts.items() if (s + u) % p < width) for u in range(p))


def deletion_bound(counts_by_d, p, width):
    type_loss, occurrence_loss = 0, 0
    for counts in counts_by_d.values():
        unit = dict.fromkeys(counts, 1)
        best_types = sliding_max(unit, p, width)
        best_occurrences = sliding_max(counts, p, width)
        assert best_types == direct_window_max(unit, p, width)
        assert best_occurrences == direct_window_max(counts, p, width)
        type_loss += len(counts) - best_types
        occurrence_loss += sum(counts.values()) - best_occurrences
    return {"types": type_loss, "occurrences": occurrence_loss}


def threshold(support, direct_counts, p):
    # The longest minimum arc is the first width with no empty row.
    minima = {d: shortest_arc(s, p) for d, s in support.items()}
    lower = max(minima.values())
    tight = sorted(d for d, width in minima.items() if width == lower)
    assert replay.direct_domains(direct_counts, p, lower)[tight[0]]
    assert not replay.direct_domains(direct_counts, p, lower - 1)[tight[0]]

    results = {}
    for subtract, name in enumerate(("u", "d_minus_u")):
        lo, hi = lower, p
        while lo < hi:
            mid = (lo + hi) // 2
            graph = model.project(model.domains(support, p, mid), p, subtract)
            matched = model.maximum_matching(graph, p)
            if len(matched) == len(support):
                hi = mid
            else:
                lo = mid + 1

        failed_graph = model.project(model.domains(support, p, hi - 1), p, subtract)
        failed_match = model.maximum_matching(failed_graph, p)
        deficient = model.alternating_witness(failed_graph, failed_match)
        direct_fail = replay.projections(replay.direct_domains(direct_counts, p, hi - 1), p)[subtract]
        neighborhood = set().union(*(direct_fail[d] for d in deficient))
        assert neighborhood == set(model.values(model.neighborhood(failed_graph, deficient)))
        assert len(neighborhood) < len(deficient)
        direct_pass = replay.projections(replay.direct_domains(direct_counts, p, hi), p)[subtract]
        matched = replay.independent_matching(direct_pass)
        replay.check_matching(direct_pass, matched)
        assert len(matched) == len(support)
        results[name] = {"minimum_width": hi, "below_rows": deficient,
                         "below_neighbors": sorted(neighborhood)}
    return {"local": lower, "critical_d": tight, "projections": results,
            "both": max(row["minimum_width"] for row in results.values())}


def transform_support(packet, trim, stride):
    cached = replay.counted_support(packet, trim, P)
    expected = {(stride * d) % P: Counter({(stride * s) % P: n for s, n in values.items()})
                for d, values in cached.items()}
    scaled_packet = [[(stride * s) % P for s in body] for body in packet]
    scaled_counts = replay.counted_support(scaled_packet, trim, P)
    assert scaled_counts == expected
    return scaled_packet, scaled_counts


def incident_bounds(edges, minimum_loss):
    occurrence_degree = Counter()
    type_degree = Counter()
    types = {(s, t) for _, _, s, t in edges}
    for _, _, s, t in edges:
        assert s != t
        occurrence_degree.update((s, t))
    for s, t in types:
        type_degree.update((s, t))

    def moved_lower(degree, loss):
        if loss == 0:
            return 0
        covered = 0
        largest = sorted(degree.values(), reverse=True)
        for k, count in enumerate(largest, 1):
            covered += count
            if covered >= loss:
                return k
        raise AssertionError("all labels must cover every edge")

    return {
        "changed_glyph_positions_at_least": (minimum_loss["occurrences"] + 1) // 2,
        "changed_chart_labels_at_least": max(
            moved_lower(occurrence_degree, minimum_loss["occurrences"]),
            moved_lower(type_degree, minimum_loss["types"])),
        "incident_edges_by_degree": {
            "occurrences": sorted(occurrence_degree.values(), reverse=True),
            "types": sorted(type_degree.values(), reverse=True),
        },
    }


def small_replay():
    tests = 0
    for p in (3, 5):
        for mask in range(1, model.universe(p) + 1):
            original = tuple(model.values(mask))
            for a in range(1, p):
                counts = {(a * s) % p: 1 + (s * 3 + 2) % 7 for s in original}
                for width in range(1, p + 1):
                    assert sliding_max(counts, p, width) == direct_window_max(counts, p, width)
                    direct = replay.direct_domains({0: counts}, p, width)
                    assert bool(direct[0]) == (shortest_arc(counts, p) <= width)
                    tests += 1
    return tests


def plant_replay():
    cases = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    rng = random.Random(SEED + 3)
    results = []
    for case in cases:
        if case["replicate"] != 1:
            continue
        a, c = rng.randrange(1, P), rng.randrange(P)
        transformed = [[(a * s + c) % P for s in row] for row in case["packet"]]
        stride = pow(a, -1, P)
        for trim in range(2):
            scaled, counted = transform_support(transformed, trim, stride)
            calculated = threshold(model.supports(observation_edges(scaled, trim), P), counted, P)
            losses = deletion_bound(counted, P, case["width"])
            assert calculated["both"] <= case["width"]
            assert losses == {"types": 0, "occurrences": 0}
            results.append({"case": case["sha256"], "scramble": [a, c], "trim": trim,
                            "verified_stride": stride, "source_width": case["width"],
                            "minimum": calculated["both"]})
    return results


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    small = small_replay()
    plants = plant_replay()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    result = []
    for trim in range(2):
        data = {}
        for a in range(1, P):
            scaled, counted = transform_support(packet, trim, a)
            support = model.supports(observation_edges(scaled, trim), P)
            assert support == {d: set(c) for d, c in counted.items()}
            row = threshold(support, counted, P)
            row["deletions"] = {width: deletion_bound(counted, P, width) for width in WIDTHS}
            data[a] = row
        for a, row in data.items():
            reverse = data[P - a]
            assert (row["local"], row["both"], row["deletions"]) == (
                reverse["local"], reverse["both"], reverse["deletions"])
            assert all(p["minimum_width"] == reverse["projections"][name]["minimum_width"]
                       for name, p in row["projections"].items())
        summary = {}
        for mode in ("local", "both"):
            low = min(row[mode] for row in data.values())
            summary[mode] = {"minimum": low, "maximum": max(row[mode] for row in data.values()),
                             "attaining": [a for a, row in data.items() if row[mode] == low]}
        for width in WIDTHS:
            minimum_loss = {name: min(row["deletions"][width][name] for row in data.values())
                            for name in ("types", "occurrences")}
            summary[str(width)] = {"min_deleted": minimum_loss,
                              "ascending_deleted": data[1]["deletions"][width],
                              **incident_bounds(observation_edges(packet, trim), minimum_loss)}
        result.append({"trim": trim, "scores": data, "summary": summary})
        print("trim", trim,
              {mode: summary[mode] for mode in ("local", "both")},
              [(k, summary[str(k)]["min_deleted"], summary[str(k)]["changed_glyph_positions_at_least"],
                summary[str(k)]["changed_chart_labels_at_least"]) for k in WIDTHS])
    save("affine.json", {"fields_checked": small, "positive_replays": plants, "plant_seed": SEED + 3,
                         "scopes": result, "start": start, "end": utc(),
                         "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})


if __name__ == "__main__":
    main()
