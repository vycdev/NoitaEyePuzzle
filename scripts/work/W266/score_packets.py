"""Score anonymous registered packets, then seal decisions before grading."""

import time
from collections import Counter

from fit import check_script
from setup_w266 import (BOUNDARY, CAPS, RESULTS, SECONDS_PER_SLOT, SITES, SOURCE_WIDTH, WORK,
                        crib_offsets, load, record, save, scripts, slices, transposed, utc)


def exact_call(rows):
    possible = [row for row in rows if row["status"] in CAPS or row["status"] == "viable"]
    if len(possible) == 1 and len(possible[0]["script"]) == 1 and possible[0]["status"] == "viable":
        return possible[0]["script"][0]
    return None


def view(packet, ident, count, budget=SECONDS_PER_SLOT,
         length=SOURCE_WIDTH, center=BOUNDARY, sites=SITES):
    deadline = time.process_time() + budget
    observed = slices(packet, count)
    known = [(at, packet["word"]) for at in crib_offsets(packet, count)]
    return [{"script": script, **check_script(observed, known, packet["alphabet"], script,
                                             deadline, (ident, count), length, center, sites)}
            for script in scripts(sites)]


def infer_swap(a, b, c, known, center):
    _, (ib, word), (ic, _) = known
    if ib != ic:
        return None, "different_crib_offsets"
    fixed = set(c[:center]) | set(c[ic:ic + len(word)])
    different = next(((source, target) for source, target in zip(c, b) if source != target), None)
    if different is None:
        return None, "no_visible_swap"
    pair = tuple(sorted(different))
    if fixed.intersection(pair):
        return None, "fixed_slot_changed"
    if transposed(c[:len(b)], pair) != b:
        return None, "more_than_one_swap"
    return pair, None


def audit_swap(packet, ident, budget=SECONDS_PER_SLOT,
               length=SOURCE_WIDTH, center=BOUNDARY, sites=SITES):
    deadline = time.process_time() + budget
    a, b, c = slices(packet, 3)
    known = [(at, packet["word"]) for at in crib_offsets(packet, 3)]
    pair, excluded = infer_swap(a, b, c, known, center)
    if excluded is not None:
        return {"status": excluded}
    canonical = [a, transposed(b, pair), c]
    result = check_script(canonical, known, packet["alphabet"], (), deadline, (ident, "swap"),
                          length, center, sites)
    return {"pair": pair, **result}


def assess(packet, ident):
    begin = time.process_time()
    two = view(packet, ident, 2)
    after_two = time.process_time()
    three = view(packet, ident, 3)
    after_three = time.process_time()
    swap = audit_swap(packet, ident)
    donor_guard = two[0]["status"] not in CAPS | {"viable"}
    swap_guard = swap["status"] not in CAPS | {"viable"}
    raw_call = exact_call(three)
    return {"two": two, "three": three, "swap": swap, "two_call": exact_call(two),
            "shared_call": raw_call, "call": raw_call if donor_guard and swap_guard else None,
            "guards": {"clean_ab_excluded": donor_guard, "swap_excluded": swap_guard},
            "cpu_seconds": [after_two - begin, after_three - after_two,
                            time.process_time() - after_three]}


def main():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert record(WORK / "packets.json") == inputs["observations"]
    scores, statuses = {}, {"two": Counter(), "three": Counter(), "swap": Counter()}
    for ident, packet in load(WORK / "packets.json").items():
        row = assess(packet, ident)
        scores[ident] = row
        for stage in ("two", "three"):
            statuses[stage].update(item["status"] for item in row[stage])
        statuses["swap"][row["swap"]["status"]] += 1
    seal = {"packets": inputs["observations"],
            "decisions": save(WORK / "decisions.json", scores, compact=True),
            "statuses": statuses,
            "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "seal.json", seal)
    print(seal)


if __name__ == "__main__":
    main()
