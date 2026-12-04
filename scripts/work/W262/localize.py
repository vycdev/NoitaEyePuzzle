"""Find minimal atlas crops and prove their minimum positive-shift supports."""

from collections import Counter, defaultdict, deque
from itertools import combinations
from time import perf_counter, process_time

from replay import add_row, offset_rows, pairwise_periods, reduce_row
from screen import checked_result, load_atlas, write_report
from solver import CpuLimit, check_limit, period_components


def forced_absences(length, selected, absences):
    components = period_components(length, selected)
    return tuple(p for p in absences
                 if all(components[i] == components[i + p] for i in range(length - p - 1)))


def replay_forced_absences(length, selected, absences):
    equations = {}
    for p in selected:
        for row in offset_rows(length, p):
            add_row(row, equations)
    return tuple(p for p in absences
                 if all(reduce_row(row, equations) == 0 for row in offset_rows(length, p)))


def support_paths(length, selected, absent):
    neighbors = defaultdict(list)
    for p in selected:
        for i in range(length - p - 1):
            neighbors[i].append(i + p)
            neighbors[i + p].append(i)
    paths = []
    for i in range(length - absent - 1):
        end = i + absent
        previous = {i: None}
        pending = deque([i])
        while end not in previous:
            cell = pending.popleft()
            for neighbor in neighbors[cell]:
                if neighbor not in previous:
                    previous[neighbor] = cell
                    pending.append(neighbor)
        path = [end]
        while path[-1] != i:
            path.append(previous[path[-1]])
        path.reverse()
        assert all(abs(a - b) in selected for a, b in zip(path, path[1:]))
        paths.append(path)
    return paths


def minimal_support(length, periods, deadline):
    absences = tuple(sorted(set(range(1, length)) - set(periods)))
    subsets = 0
    full = forced_absences(length, periods, absences)
    assert full and full == replay_forced_absences(length, periods, absences)
    for size in range(len(periods) + 1):
        found = []
        for selected in combinations(periods, size):
            check_limit(deadline)
            subsets += 1
            forced = forced_absences(length, selected, absences)
            assert forced == replay_forced_absences(length, selected, absences)
            if forced:
                found.append({"positive_shifts": selected,
                              "negative_shifts": forced,
                              "paths": {p: support_paths(length, selected, p) for p in forced}})
        if found:
            return {"checked_subsets": subsets, "smallest_support_size": size,
                    "all_forced_absences": full, "minimum_supports": found}
    raise AssertionError((length, periods))


def crop_locations(entry, start, end, bodies, periods):
    records = []
    for leg in entry["legs"]:
        left = leg["start"] + start
        right = leg["start"] + end
        assert pairwise_periods(bodies[leg["body"]][left:right]) == periods
        records.append({**leg, "start": left, "end": right})
    return records


def intervals(n):
    for length in range(2, n):
        for start in range(n - length + 1):
            yield start, start + length
    yield 0, n


def localize(entries, bodies):
    results = []
    for entry in entries:
        cpu = process_time()
        deadline = cpu + 90
        word = entry["signature"]
        counts = Counter()
        failures = []
        minimal = []
        unresolved = []
        full = None
        for start, end in intervals(len(word)):
            try:
                result = checked_result(word[start:end], deadline)
                row = None
                if result["status"] == "UNSAT":
                    row = {"start": start, "end": end, **result,
                           "legs": crop_locations(entry, start, end, bodies, result["periods"])}
                check_limit(deadline)
            except CpuLimit:
                unresolved.append((start, end))
                continue
            if end - start == len(word):
                full = result
            if row:
                if not any(start <= prior["start"] and prior["end"] <= end for prior in minimal):
                    minimal.append(row)
                failures.append(row)
            counts[result["status"]] += 1
        for row in minimal + [row for row in failures if row["end"] - row["start"] == len(word)
                              and row not in minimal]:
            try:
                row["minimum_support"] = minimal_support(row["end"] - row["start"], row["periods"], deadline)
            except CpuLimit:
                row["minimum_support"] = "UNKNOWN"
        results.append({"id": entry["id"], "length": len(word), "checked": counts, "full": full,
                        "failures": failures, "inclusion_minimal": [(row["start"], row["end"]) for row in minimal],
                        "unresolved": unresolved, "cpu_seconds": process_time() - cpu})
    return results


def main():
    start = perf_counter()
    entries, bodies = load_atlas()
    rows = localize(entries, bodies)
    report = {"rows": rows, "wall_seconds": perf_counter() - start}
    write_report("localization.json", report, compact=True)
    for row in rows:
        print(row["id"], row["checked"], "unknown", len(row["unresolved"]),
              "minimums", row["inclusion_minimal"], "CPU seconds", row["cpu_seconds"])


if __name__ == "__main__":
    main()
