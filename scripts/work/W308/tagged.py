"""Rebuild directed trail support with physically tagged vertices."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import Reference, bigrams
from work.W308.framing import WIDTHS, dump, evaluate, load_eye, timestamp
from work.W308.native import packed_positions, total_cpu
from work.W308.screen import TrailReplay, orientation_signature, rng
from work.W308.support import Capped, graph_paths, pair_support, replay_paths, support_summary


def orientations_and_runs(bodies, orientations, runs):
    flags = tuple(tuple(value == "down" for value in panel) for panel in orientations)
    tagged = tuple(tuple(2 * value + bit for value, bit in zip(body, panel))
                   for body, panel in zip(bodies, flags))
    pieces = []
    for panel, spans in zip(flags, runs):
        divisions = []
        for lo, hi in spans:
            cuts = [lo, *(pos for pos in range(lo + 1, hi) if panel[pos - 1] == panel[pos]), hi]
            divisions.extend(zip(cuts, cuts[1:]))
        pieces.append(tuple(divisions))
    return flags, tagged, tuple(pieces)


def width_support(typed, pieces, slots, width):
    started = total_cpu()
    deadline = started + 240
    rough, certified, upper = (defaultdict(lambda: defaultdict(set)) for _ in range(3))
    choices = []
    tested = []
    for panel, (body, runs, ends) in enumerate(zip(typed, pieces, slots)):
        assert all(any(lo <= pos and pos + width <= hi for lo, hi in runs) for pos in ends)
        for lo, hi in runs:
            positions = [pos for pos in ends if lo <= pos and pos + width <= hi]
            if not positions:
                continue
            table = bigrams(body[lo:hi])
            paths = graph_paths(table, width)
            assert paths == replay_paths(table, width)
            for path in sorted(paths):
                projected = tuple(v // 2 for v in path)
                if len(set(projected)) != width:
                    continue
                valid = {pos - lo for pos in positions if all((a & 1) == (b & 1)
                                                            for a, b in zip(path, body[pos:pos + width]))}
                if valid:
                    rough[tuple(sorted(projected))][panel].add(projected)
                    choices.append((panel, lo, hi, path, projected, valid))
    graph_pairs = pair_support(rough)
    needed = defaultdict(set)
    for (_, a, b), alternatives in graph_pairs.items():
        for x, y in alternatives:
            needed[a].add(x)
            needed[b].add(y)
    for panel, lo, hi, path, order, valid in choices:
        if order not in needed[panel]:
            continue
        key = tuple(sorted(order))
        try:
            counts, nodes = packed_positions(typed[panel][lo:hi], path, valid, deadline, prune=True)
        except Capped as exc:
            upper[key][panel].add(order)
            tested.append({"panel": panel, "run": [lo, hi], "typed_order": path, "cap": str(exc)})
        else:
            positive = [[lo + pos, n] for pos, n in sorted(counts.items()) if n]
            if positive:
                certified[key][panel].add(order)
                upper[key][panel].add(order)
            tested.append({"panel": panel, "run": [lo, hi], "typed_order": path, "positions": positive,
                           "nodes": nodes})
    return {"graph_upper": support_summary(graph_pairs), "exact_lower": support_summary(pair_support(certified)),
            "exact_upper": support_summary(pair_support(upper)), "candidate_legs": tested,
            "caps": sum("cap" in row for row in tested), "cpu_seconds": total_cpu() - started}


def work():
    bodies, orientations, masks, spans, _, starts = load_eye()
    flags, typed, pieces = orientations_and_runs(bodies, orientations, spans)
    support = {width: width_support(typed, pieces, starts[width], width) for width in WIDTHS}
    original = Reference(typed, masks, pieces)
    independent = TrailReplay(bodies, masks, spans)
    expected_histograms = tuple(map(orientation_signature, bodies, orientations))
    expected_tables = tuple(map(bigrams, typed))
    stream = rng("tagged-euler")
    obs, _, _, _ = evaluate(bodies, starts)
    scores = Counter()
    distinct = set()
    allowed = {width: {(key, a, b) for key, a, b, _ in row["exact_upper"]["witnesses"]}
               for width, row in support.items()}
    for _ in range(399):
        draw = original.draw(stream)
        assert all(tuple(x & 1 for x in panel) == expected for panel, expected in zip(draw, flags))
        assert tuple(map(bigrams, draw)) == expected_tables
        projected = tuple(tuple(v // 2 for v in panel) for panel in draw)
        independent.verify(projected)
        assert tuple(map(orientation_signature, projected, orientations)) == expected_histograms
        distinct.add(projected)
        _, graded, matches, _ = evaluate(projected, starts)
        for width in WIDTHS:
            assert matches[width].keys() <= allowed[width]
        scores[tuple(graded[width] for width in WIDTHS)] += 1
    ge = sum(n for pair, n in scores.items() if max(pair) >= obs)
    return {"piece_count": sum(map(len, pieces)), "original_runs": sum(map(len, spans)), "support": support,
            "reference": {"joint_scores": sorted(scores.items()), "unique_packets": len(distinct),
                          "tail": (ge + 1) / 400, "upper_count": ge}}


if __name__ == "__main__":
    started, clock = timestamp(), perf_counter()
    receipt = work()
    receipt.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("tagged", receipt)
    print({width: (row["exact_lower"]["matching"], row["exact_upper"]["matching"], row["caps"])
           for width, row in receipt["support"].items()}, receipt["elapsed_seconds"])
