"""Exhaustive physical allocations for a nine-moving-card clock-reset toy."""

from itertools import permutations
from random import Random
import time

from engine import BULK, RESULTS, Budget, Decision, Native, caps_at, cpu, save, utc
from packets import emit, require
from physical import invert_physical, permutation, sites_used

PART = (2, 3, 4)
HOLD = 9
CYCLES = ((0, 1), (2, 3, 4), (5, 6, 7, 8))


def physical_orders():
    for order in permutations(range(HOLD)):
        a, b, c = order[:2], order[2:5], order[5:]
        if a[0] == min(a) and b[0] == min(b) and c[0] == min(c):
            yield a, b, c


def oracle(wire):
    occupancies = set()
    count = 0
    for order in physical_orders():
        selectors = invert_physical(wire, order, "clock", HOLD)
        require(selectors is not None, "Toy order hit a held-card conflict")
        occupancies.add(sites_used(selectors, order))
        count += 1
    require(count == 15120, "Toy physical-order census missed a rotation class")
    return occupancies, count


def fixture(short_single):
    move, _ = permutation(CYCLES, HOLD)
    tape = []
    for origin in range(HOLD):
        if short_single and origin == 1:
            continue
        site = origin
        row = []
        for _ in range(12):
            row.append(site)
            if not (short_single and origin == 0):
                site = move[site]
        tape.append((tuple(row),))
    return emit(tuple(tape), CYCLES, "clock", HOLD)


def random_ragged(seed):
    rng = Random(seed)
    for _ in range(256):
        tape = tuple(tuple(tuple(rng.choice(range(9)) for _ in range(length)) for length in (4, 7, 3))
                     for _ in range(3))
        wire = emit(tape, CYCLES, "clock", HOLD)
        if {v for panel in wire for row in panel for v in row} == set(range(10)):
            return wire
    raise ValueError("Toy occupancy draw capped")


def qualify(native):
    wall, t0, start = time.monotonic(), cpu(), utc()
    budget = Budget(12, 45)
    budget.allocate(12, 45)
    tested = []
    instances = [("over_capacity", fixture(False)), ("one_site_short", fixture(True))]
    instances.extend((f"ragged_{seed}", random_ragged(seed)) for seed in range(39601, 39605))
    for name, wire in instances:
        minima, order_count = budget.measure("replay", oracle, wire)
        minimum = min(map(sum, minima))
        decision = Decision(native, budget, BULK / f"toy_{name}", wire, hold=HOLD, partition=PART)
        counts = {"FEASIBLE": 0, "EXCLUDED": 0}
        for target in range(1, HOLD + 1):
            for singles in range(2):
                for a, b in caps_at(target, 3, 4, 1, singles):
                    expected = any(x <= a and y <= b and short <= 2 - singles for short, x, y in minima)
                    status = (decision.split((a, b), singles)["status"] if singles <= decision.singles
                              else "EXCLUDED")
                    require(status == ("FEASIBLE" if expected else "EXCLUDED"),
                            f"Toy split differs at {name}/{target}/{a}/{b}/{singles}: {status}")
                    counts[status] += 1
        tested.append(dict(case=name, orders=order_count, counts=counts, exact_minimum=minimum,
                           native_joint_negatives=sum(row.get("replay_status") == 0
                                                      for row in decision.joins.values()),
                           possible_widths=sorted(minima)))
        if name == "over_capacity":
            require(minimum == 9 and decision.decide(8)["status"] == "EXCLUDED"
                    and decision.decide(9)["status"] == "FEASIBLE", "Over-capacity toy did not straddle")
        if name == "one_site_short":
            require(minimum == 8 and decision.decide(8)["status"] == "FEASIBLE"
                    and decision.decide(7)["status"] == "EXCLUDED", "Single-site parity toy did not straddle")
    results = dict(start_utc=start, end_utc=utc(), wall_seconds=time.monotonic() - wall,
                   aggregate_cpu_seconds=cpu() - t0, cpu_seconds=budget.spent, trials=tested)
    save(RESULTS / "qualification.json", results)
    print(f"qualified {sum(r['orders'] for r in tested)} physical orders", flush=True)
    return results


if __name__ == "__main__":
    qualify(Native.compile())
