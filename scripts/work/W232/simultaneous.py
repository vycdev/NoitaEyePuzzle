"""Test global read-site supports for the first verified W232 membership."""

from collections import Counter
import csv
import ctypes
from itertools import permutations
from math import comb
import random
import subprocess
import time

from projection_47 import (BULK, LENGTHS, MENU, RESULTS, ROOT, SEED, SURVIVOR,
                           finish, five, guard, invert_csv, limited, prior, read)


def load_support_search():
    source = ROOT / "scripts/work/W232/supports.cpp"
    target = BULK / "supports.dylib"
    subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(target)], check=True)
    routine = ctypes.CDLL(str(target)).enumerate_supports
    routine.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint64),
                        ctypes.c_double, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_uint64)]
    routine.restype = ctypes.c_int
    return routine


def read_sites(ticks, origins):
    length = len(ticks)
    if sorted(origins) != list(range(length)):
        raise ValueError("Origin assignments must be one full permutation")
    return {((tick + origin) % length) for demand, origin in zip(ticks, origins, strict=True)
            for tick in demand}


def choose_anchor(ticks):
    return min(range(len(ticks)), key=lambda label: (-len({t % len(ticks) for t in ticks[label]}), label))


def exhaustive_supports(routine, ticks, ceiling, seconds):
    length = len(ticks)
    anchor = choose_anchor(ticks)
    residues = [{t % length for t in demand} for demand in ticks]
    packed = (ctypes.c_uint64 * length)(*(sum(1 << t for t in row) for row in residues))
    origins = (ctypes.c_int * length)()
    stats = (ctypes.c_uint64 * 2)()
    code = routine(length, ceiling, anchor, packed, seconds, origins, stats)
    fixed = len(residues[anchor])
    expected = comb(length - fixed, ceiling - fixed) if ceiling >= fixed else 0
    status = {1: "WITNESS", 0: "EXHAUSTED", -1: "UNKNOWN"}[code]
    row = {"status": status, "anchor_index": anchor, "anchor_residues": fixed,
           "supports_examined": stats[0], "supports_with_all_labels": stats[1],
           "possible_supports": expected}
    if code == 0 and stats[0] != expected:
        raise ValueError("Support enumeration count differs from the anchored support menu")
    if code == 1:
        proposed = list(origins)
        used = read_sites(ticks, proposed)
        if len(used) > ceiling or proposed[anchor] != 0:
            raise ValueError("Native support witness failed direct tick replay")
        row.update(origins=proposed, used_sites=sorted(used))
    return row


def hall_search(ticks, ceiling, deadline):
    """Branch on additions forced by a Hall-deficient label set."""
    length = len(ticks)
    anchor = choose_anchor(ticks)
    placed = [[frozenset((tick + origin) % length for tick in demand) for origin in range(length)]
              for demand in ticks]
    choices = [(0,) if label == anchor else tuple(range(1, length)) for label in range(length)]
    searched = set()
    counts = Counter()
    initial = placed[anchor][0]
    root = {}

    def assign(support):
        domains = [[origin for origin in choices[label] if placed[label][origin] <= support]
                   for label in range(length)]
        owners = {}
        for label in sorted(range(length), key=lambda x: (len(domains[x]), x)):
            visited_sites = set()
            visited_labels = set()

            def augment(current):
                visited_labels.add(current)
                for origin in domains[current]:
                    if origin in visited_sites:
                        continue
                    visited_sites.add(origin)
                    if origin not in owners or augment(owners[origin]):
                        owners[origin] = current
                        return True
                return False

            if not augment(label):
                if len(visited_sites) >= len(visited_labels) or visited_sites != set().union(
                    *(domains[x] for x in visited_labels)
                ):
                    raise ValueError("Matching failure did not produce a valid Hall deficiency")
                return None, visited_labels, visited_sites
        assignment = [-1] * length
        for origin, label in owners.items():
            assignment[label] = origin
        return assignment, None, None

    def visit(support):
        guard(deadline, "Hall replay CPU cap")
        if support in searched:
            counts["reused_states"] += 1
            return None
        if len(searched) == 250_000:
            raise TimeoutError("Hall replay state cap")
        searched.add(support)
        counts["support_states"] += 1
        assignment, labels, sites = assign(support)
        if assignment is not None:
            return assignment
        additions = {placed[label][origin] - support
                     for label in labels for origin in choices[label]
                     if origin not in sites and len(placed[label][origin] | support) <= ceiling}
        if frozenset() in additions:
            raise ValueError("Hall deficiency missed a currently available origin")
        minimum = []
        for extra in sorted(additions, key=lambda x: (len(x), sorted(x))):
            if not any(smaller <= extra for smaller in minimum):
                minimum.append(extra)
        if support == initial:
            root.update(labels=len(labels), sites=len(sites), distinct_additions=len(additions),
                        minimal_additions=len(minimum))
        if not minimum:
            counts["terminal_deficiencies"] += 1
        for extra in minimum:
            result = visit(support | extra)
            if result is not None:
                return result
        return None

    if len(initial) > ceiling:
        return {"status": "EXHAUSTED", "singleton_width": len(initial)}
    try:
        solution = visit(initial)
    except TimeoutError as error:
        return {"status": "UNKNOWN", "reason": str(error), "root": root, **counts}
    row = {"status": "EXHAUSTED" if solution is None else "WITNESS", "root": root, **counts}
    if solution is not None:
        use = read_sites(ticks, solution)
        if len(use) > ceiling or solution[anchor] != 0:
            raise ValueError("Hall search witness failed literal tick checks")
        row.update(origins=solution, used_sites=sorted(use))
    return row


