"""Screen one-substitution block matches that still reverse a shared pair."""

import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import Reference
from work.W308.framing import WIDTHS, dump, independent_matching, load_eye, matching, timestamp
from work.W308.screen import HistogramReference, TrailReplay, rng


def blocks(bodies, starts, width):
    results = []
    for panel, (body, positions) in enumerate(zip(bodies, starts)):
        for start in positions:
            order = body[start:start + width]
            key = tuple(sorted(order))
            if len(set(key)) == width:
                results.append((panel, start, order, key))
    return results


def indexed_matches(windows, width):
    index = defaultdict(list)
    for i, (_, _, _, key) in enumerate(windows):
        for core in combinations(key, width - 1):
            index[core].append(i)
    paired = set()
    for indices in index.values():
        for a, b in combinations(indices, 2):
            p, x, order_a, set_a = windows[a]
            q, y, order_b, set_b = windows[b]
            if p == q:
                continue
            shared = set(set_a).intersection(set_b)
            if tuple(v for v in order_a if v in shared) != tuple(v for v in order_b if v in shared):
                paired.add((p, x, q, y, min(set_a, set_b), max(set_a, set_b)))
    return paired


def replay_matches(windows, width):
    """Direct comparison using one relative-order bit per ordered glyph pair."""
    data = [(p, x, key, sum(1 << v for v in order),
             {83 * a + b for a, b in combinations(order, 2)},
             {83 * b + a for a, b in combinations(order, 2)})
            for p, x, order, key in windows]
    return {(p, x, q, y, min(key, other_key), max(key, other_key))
            for (p, x, key, bits, forward, _), (q, y, other_key, other_bits, _, backward) in combinations(data, 2)
            if p != q and bin(bits & other_bits).count("1") >= width - 1 and not forward.isdisjoint(backward)}


def score(packet, starts):
    by_width = {}
    grades = {}
    for width in WIDTHS:
        windows = blocks(packet, starts[width], width)
        matches = indexed_matches(windows, width)
        assert matches == replay_matches(windows, width)
        edges = tuple(sorted({(a, b) for a, _, b, *_ in matches}))
        grade = (matching(edges), len({(key, other) for *_, key, other in matches}))
        assert grade[0] == independent_matching(edges)
        by_width[width] = {"windows": len(windows), "score": grade, "edges": edges, "rows": sorted(matches),
                           "exact_rows": sum(key == other for *_, key, other in matches),
                           "single_substitution_rows": sum(key != other for *_, key, other in matches)}
        grades[width] = grade
    return max(grades.values()), by_width


def work():
    bodies, orientation, masks, runs, _, starts = load_eye()
    observed, detail = score(bodies, starts)
    replay = TrailReplay(bodies, masks, runs)
    references = (("euler", Reference(bodies, masks, runs)), ("hist", HistogramReference(bodies, orientation, masks)))
    results = {}
    for arm, source in references:
        stream = rng(f"near-{arm}")
        joint = Counter()
        distinct = set()
        for _ in range(399):
            packet = source.draw(stream)
            if arm == "euler":
                replay.verify(packet)
            else:
                replay.verify_fixed(packet)
            distinct.add(packet)
            _, report = score(packet, starts)
            joint[tuple(report[width]["score"] for width in WIDTHS)] += 1
        upper = sum(n for pair, n in joint.items() if max(pair) >= observed)
        results[arm] = {"upper": upper, "tail": (upper + 1) / 400, "distinct_packets": len(distinct),
                        "joint_scores": sorted(joint.items()),
                        "two_pair_packets": sum(n for pair, n in joint.items() if max(pair)[0] >= 2)}
    return {"observed": observed, "widths": detail, "references": results}


if __name__ == "__main__":
    started, clock = timestamp(), perf_counter()
    result = work()
    result.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("near", result)
    print(result["observed"], {name: d["tail"] for name, d in result["references"].items()},
          result["elapsed_seconds"])
