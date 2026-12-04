"""Use independent panel relabellings to contextualize graph-only ceilings."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import bigrams
from work.W308.framing import WIDTHS, dump, evaluate, independent_matching, load_eye, matching, timestamp
from work.W308.screen import rng
from work.W308.support import graph_paths, pair_support, replay_paths


def paths_by_panel(bodies, runs, starts, width, independent=False):
    enumerate_paths = replay_paths if independent else graph_paths
    return tuple(
        tuple(sorted({order for lo, hi in spans if any(lo <= s and s + width <= hi for s in slots)
                      for order in enumerate_paths(bigrams(body[lo:hi]), width)}))
        for body, spans, slots in zip(bodies, runs, starts)
    )


def score_paths(paths):
    tables = defaultdict(lambda: defaultdict(set))
    for panel, allowed in enumerate(paths):
        for order in allowed:
            tables[tuple(sorted(order))][panel].add(order)
    pairs = pair_support(tables)
    edges = tuple(sorted({(a, b) for _, a, b in pairs}))
    maximum = matching(edges)
    assert maximum == independent_matching(edges)
    return (maximum, len({key for key, _, _ in pairs})), pairs


def relabel(bodies, fixed, stream):
    packets = []
    maps = []
    for body, fixed_labels in zip(bodies, fixed):
        chart = list(range(83))
        free = [x for x in range(83) if x not in fixed_labels]
        for before, after in zip(free, stream.sample(free, len(free))):
            chart[before] = after
        mapped = tuple(chart[v] for v in body)
        assert len(set(chart)) == len(chart) and all(chart[v] == v for v in fixed_labels)
        assert bigrams(mapped) == Counter({(chart[a], chart[b]): n for (a, b), n in bigrams(body).items()})
        packets.append(mapped)
        maps.append(chart)
    return tuple(packets), maps


def work():
    bodies, _, masks, runs, _, starts = load_eye()
    paths = {width: paths_by_panel(bodies, runs, starts[width], width) for width in WIDTHS}
    fixed_anchors = [set(body[pos] for pos in blocked | {p for lo, hi in spans for p in (lo, hi - 1)})
                     for body, blocked, spans in zip(bodies, masks, runs)]
    fixed_opening = [set(body[:24]) for body in bodies]
    original = {width: score_paths(paths[width])[0] for width in WIDTHS}
    cohorts = {}
    for arm, anchors in (("fixed", fixed_anchors), ("opening", fixed_opening)):
        stream = rng(f"topology-{arm}")
        joint = Counter()
        observed_max = Counter()
        observed_pairs = Counter()
        audits = 0
        for draw in range(399):
            packet, maps = relabel(bodies, anchors, stream)
            maximum, _, observed, _ = evaluate(packet, starts)
            observed_max[maximum] += 1
            observed_pairs[sum(map(len, observed.values()))] += 1
            uppers = []
            for width in WIDTHS:
                transformed = tuple(tuple(sorted(tuple(chart[v] for v in order) for order in group))
                                    for chart, group in zip(maps, paths[width]))
                upper, allowed = score_paths(transformed)
                assert observed[width].keys() <= allowed.keys()
                uppers.append(upper)
                if draw % 20 == 0:
                    fresh = paths_by_panel(packet, runs, starts[width], width, independent=True)
                    assert fresh == transformed
                    audits += 1
            joint[tuple(uppers)] += 1
        cohorts[arm] = {
            "fixed_labels_by_panel": tuple(map(len, anchors)),
            "reconstructed_packet_widths": audits,
            "graph_joint": sorted(joint.items()),
            "exact_below_two_certificates": sum(n for pair, n in joint.items() if max(pair)[0] < 2),
            "literal_max": sorted(observed_max.items()),
            "literal_witness_count_both_widths": sorted(observed_pairs.items()),
        }
    return {"observed_graph_widths": original, "arms": cohorts}


if __name__ == "__main__":
    started, clock = timestamp(), perf_counter()
    result = work()
    result.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("topology", result)
    print({name: row["exact_below_two_certificates"] for name, row in result["arms"].items()},
          result["elapsed_seconds"])
