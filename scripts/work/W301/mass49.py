"""Try single-label transfers before a complete exact first-five mass-49 decision."""
from itertools import product
import time

from decision_runner import OUT, menu_paths, read_json, records, save, utc, witness
from followups import inputs, memberships


def run():
    start = time.process_time()
    arm = "first5"
    old = read_json(OUT / "first5_mass50.json")["replay_witness"]
    partition = [tuple(row["bag"]) for row in old["witness"]]
    routes, groups, cuts = inputs(arm)
    strict = set(records(menu_paths(arm, "csv", 1)))
    # Any subset of a witnessed broad-legal bag is broad-legal. Witness replay
    # checks the shortened bag again, along with genuine strict failure.
    good = [i for i, bag in enumerate(partition) if bag in strict and len(bag) < 5]
    broad = [i for i, bag in enumerate(partition) if bag not in strict]
    attempts = 0
    for i, j in product(broad, good):
        remove, extend = partition[i], partition[j]
        for a in remove:
            attempts += 1
            small = tuple(x for x in remove if x != a)
            large = tuple(sorted((*extend, a)))
            if small in strict or large not in strict:
                continue
            trial = partition.copy()
            trial[i], trial[j] = small, large
            verified = witness(routes, groups, trial, strict, 27, 10)
            assert verified["exceptions"] == 10
            assert sum(len(row["bag"]) for row in verified["witness"] if row["lead"] == 2) == 49
            report = {"utc": utc(), "decision": "YES", "charge": 49, "attempts": attempts,
                      "transfer": [a, remove, extend], "replay_witness": verified,
                      "python_cpu": time.process_time() - start}
            save("first5_mass49_transfer", report)
            print("mass 49 direct transfer", attempts, flush=True)
            return
    save("first5_mass49_transfer", {"utc": utc(), "attempts": attempts, "decision": "UNKNOWN",
                                   "python_cpu": time.process_time() - start})
    name = "first5_mass49"
    result = memberships(name, arm, 83, 27, 10, cuts, ["mass", 49, 49], routes, groups, 45, 45)
    save(name, result)
    print("mass 49 complete search", result["decision"], result["search_cpu"], flush=True)


if __name__ == "__main__":
    run()
