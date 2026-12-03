"""Replay the complete W153 menus and price every admissible corruption center."""

import argparse
from functools import lru_cache
from itertools import combinations, product
import resource
import signal
import subprocess
from time import perf_counter

from screen import (
    ANSWERS, ARMS, CPU_LIMIT, GENERATED, RESULTS, census_input, consensus,
    cpu_seconds, digest, dump, independent_menu, load, physical_replay,
    verified_inputs, with_right,
)


ENGINE = GENERATED / "forward_search"
RECOUNT = RESULTS / "recount.json"
SENSITIVITY = RESULTS / "sensitivity.json"
STRESS = GENERATED / "sensitivity.json"


def remaining_cpu(audited, *prior):
    used = audited["trial_cpu_seconds"] + sum(load(path)["cpu_seconds"] for path in prior)
    if used >= CPU_LIMIT:
        raise TimeoutError("combined W153 CPU budget exhausted")
    return CPU_LIMIT - used


def check_cpu(started_cpu, budget):
    seconds = cpu_seconds() - started_cpu
    if seconds >= budget:
        raise TimeoutError("combined W153 CPU budget exhausted")
    return seconds


def repair_width(entry):
    return 20 if entry["q"] == 83 else 5


def run_engine(packets, remaining, anchor=False):
    def cap_child():
        limit = int(remaining)
        if limit < 1:
            raise TimeoutError("combined W153 CPU deadline")
        resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))

    text = "".join(f"{repair_width(entry)} {radius} " + census_input([entry])
                   for entry, radius in packets)
    command = [ENGINE, "--anchor"] if anchor else [ENGINE]
    child = subprocess.run(command, input=text, text=True, capture_output=True,
                           check=True, preexec_fn=cap_child)
    lines = iter(child.stdout.splitlines())
    for entry, _ in packets:
        right = entry["windows"][1]
        width = repair_width(entry)
        cutoff_count = len(right["seen"]) - width + 1
        horizon = 6 if entry["q"] == 83 else 3
        size, models = map(int, next(lines).split())
        fits = {}
        for _ in range(size):
            prefix, *values = next(lines).split()
            values = list(map(int, values))
            assert len(prefix) == width and len(values) == cutoff_count + 2 * horizon + 5
            actions = tuple(map(int, prefix)) + tuple(right["actions"][width:])
            counts = values[:cutoff_count]
            floor = values[cutoff_count:cutoff_count + horizon]
            target = values[cutoff_count + horizon:cutoff_count + 2 * horizon]
            fits[actions] = {
                "counts": counts, "left": models,
                "forecasts": [[name if name >= 0 else None for name in forecast]
                              for forecast in (floor, target)],
                "selectors": values[-5:-1], "right_reset": values[-1],
            }
        assert len(fits) == size
        yield fits
    assert next(lines, None) is None


def recount():
    entries, rows, audit = verified_inputs()
    budget = remaining_cpu(audit)
    started_cpu, started_wall = cpu_seconds(), perf_counter()
    counts = {q: {"branches": 0, "survivors": 0, "census_counts": 0} for q in (5, 83)}
    checked = {(ident, length, index): int(row.split()[0])
               for ident, length, index, row in audit["census"]}
    packets = [(entry, 2) for entry in entries]
    fitted_packets = list(run_engine(packets, budget))
    for entry, fits in zip(entries, fitted_packets):
        q = entry["q"]
        left, right = entry["windows"]
        width, target = len(left["seen"]), len(right["seen"])
        menu = independent_menu(right["actions"], width)
        assert fits.keys() <= set(menu)
        for pass_index, length in enumerate((width, target)):
            row = rows[entry["case"]][str(length)]
            inferred = []
            forecasts = []
            for index, actions in enumerate(menu):
                fit = fits.get(actions)
                count = fit["counts"][length - width] if fit else 0
                sampled = checked.get((entry["case"], length, index))
                if sampled is not None:
                    assert count == sampled, (entry["case"], length, index, count, sampled)
                    counts[q]["census_counts"] += 1
                inferred.append("1" if count else "0")
                if count:
                    independent = fit["forecasts"][pass_index]
                    expected = row["survivors"][str(index)]["right_forecasts"][target - length:]
                    assert independent == expected, (entry["case"], length, index, fit, expected)
                    forecasts.append(independent)
            assert "".join(inferred) == row["feasibility"], (entry["case"], length)
            assert consensus(forecasts, len(row["pooled"])) == row["pooled"]
            counts[q]["branches"] += len(menu)
            counts[q]["survivors"] += len(forecasts)
    dump(RECOUNT, {
        "counts": counts, "seal": audit["seal"],
        "cpu_seconds": check_cpu(started_cpu, budget),
        "wall_seconds": perf_counter() - started_wall,
    })
    print(f"Whole-menu forward replay agrees: {counts}.", flush=True)


