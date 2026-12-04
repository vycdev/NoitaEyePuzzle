"""Bound exact global support on the same membership at higher ceilings."""

from math import ceil
import time

from simultaneous import exhaustive_supports, hall_search, load_support_search, physical_replay, read_sites
from projection_47 import finish, guard, invert_csv, limited, prior, read


def minimize(native, times, members, original, status, deadline):
    length = len(members)
    series = [times[x] for x in members]
    best = list(range(length))
    lower = original + 1
    upper = len(read_sites(series, best))
    result = {"length": length, "original_ceiling": original, "attempts": []}
    if status != "EXCLUDED_SELECTED_CYCLE":
        raise ValueError("This width test requires the checked failure at the starting ceiling")
    if lower > upper:
        raise ValueError("Identity origins contradict the checked starting ceiling")
    try:
        while lower < upper:
            left = guard(deadline)
            midpoint = (lower + upper) // 2
            first = exhaustive_supports(native, series, midpoint, min(25, left / 2))
            second = None
            if first["status"] != "WITNESS":
                second = hall_search(series, midpoint, min(deadline, time.process_time() + 25))
            result["attempts"].append({"ceiling": midpoint, "native": first, "literal_hall": second})
            candidate = first if second is None else second
            if candidate["status"] == "WITNESS":
                if first["status"] == "EXHAUSTED":
                    raise ValueError("Anchored enumeration missed a literal witness")
                upper = len(read_sites(series, candidate["origins"]))
                best = candidate["origins"]
                if not lower <= upper <= midpoint:
                    raise ValueError("Origin witness contradicts a checked width bound")
            elif first["status"] == candidate["status"] == "EXHAUSTED":
                lower = midpoint + 1
            else:
                result["reason"] = "At least one traversal capped at the selected midpoint."
                break
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(status="EXACT" if lower == upper else "BOUNDED", lower=lower, upper=upper,
                  best_origins=best, best_read_sites=sorted(read_sites(series, best)))
    return result


def main():
    selected = read("origins")
    already = selected["cpu_seconds"] + selected["child_cpu_seconds"]
    start, wall, deadline = limited(min(274, 294 - ceil(already)))
    native = load_support_search()
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{selected['split']}")["frame_sha256"]:
        raise ValueError("Width search changed the verified frame")
    cycles = []
    for members, cycle in zip(selected["memberships"], selected["cycles"], strict=True):
        begun = time.process_time()
        limit = min(deadline - 3, begun + 135)
        row = minimize(native, times, members, cycle["ceiling"], cycle["status"], limit)
        row["cpu_seconds"] = time.process_time() - begun
        cycles.append(row)
    lower = 10 + sum(row["lower"] for row in cycles)
    upper = 10 + sum(row["upper"] for row in cycles)
    physical = physical_replay(selected["memberships"], [row["best_origins"] for row in cycles],
                               [row["upper"] for row in cycles])
    if physical["used_counts"] != [*(row["upper"] for row in cycles), *(2,) * 5]:
        raise ValueError("Physical read-site counts differ from the width witness")
    finish("origin_width", {"status": "EXACT" if lower == upper else "BOUNDED", "split": selected["split"],
                           "lower": lower, "upper": upper, "cycles": cycles, "physical": physical,
                           "prior_origin_cpu_seconds": already}, start, wall)


if __name__ == "__main__":
    main()
