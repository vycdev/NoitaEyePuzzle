"""Preserve original squared distances and replay them by physical position."""

import json
import resource
from collections import Counter
from time import process_time

from scripts.work.W158.pam5 import (
    COMMON, OUTPUT, distance_squared, parity, points_for, pool_name, read_csv, require, write_json,
)
from scripts.work.W158.replay import compatibility, decode, grouped, independent_eyes


NO_PREDECESSOR = 255


def by_latest(body, points):
    last = {}
    distances = bytearray([NO_PREDECESSOR] * len(body))
    cross_parity = 0
    for i, label in enumerate(body):
        point = points[label]
        pool = pool_name(point)
        if pool in last:
            earlier = last[pool]
            distances[i] = distance_squared(earlier, point)
            if parity(point) != parity(earlier):
                cross_parity |= 1 << i
        last[pool] = point
    return bytes(distances), cross_parity


def by_partition(body, pools, relations):
    distances = bytearray([NO_PREDECESSOR] * len(body))
    cross_parity = 0
    for stream in grouped(body, pools):
        for (_, a), (j, b) in zip(stream, stream[1:]):
            same_pool, opposite, squared = relations[a][b]
            require(same_pool, "Different pools in distance replay")
            distances[j] = squared
            if opposite:
                cross_parity += 1 << j
    return bytes(distances), cross_parity


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    start = process_time()
    eyes = read_csv()
    independent = independent_eyes()
    require(eyes == independent, "Distance trace corpus differs")
    expected = json.loads((OUTPUT / "eye_charts.json").read_text())["chart_rows"]
    rows = []
    compared = 0
    for chart, reference in zip(COMMON, expected):
        points = points_for(chart)
        pools, relations = compatibility(decode(chart))
        packet = []
        all_distances = Counter()
        opposite_distances = Counter()
        for a, b in zip(eyes, independent):
            distances, crosses = by_latest(a, points)
            require((distances, crosses) == by_partition(b, pools, relations),
                    "Position-by-position chart distance trace differs")
            all_distances.update(d for d in distances if d != NO_PREDECESSOR)
            opposite_distances.update(d for i, d in enumerate(distances) if crosses & (1 << i))
            compared += len(distances) - distances.count(NO_PREDECESSOR)
            packet.append([distances.hex(), format(crosses, "x")])
        for rule, histogram in (("all_successors", all_distances), ("opposite_parity", opposite_distances)):
            require(reference[rule]["distances_squared"] == {str(d): n for d, n in histogram.items()},
                    "Stored chart distance histogram differs")
        rows.append(packet)
    write_json("distance_trace.json", {
        "chart_order": "lexicographic levels (-2,-1,0,1,2) by direction digit",
        "packet_format": ["squared distances by body position, ff for pool's first use",
                          "opposite-parity bit mask, least significant bit is body position zero"],
        "chart_traces": rows, "positioned_comparisons_replayed": compared,
        "cpu_seconds": process_time() - start,
    })
    print(f"Recorded and independently verified {compared:,} positioned distances")


if __name__ == "__main__":
    main()
