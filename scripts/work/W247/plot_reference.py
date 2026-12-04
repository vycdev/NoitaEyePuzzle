"""Export disjoint-window plot references under iid and iid no-double words."""

import csv
import json
from collections import Counter
from functools import lru_cache
from itertools import product
from math import comb, prod
from time import perf_counter

import replay
from screen import OUT, uniform_probability, write_json


@lru_cache(maxsize=None)
def stirling(n, k):
    if n == k == 0:
        return 1
    if k <= 0 or k > n:
        return 0
    return k * stirling(n - 1, k) + stirling(n - 1, k - 1)


def no_double_probability(width, q):
    complete, qualifying = 0, 0
    for kinds in range(1, min(width, q) + 1):
        partitions = stirling(width - 1, kinds - 1)
        variants = prod(range(q - kinds + 1, q + 1))
        complete += partitions * variants ** 2
        if width - kinds >= 3:
            # A sole repeated class uses w-k+1 nonconsecutive cells. Compress
            # away one gap after each chosen cell except the last.
            isolated_class = comb(kinds, width - kinds + 1)
            qualifying += (partitions - isolated_class) * variants ** 2
    return complete, qualifying, (q * (q - 1) ** (width - 1)) ** 2


def oracle():
    cases = 0
    for q, width in product(range(2, 5), range(1, 8)):
        counts = {False: Counter(), True: Counter()}
        for word in product(range(q), repeat=width):
            eq = frozenset(replay.equality_set(word))
            metric = tuple(replay.repeated_metrics(word, eq))
            counts[False][eq, metric] += 1
            if replay.no_double(word):
                counts[True][eq, metric] += 1
        for no_double, group_counts in counts.items():
            full = sum(count ** 2 for count in group_counts.values())
            rich = sum(count ** 2 for (_, (links, labels)), count in group_counts.items()
                       if links >= 3 and labels >= 2)
            den = sum(group_counts.values()) ** 2
            formula = no_double_probability if no_double else uniform_probability
            assert (full, rich, den) == formula(width, q)
            cases += 1
    return cases


def main():
    start = perf_counter()
    oracle_cases = oracle()
    source = json.loads((OUT / "eyes.json").read_text(encoding="utf-8"))["uniform"]
    rows = []
    for observed in source:
        width = observed["width"]
        n = observed["eligible_exposures"]
        all_no_double, rich_no_double, total = no_double_probability(width, 83)
        rows.append(dict(width=width, exposed=n,
                         iid_all=observed["all_probability"], iid_rich=observed["rich_probability"],
                         no_double_all=all_no_double / total, no_double_rich=rich_no_double / total))
    path = OUT / "plot_reference.csv"
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    totals = {name: dict(full=sum(9 * row[name] for row in rows), exposed=sum(row["exposed"] * row[name] for row in rows))
              for name in ("iid_all", "iid_rich", "no_double_all", "no_double_rich")}
    result = dict(oracle_cases=oracle_cases, totals=totals, seconds=perf_counter() - start)
    write_json(OUT / "plot_reference.json", result)
    print(result)


if __name__ == "__main__":
    main()