def pack(actions):
    return sum(action << (2 * i) for i, action in enumerate(actions))


@lru_cache(maxsize=None)
def edit_masks(width, distance):
    return tuple(
        sum(xor << (2 * site) for site, xor in zip(sites, symbols))
        for sites in combinations(range(width), distance)
        for symbols in product(range(1, 4), repeat=distance)
    )


def all_centers(width, radius):
    return tuple(mask for distance in range(radius + 1) for mask in edit_masks(width, distance))


def physical_certificate(entry, actions, fit):
    q, slopes = entry["q"], entry["slopes"]
    left, right = entry["windows"]
    width = repair_width(entry)
    left_length = len(left["seen"])
    cutoff = max(i + width for i, count in enumerate(fit["counts"]) if count)
    selectors = fit["selectors"]
    assert len(set(selectors)) == 4 and all(0 < selector < q for selector in selectors)
    left_reset = (-selectors[left["actions"][0]]) % q
    right_reset = fit["right_reset"]
    assert 0 <= right_reset < q
    blank_chart = list(range(q))
    left_coords = physical_replay(q, slopes, selectors, blank_chart, left["actions"], left_reset)
    right_coords = physical_replay(q, slopes, selectors, blank_chart, actions, right_reset)
    observed = [*left["seen"], *right["seen"][:cutoff]]
    coords = [*left_coords[:left_length], *right_coords[:cutoff]]
    chart = dict(zip(observed, coords))
    assert len(set(chart.values())) == len(chart) and all(chart[g] == x for g, x in zip(observed, coords))
    assert [chart[name] for name in left["seen"][:2]] == [0, 1]
    chart.update(zip(sorted(set(range(q)) - chart.keys()), sorted(set(range(q)) - set(chart.values()))))
    full_chart = [chart[glyph] for glyph in range(q)]
    assert physical_replay(q, slopes, selectors, full_chart, left["actions"], left_reset)[:left_length] == left["seen"]
    assert physical_replay(q, slopes, selectors, full_chart, actions, right_reset)[:cutoff] == right["seen"][:cutoff]
    return cutoff


def center_profile(width, deepest, truth):
    """Track the two deepest wrong-candidate lifetimes for each center."""
    shifts = all_centers(width, 2)
    distances = {mask: distance for distance in range(4) for mask in edit_masks(width, distance)}
    best = {mask: (0, 0) for mask in distances}
    for actions, cutoff in deepest.items():
        difference = pack(actions[:width]) ^ truth
        if difference == 0:
            continue
        for shift in shifts:
            center = difference ^ shift
            if center not in best:
                continue
            first, second = best[center]
            if cutoff >= first:
                best[center] = cutoff, first
            elif cutoff > second:
                best[center] = first, cutoff
    return best, distances


def tiny_center_recount(width, deepest, actual, profile, distances):
    for prefix in product(range(4), repeat=width):
        center = pack(prefix) ^ pack(actual[:width])
        distance = sum(a != b for a, b in zip(prefix, actual))
        if distance > 3:
            continue
        assert distances[center] == distance
        lifetimes = sorted((cutoff for actions, cutoff in deepest.items()
                            if actions != tuple(actual) and
                            sum(a != b for a, b in zip(prefix, actions)) <= 2), reverse=True)
        assert tuple((lifetimes + [0, 0])[:2]) == profile[center]
    return len(profile)


def disclosure_table(profile, distances, low, high):
    table = {}
    for length in range(low, high + 1):
        row = [[0, 0] for _ in range(4)]
        for center, (first, second) in profile.items():
            arm = distances[center]
            row[arm][0] += first < length  # Correct uniqueness for 0–2, exclusion for 3.
            row[arm][1] += arm == 3 and second < length <= first
        table[length] = {arm: {"correct_unique_or_excluded": num, "wrong_unique": wrong}
                         for arm, (num, wrong) in zip(ARMS, row)}
    return table


def sample_replay(cases, entries, rows, fits, width, target):
    for detail in cases.values():
        ident = detail["id"]
        right = entries[ident]["windows"][1]["actions"]
        menu = independent_menu(right, width)
        for length in (width, target):
            saved = rows[ident][str(length)]["feasibility"]
            bits = "".join("1" if candidate in fits and fits[candidate]["counts"][length - width]
                           else "0" for candidate in menu)
            assert bits == saved, (ident, length)