def origin_controls(native, deadline, alternate=None):
    archived = read("prepare")["competition_toy"]
    ticks = [{0, 1}] * 7 + [{2}, {3}, {4}]
    instances = []
    for members, support in zip(archived["supplied_memberships"], archived["supports"], strict=True):
        series = [ticks[label] for label in members]
        if read_sites(series, archived["origins"]) != set(support):
            raise ValueError("Known tiny placement changed before origin qualification")
        instances.append((series, len(support)))
    rng = random.Random(SEED)
    for length in (7, 8):
        # Consume the same additional random schedule draws as W192's qualification.
        for _ in range(8):
            series, _, given, support, _ = five.control_packet(length, rng)
            if read_sites(series, [given[x] for x in range(length)]) != support:
                raise ValueError("Known supplied order does not use its stated sites")
            instances.append((series, 6))
            for _ in range(length):
                rng.sample(range(2 * length), rng.randrange(1, length))
    counts = Counter()
    for series, expected in instances:
        length = len(series)
        exact = min(len(read_sites(series, (0, *tail))) for tail in permutations(range(1, length)))
        if exact != expected:
            raise ValueError(f"Tiny exact minimum {exact} differs from supplied minimum {expected}")
        for ceiling in (exact - 1, exact):
            want = "WITNESS" if ceiling == exact else "EXHAUSTED"
            first = exhaustive_supports(native, series, ceiling, min(5, guard(deadline)))
            second = hall_search(series, ceiling, deadline)
            if first["status"] != want or second["status"] != want:
                raise ValueError("Origin engines differ from exhaustive independent origin permutations")
            if alternate is not None and alternate(series, ceiling, min(5, guard(deadline)))["status"] != want:
                raise ValueError("Alternate origin traversal differs from exhaustive permutations")
            counts[str(length)] += 1
    return {"seed": SEED, "exact_packets": len(instances), "threshold_comparisons": dict(counts)}


