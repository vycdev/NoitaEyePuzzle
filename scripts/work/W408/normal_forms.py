"""Replay the C++ complete short normal-form catalogue on frozen exposures."""

import argparse
from functools import lru_cache
import json
import subprocess
import time

from core import RESULTS, WORK, complete, native, replay_rank
from run import write
from sharp import partitions


def count_menu(rank_limit, q):
    """Count the full nominal census by subset dynamic programming."""
    counts = {}
    for t in range(2, rank_limit):
        for partition in partitions(t):
            if t + len(partition) > rank_limit:
                continue
            move = []
            for size in partition:
                start = len(move)
                move.extend([*range(start + 1, start + size), start])

            @lru_cache(maxsize=None)
            def count(i, used):
                if i == t:
                    return 1
                return sum(count(i + 1, used | (1 << j)) for j in range(t)
                           if j not in (i, move[i]) and not used & (1 << j))

            counts[partition] = (q - 2) * count(0, 0)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank12", action="store_true", help="Test the two capped six-move cases")
    extra = parser.parse_args().rank12
    start = time.monotonic()
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    small = json.loads((RESULTS / "sharpness.json").read_text())
    frontier = json.loads((RESULTS / "frontier.json").read_text())
    wanted = {tuple(r["partition"]): r for r in small["census"]}
    q = 83
    lengths, sizes = ((6,), (5,)) if extra else ((4, 5), (3, 4, 5))
    queries = [{"order": order, "length": length, "exposure": d, "arrows": row["arrows"][:d]}
               for order, row in exposure["witnesses"].items() for length in lengths for d in sizes]
    rank_limit, system_cap = (12, 500_000_000) if extra else (10, 10_000_000)
    request = [f"{len(queries)} {rank_limit} {system_cap} {int(extra)}"]
    for query in queries:
        fields = [2 * query["length"], len(query["arrows"])] + [k for cell in query["arrows"] for k in cell]
        request.append(" ".join(map(str, fields)))
    output = subprocess.run([WORK / "normal_forms"], text=True, capture_output=True, check=True,
                            input="\n".join(request) + "\n")
    census = []
    answers = []
    capped = satisfied = False
    free = 0
    for line in output.stdout.splitlines():
        tag, *nums = line.split()
        values = list(map(int, nums))
        if tag == "Q":
            answers.append(values)
        elif tag == "Z":
            capped, satisfied, free = values
        else:
            count, *rest = values
            partition = tuple(rest[:count])
            keys = ("systems", "consistent", "rank_deficient_consistent", "distinct_solutions")
            row = {"partition": partition, **dict(zip(keys, rest[count:]))}
            if partition in wanted and (not satisfied or not extra):
                expected = wanted[partition]
                assert all(expected[key] == row[key] for key in keys[:3])
                assert expected["feasible"] == row["distinct_solutions"]
            census.append(row)
    nominal = count_menu(rank_limit, q)
    assert len(answers) == len(queries)
    for row in census:
        assert row["systems"] <= nominal[tuple(row["partition"])]
    if not capped and not satisfied:
        assert {tuple(row["partition"]): row["systems"] for row in census} == nominal
    completed = []
    for query, answer in zip(queries, answers):
        rank, a, b, u, v, extent, *arcs = answer
        if rank < 0:
            query["status"] = "UNKNOWN" if capped else "UNSAT"
        else:
            assert len(arcs) == 2 * extent and rank <= 2 * query["length"]
            points, domains = arcs[::2], arcs[1::2]
            h = {(u + v * x) % q: (u + v * points[j]) % q for x, j in zip(points, domains)}
            out = tuple((a * h.get(x, x) + b) % q for x in range(q))
            assert complete(q, out) and all(out[x] == y for x, y in query["arrows"])
            query.update(status="SAT", witness={"points": points, "successors": domains,
                                               "affine": [a, b], "coordinates": [u, v], "rank_upper": rank})
            completed.append((query, tuple(enumerate(out))))
        baseline = frontier["fixed_orders"][query["order"]][query["length"] - 4]
        d = query["exposure"]
        if d <= baseline["last_proved_sat_exposure"]:
            assert query["status"] == "SAT"
        if d >= baseline["first_proved_unsat_exposure"]:
            assert query["status"] != "SAT"
    maps = [pairs for _, pairs in completed]
    for (query, pairs), scores in zip(completed, native(q, maps, rank_only=True)):
        minimum = scores["projective"]["rank"]
        assert minimum["value"] <= query["witness"]["rank_upper"]
        query["witness"]["finite_word"] = replay_rank(q, pairs, minimum)["finite_word"]
    output_name = "normal_forms_rank12.json" if extra else "normal_forms.json"
    write(output_name, {"census": census, "queries": queries, "capped": bool(capped),
                        "stopped_after_all_witnesses": bool(satisfied), "free_assignments": free,
                        "system_cap": system_cap, "nominal_systems": sum(nominal.values()),
                        "systems": sum(row["systems"] for row in census),
                        "seconds": time.monotonic() - start})


if __name__ == "__main__":
    main()