def aggregate(cases):
    result = {}
    for length in range(20, 33):
        result[length] = {}
        for arm, n in zip(ARMS, (1, 60, 1710, 30780)):
            rows = [case["table"][length][arm] for case in cases]
            result[length][arm] = {
                "per_packet_all": sum(row["correct_unique_or_excluded"] == n for row in rows),
                "correct_unique_or_excluded": sum(row["correct_unique_or_excluded"] for row in rows),
                "wrong_unique": sum(row["wrong_unique"] for row in rows),
                "centers": n * len(rows),
            }
    return result


def stress(anchor, prior_stress_seconds):
    public, rows, audited = verified_inputs()
    entries = {entry["case"]: entry for entry in public}
    budget = remaining_cpu(audited, RECOUNT) - prior_stress_seconds
    started_cpu, started_wall = cpu_seconds(), perf_counter()
    answers = load(ANSWERS)
    packets, cases = [], []
    for name, actual in answers.items():
        clean = entries[actual["packet_ids"]["clean"]["id"]]
        left, right = clean["windows"]
        assert [left["actions"], right["actions"]] == actual["actions"]
        expanded = with_right(clean, right["actions"], len(right["seen"]))
        expanded["windows"][1]["seen"] = actual["emissions"][1]
        packets.append((expanded, 5))
        cases.append((name, actual))
    summary, raw = [], {}
    tiny_checks = certificates = 0
    for (name, actual), (entry, radius) in zip(cases, packets):
        remaining = budget - check_cpu(started_cpu, budget)
        fits, = run_engine([(entry, radius)], remaining, anchor)
        left, right = entry["windows"]
        width, length = len(left["seen"]), len(right["seen"])
        expected = tuple(actual["actions"][1])
        assert fits[expected]["counts"][-1]
        deepest = {actions: physical_certificate(entry, actions, fit) for actions, fit in fits.items()}
        certificates += len(deepest)
        sample_replay(actual["packet_ids"], entries, rows, fits, width, 26 if entry["q"] == 83 else 7)
        profile, distances = center_profile(width, deepest, pack(expected[:width]))
        if entry["q"] == 5:
            tiny_checks += tiny_center_recount(width, deepest, expected, profile, distances)
        else:
            alternatives = [(actions, cutoff) for actions, cutoff in deepest.items() if actions != expected]
            deepest_wrong = max((cutoff for _, cutoff in alternatives), default=None)
            example = next((actions for actions, cutoff in alternatives if cutoff == deepest_wrong), None)
            summary.append({
                "case": name, "left_models": fits[expected]["left"],
                "truth_support": fits[expected]["counts"], "feasible_at_20": len(fits),
                "deepest_wrong": deepest_wrong,
                "example": None if example is None else {
                    "edits": [[t, a, b] for t, (a, b) in enumerate(zip(expected, example)) if a != b],
                    "selectors": fits[example]["selectors"], "right_reset": fits[example]["right_reset"],
                },
                "table": disclosure_table(profile, distances, width, length),
            })
        raw[name] = {"entry": entry, "fits": {"".join(map(str, actions)): row for actions, row in fits.items()}}
        check_cpu(started_cpu, budget)
        print(f"Completed all corruption centers for {name} with {len(fits)} feasible candidates at {width}.",
              flush=True)
    dump(STRESS, raw)
    resumed_cpu = check_cpu(started_cpu, budget)
    dump(SENSITIVITY, {
        "aggregate": aggregate(summary), "cases": summary, "tiny_centers_checked": tiny_checks,
        "deepest_certificates_replayed": certificates,
        "bulk": {"sha256": digest(STRESS), "bytes": STRESS.stat().st_size},
        "cpu_seconds": resumed_cpu + prior_stress_seconds, "wall_seconds": perf_counter() - started_wall,
        "resumed_cpu_seconds": resumed_cpu, "interrupted_stress_cpu_upper_bound": prior_stress_seconds,
    })


if __name__ == "__main__":
    def expired(_signal, _frame):
        raise TimeoutError("combined W153 CPU budget")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("recount", "stress"))
    parser.add_argument("--anchor", action="store_true")
    parser.add_argument("--prior-stress-seconds", type=float, default=0)
    args = parser.parse_args()
    signal.signal(signal.SIGPROF, expired)
    signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)
    if args.stage == "recount":
        recount()
    else:
        assert args.prior_stress_seconds >= 0
        stress(args.anchor, args.prior_stress_seconds)