def physical_replay(members, origins, ceilings):
    hold = 66
    short_labels = sorted(set(range(83)).difference({hold}, *members))
    if len(short_labels) != 10:
        raise ValueError("Unexpected short-cycle label count")
    cycles = [[-1] * length for length in LENGTHS]
    for cycle, labels, offsets in zip(cycles, members, origins, strict=True):
        for label, offset in zip(labels, offsets, strict=True):
            cycle[offset] = label
    cycles.extend(short_labels[i:i + 2] for i in range(0, 10, 2))
    if sorted(x for cycle in cycles for x in cycle) != sorted(set(range(83)) - {hold}):
        raise ValueError("Cycles do not partition the nonheld addresses")
    location = {site: (index, offset) for index, cycle in enumerate(cycles)
                for offset, site in enumerate(cycle)}
    advance = {hold: hold}
    for cycle in cycles:
        advance.update(zip(cycle, cycle[1:] + cycle[:1], strict=True))
    panels = {f"{side}{ordinal}": [] for ordinal in range(1, 5) for side in ("east", "west")}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            if record["message"] in panels:
                panel = panels[record["message"]]
                if int(record["index"]) != len(panel):
                    raise ValueError("CSV panel index is not contiguous")
                panel.append(int(record["digits_base5"], 5))
    used = [set() for _ in cycles]
    events = 0
    for panel in panels.values():
        if panel[1] != hold:
            raise ValueError("Physical replay changed the common opening card")
        frame = list(range(83))
        deck = list(range(83))
        for tick, card in enumerate(panel[2:]):
            label = frame.index(card)
            cycle_index, offset = location[label]
            cycle = cycles[cycle_index]
            site = cycle[(offset + tick) % len(cycle)]
            if deck[site] != card:
                raise ValueError("Physical swap and advance failed to re-emit the glyph")
            frame[hold], frame[label] = frame[label], frame[hold]
            deck[hold], deck[site] = deck[site], deck[hold]
            advanced = [None] * 83
            for address, occupant in enumerate(deck):
                advanced[advance[address]] = occupant
            deck = advanced
            used[cycle_index].add(site)
            events += 1
    if events != 906 or any(len(sites) > cap for sites, cap in zip(used, (*ceilings, *(2,) * 5), strict=True)):
        raise ValueError("Physical replay changed the frame or exceeded a cycle ceiling")
    return {"events": events, "used_counts": [len(sites) for sites in used],
            "cycles_sha256": prior.digest(cycles), "short_cycles": cycles[2:]}


def run():
    start, wall, deadline = limited(296)
    native = load_support_search()
    result = {"status": "UNKNOWN", "controls": origin_controls(native, deadline), "cycles": []}
    for index in range(len(MENU)):
        path = RESULTS / f"audit_{index}.json"
        if path.is_file() and read(f"audit_{index}")["status"] == SURVIVOR:
            break
    else:
        raise ValueError("No verified projection membership for simultaneous origins")
    times, _ = invert_csv()
    audit = read(f"audit_{index}")
    if prior.times_digest(times) != audit["frame_sha256"]:
        raise ValueError("Origin-stage clock differs from literal membership replay")
    result.update(split=index, ceilings=[10, *MENU[index]], memberships=audit["witness"])
    accepted = []
    for group, (members, budget) in enumerate(zip(audit["witness"], MENU[index], strict=True)):
        group_start = time.process_time()
        ticks = [times[x] for x in members]
        first = exhaustive_supports(native, ticks, budget, min(60, guard(deadline)))
        second = hall_search(ticks, budget, min(deadline, group_start + 135, time.process_time() + 75))
        if {first["status"], second["status"]} == {"WITNESS", "EXHAUSTED"}:
            raise ValueError("Independent origin searches disagree")
        placement = next((row["origins"] for row in (first, second) if "origins" in row), None)
        status = "WITNESS" if placement is not None else "UNKNOWN"
        if first["status"] == second["status"] == "EXHAUSTED":
            status = "EXCLUDED_SELECTED_CYCLE"
        accepted.append(placement)
        result["cycles"].append({"length": LENGTHS[group], "ceiling": budget, "status": status,
                                 "anchor_label": members[choose_anchor(ticks)],
                                 "native": first, "literal_hall": second,
                                 "cpu_seconds": time.process_time() - group_start})
    if all(row["status"] == "WITNESS" for row in result["cycles"]):
        result.update(status="COMPATIBLE_SUFFIX_WITNESS",
                      physical=physical_replay(audit["witness"], accepted, MENU[index]))
    elif any(row["status"] == "EXCLUDED_SELECTED_CYCLE" for row in result["cycles"]):
        result["status"] = "EXCLUDED_SELECTED_MEMBERSHIP"
    guard(deadline)
    finish("origins", result, start, wall)


if __name__ == "__main__":
    run()
