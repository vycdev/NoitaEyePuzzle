"""Count fourteen-label sets satisfying all verified necessary weight bounds."""

from argparse import ArgumentParser
from itertools import combinations, islice
import json
import math
import time

import numpy as np

from model import OUT
from run import write


def batches(candidates, values, demand):
    combinations_left = combinations(candidates, 14)
    count = 0
    while group := list(islice(combinations_left, 8192)):
        indices = np.asarray(group, dtype=np.intp)
        for coeff, lower in zip(values, demand, strict=True):
            indices = indices[coeff[indices].sum(axis=1) >= lower]
            if not len(indices):
                break
        count += len(indices)
    return count


def split_count(candidates, values, demand):
    left, right = candidates[:len(candidates) // 2], candidates[len(candidates) // 2:]
    total = 0
    for nl in range(max(0, 14 - len(right)), min(len(left), 14) + 1):
        nr = 14 - nl
        groups_left = np.asarray(list(combinations(left, nl)), dtype=np.intp)
        groups_right = np.asarray(list(combinations(right, nr)), dtype=np.intp)
        left_scores = values[:, groups_left].sum(axis=2).transpose()
        right_scores = values[:, groups_right].sum(axis=2).transpose()
        for start in range(0, len(left_scores), 64):
            combined = left_scores[start:start + 64, None, :] + right_scores[None, :, :]
            total += int(np.count_nonzero(np.all(combined >= demand, axis=2)))
    return total


def race(candidates, values, demand):
    assert len(candidates) >= 14
    amount = math.comb(len(candidates), 14)
    direct = batches(candidates, values, demand)
    replayed = split_count(candidates, values, demand)
    assert direct == replayed, (direct, replayed)
    return amount, direct


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    fixture = np.asarray([[1] * 16, [1] * 12 + [0] * 4], dtype=np.int64)
    assert race(list(range(16)), fixture, np.asarray([14, 12])) == (120, 6)
    eye = json.loads((OUT / "weights_eye.json").read_text())["strict"]
    checked = json.loads((OUT / "replay_weights.json").read_text())["rows"][0]["data"]
    assert checked["strict"]["bound"] >= 38
    tight = json.loads((OUT / "relaxed_tight.json").read_text())["decisions"]["3"]
    replayed = json.loads((OUT / "replay_tight.json").read_text())["rows"][0]["data"]
    assert len(replayed["weight_cuts"]["3"]) == len(tight["weight_cuts"])
    certs = [eye, *tight["weight_cuts"]]
    values = np.asarray([cert["weights"] for cert in certs], dtype=np.int64)
    demand = np.asarray([cert["total"] - 24 * cert["max_strict"] for cert in certs], dtype=np.int64)
    base = values[0]
    ranked = sorted(range(len(base)), key=lambda a: (-int(base[a]), a))
    possible = [a for a in range(len(base))
                if int(base[a]) + sum(int(base[b]) for b in [v for v in ranked if v != a][:13]) >= demand[0]]
    menu, survivors = race(possible, values, demand)
    elapsed = round(time.process_time() - start, 6)
    receipt = {"utc": args.utc, "eligible_labels": possible, "tested_subsets": menu,
               "weight_conditions": len(certs), "surviving_subsets": survivors,
               "independent_count": survivors, "cpu_seconds": elapsed}
    write("weight_subsets_eye", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
