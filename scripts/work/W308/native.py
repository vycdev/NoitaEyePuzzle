"""Use exact packed prefix enumeration for large unique-edge residual graphs."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from math import comb, factorial, prod
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.exact import labelled_count
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.screen import bigrams
from work.W308.framing import OUT, ROOT, WIDTHS, dump, load_eye, timestamp
from work.W308.phase import corridors, graph_walk, single_side_positions, width_report
from work.W308.support import Capped, PositionCounter, emit, graph_paths, support_for_width


NATIVE = ROOT / "generated/work_W308/position_count"


def total_cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def anywhere_count(run, order):
    """Count trails containing a specified order by exact inclusion-exclusion."""
    edges = bigrams(run)
    motif_edges = tuple(zip(order, order[1:]))
    possibilities = min(edges[e] for e in motif_edges)
    total = 0
    for k in range(1, possibilities + 1):
        compressed = edges.copy()
        for e in motif_edges:
            compressed[e] -= k
        compressed[order[0], order[-1]] += k
        ways = prod(comb(edges[e], k) for e in motif_edges) * factorial(k) ** (len(order) - 2)
        total += (-1) ** (k + 1) * ways * labelled_count(compressed, run[0], run[-1], verify=True)
    count, remainder = divmod(total, prod(factorial(n) for n in edges.values()))
    assert remainder == 0
    return count


def native_side(run, order, offsets, deadline, prune=False):
    if not offsets:
        return {}, 0, False
    budget = deadline - total_cpu()
    if budget <= 0:
        raise Capped("remaining aggregate CPU exhausted")
    if graph_walk(run, order) is None:
        return dict.fromkeys(offsets, 0), 0, False
    first, last = run[0], run[-1]
    motif_first, motif_last = order[0], order[-1]
    endpoints = {first, last, motif_first, motif_last}
    residual = bigrams(run)
    residual.subtract(bigrams(order))
    assert min(residual.values()) >= 0
    compressed = corridors(+residual, endpoints)
    assert compressed is not None
    labels = sorted(endpoints | {v for path, _ in compressed for v in (path[0], path[-1])})
    if len(compressed) > 63 or len(labels) > 63 or any(n != 1 for _, n in compressed):
        counts, states = single_side_positions(run, order, offsets, process_time() + budget)
        return counts, states, False
    index = {v: i for i, v in enumerate(labels)}
    data = [(len(index), len(compressed), index[first], index[last], index[motif_first], index[motif_last],
             len(offsets), budget), tuple(sorted(offsets))]
    data.extend((index[path[0]], index[path[-1]], len(path) - 1) for path, _ in compressed)
    feed = "\n".join(" ".join(map(str, row)) for row in data) + "\n"
    command = [NATIVE, "--prune"] if prune else [NATIVE]
    try:
        result = subprocess.run(command, input=feed, text=True, capture_output=True, timeout=budget + 5)
    except subprocess.TimeoutExpired as exc:
        raise Capped("packed path wall-clock guard") from exc
    if result.returncode == 3:
        raise Capped(result.stderr.strip())
    if result.returncode:
        raise RuntimeError(f"packed subprocess failed ({result.returncode}): {result.stderr}")
    first_row, *rows = result.stdout.splitlines()
    counts = {}
    for row in rows:
        pos, count, *trace = map(int, row.split())
        counts[pos] = count
        if count:
            prefix = [first]
            remaining = residual.copy()
            for i in trace:
                path, _ = compressed[i]
                assert prefix[-1] == path[0]
                prefix.extend(path[1:])
                remaining.subtract(bigrams(path))
            assert prefix[-1] == motif_first and len(prefix) == pos + 1
            suffix = emit(remaining, motif_last, last)
            check = (*prefix[:-1], *order, *suffix[1:])
            assert check[0] == first and check[-1] == last
            assert check[pos:pos + len(order)] == order
            assert bigrams(check) == bigrams(run)
    assert counts.keys() == offsets
    return counts, int(first_row), True


def packed_positions(run, order, offsets, deadline, prune=False):
    ends = len(run) - len(order)
    left = {x for x in offsets if x <= ends - x}
    right = {ends - x for x in offsets - left}
    normal, a, _ = native_side(run, order, left, deadline, prune)
    backwards, b, _ = native_side(run[::-1], order[::-1], right, deadline, prune)
    normal.update({ends - x: n for x, n in backwards.items()})
    if offsets == set(range(ends + 1)) and min(bigrams(run)[e] for e in zip(order, order[1:])) == 1:
        assert sum(normal.values()) == anywhere_count(run, order)
    # The direct uncorridored count is cheap near either endpoint.
    clock = total_cpu()
    counter = PositionCounter(run, process_time() + deadline - clock)
    for pos in offsets:
        if min(pos, ends - pos) <= 8:
            n, _ = counter.count(order, pos)
            assert n == normal[pos]
    return normal, a + b


def audit():
    stream = Random("W308|packed-tiny|00")
    fixtures = list(FIXTURES)
    while len(fixtures) < 120:
        run = [stream.randrange(6)]
        for _ in range(stream.randrange(4, 12)):
            run.append(stream.choice([v for v in range(6) if v != run[-1]]))
        fixtures.append(tuple(run))
    stats = Counter()
    for run in fixtures:
        exact = tuple(unlabelled_trails(run))
        stats["trails"] += len(exact)
        for width in WIDTHS:
            offsets = set(range(len(run) - width + 1))
            for order in sorted(graph_paths(bigrams(run), width)):
                counts, states, used_native = native_side(run, order, offsets, total_cpu() + 30)
                if used_native:
                    pruned_counts, _, pruned_native = native_side(run, order, offsets, total_cpu() + 30, prune=True)
                    assert pruned_native and pruned_counts == counts
                    stats["pruned_checked"] += 1
                for pos, n in counts.items():
                    assert n == sum(trail[pos:pos + width] == order for trail in exact)
                assert sum(any(trail[pos:pos + width] == order for pos in offsets) for trail in exact) == anywhere_count(run, order)
                stats["native_sides"] += used_native
                stats["placements"] += len(counts)
                stats["positive"] += sum(bool(n) for n in counts.values())
                stats["states"] += states
    return {"types": len(fixtures), **stats}


def compare_receipts(primary, phases):
    width = 4
    data = phases["widths"][width]
    original = primary["widths"][str(width)]
    if original["unresolved"] or data["menus"]["phase_0"]["unresolved"]:
        return None
    reconstructed = {(row["panel"], pos, tuple(row["order"])): n for row in data["position_counts"]
                     for pos, n in row.get("positions", ())}
    for panel, pos, order, n in original["certified_cross_positions"]:
        assert reconstructed[panel, pos, tuple(order)] == n
    return len(original["certified_cross_positions"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "primary", "phase", "phase-complete"))
    stage = parser.parse_args().stage
    started, clock = timestamp(), perf_counter()
    if stage == "audit":
        receipt = audit()
        name = "native_audit"
    else:
        bodies, _, masks, runs, bounds, fixed = load_eye()
        receipt = {"widths": {}}
        cached = {}
        if stage == "phase-complete":
            prior = json.loads((OUT / "phase_native.json").read_text(encoding="utf-8"))["widths"]
            for width in prior.values():
                for row in width["position_counts"]:
                    if "positions" in row:
                        lo, hi = row["run"]
                        sequence = bodies[row["panel"]][lo:hi]
                        cached[sequence, tuple(row["order"])] = {pos - lo: n for pos, n in row["positions"]}

        def finish_positions(sequence, order, offsets, deadline):
            if (sequence, order) in cached:
                counts = cached[sequence, order]
                return {pos: counts.get(pos, 0) for pos in offsets}, 0
            return packed_positions(sequence, order, offsets, deadline, prune=True)

        for width in WIDTHS:
            if stage == "primary":
                row = support_for_width(bodies, runs, fixed[width], width, 300 if width == 4 else 900,
                                        batch=packed_positions, cpu_clock=total_cpu)
                print(width, {label: row[label]["matching"] for label in ("graph_only", "upper", "certified")},
                      row["unresolved"], row["cpu_seconds"], flush=True)
            else:
                if stage == "phase":
                    row = width_report(bodies, masks, runs, bounds, width, 300, packed_positions, total_cpu)
                else:
                    row = width_report(bodies, masks, runs, bounds, width, 280, finish_positions, total_cpu)
                print(width, {name: d["exact_lower"]["matching"] for name, d in row["menus"].items()},
                      row["cpu_seconds"], flush=True)
            receipt["widths"][width] = row
        if stage in ("phase", "phase-complete"):
            primary = json.loads((OUT / "support_eye.json").read_text(encoding="utf-8"))
            receipt["agree_with_primary"] = compare_receipts(primary, receipt)
        name = {"primary": "support_eye", "phase": "phase_native", "phase-complete": "phase_complete"}[stage]
    receipt.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(name, receipt)
    print(stage, receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
