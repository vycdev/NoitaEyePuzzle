"""Restart construction on the three feasible partitions of ten charts."""

import random

from run import DOMAIN_SIZES, complete_edges, load_maps, planted, save, utc
from ten import native

PARTITIONS = ((5, 5, 90), (4, 6, 90), (3, 7, 60))


def side_mask(first, second):
    return sum(1 << i for i in range(first, first + second))


def control():
    cases = []
    for i, (left, right, _) in enumerate(PARTITIONS, 1):
        seed = 106860 + i
        rng = random.Random(seed ^ 217)
        edges = sorted(rng.sample(complete_edges(left, right), 18))
        maps, supplied = planted(83, left, right, edges, DOMAIN_SIZES, seed)
        mask = side_mask(left, right)
        result = native(maps, mask, [(-1, -1)] * len(maps), 0, 15, seed)
        row = {"partition": [left, right], "seed": seed, "blind": result}
        if result["status"] == "UNKNOWN":
            starting = supplied["pairs"][:15] + [(-1, -1)] * 3
            valid = native(maps, mask, starting, 0, 10)
            assert valid["status"] == "SAT"
            row["supplied_placements"] = valid
        else:
            assert result["status"] == "SAT"
        cases.append(row)
    save("build10_controls", {"cases": cases, "finished": utc()})


def main():
    control()
    maps, hashes = load_maps()
    data = {"inputs": hashes, "cases": [], "started": utc()}
    for i, (left, right, cap) in enumerate(PARTITIONS, 1):
        start = utc()
        seed = 106850 + i
        mask = side_mask(left, right)
        result = native(maps, mask, [(-1, -1)] * len(maps), 0, cap, seed)
        data["cases"].append({"partition": [left, right], "seed": seed, "cap_s": cap,
                              "started": start, "finished": utc(), "result": result})
        save("build10_eye", data)
        if result["status"] == "SAT":
            return


if __name__ == "__main__":
    main()
