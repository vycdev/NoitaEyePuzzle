"""Exhaustive signed-offset-one registrations and their masked opportunities."""

import itertools
import json
import signal
import time
from collections import Counter

from followups import protected_positions, reference_scores
from replay import audit_corpus, audit_geometry
from screen import (PANELS, OPENING, Core, build_geometry, load_atlas, load_csv,
                    summarize_geometry, write_receipt)


LENGTHS = (12, 16, 20, 25)
REPEAT_FLOORS = (2, 3)
WIDTHS = (8, 32)


def moving_spans(left, right):
    """List inclusion-maximal bijective intervals using a moving endpoint."""
    forward, backward = {}, {}
    counts = Counter()
    end = last_end = 0
    intervals = []
    for start in range(len(left)):
        while end < len(left):
            x, y = left[end], right[end]
            if forward.get(x, y) != y or backward.get(y, x) != x:
                break
            forward[x] = y
            backward[y] = x
            counts[x] += 1
            end += 1
        if end > last_end:
            intervals.append((start, end))
        last_end = end
        x = left[start]
        counts[x] -= 1
        if counts[x] == 0:
            del counts[x]
            del backward[forward.pop(x)]
    return tuple(intervals)


def positions_of_previous(row):
    last = {}
    found = []
    for pos, value in enumerate(row):
        found.append(last.get(value, -1))
        last[value] = pos
    return tuple(found)


def gap_spans(left, right):
    """Search starts independently using normalized previous-occurrence indices."""
    prior_left = positions_of_previous(left)
    prior_right = positions_of_previous(right)
    found = []
    for start in range(len(left)):
        stop = len(left)
        for i in range(start, len(left)):
            x, y = prior_left[i], prior_right[i]
            if x != y and max(x, y) >= start:
                stop = i
                break
        found.append((start, stop))
    return tuple(span for i, span in enumerate(found) if i == 0 or span[1] > found[i - 1][1])


def brute_spans(left, right):
    """Third route for the small examples, via explicit equality kernels."""
    intervals = set()
    for start in range(len(left)):
        for end in range(start + 1, len(left) + 1):
            if all((left[a] == left[b]) == (right[a] == right[b])
                   for a, b in itertools.combinations(range(start, end), 2)):
                intervals.add((start, end))
    return tuple(sorted((i, j) for i, j in intervals if (i - 1, j) not in intervals and (i, j + 1) not in intervals))


def scanner_controls():
    examples = (
        ((0, 1, 0, 2), (3, 4, 3, 5), ((0, 4),)),
        ((0, 1, 0), (0, 1, 2), ((0, 2), (1, 3))),
        ((0, 1, 0, 1, 2), (3, 4, 5, 4, 6), ((0, 2), (1, 5))),
    )
    for left, right, expected in examples:
        assert moving_spans(left, right) == gap_spans(left, right) == brute_spans(left, right) == expected
    total = 0
    for width in range(1, 7):
        clean = [word for word in itertools.product(range(3), repeat=width)
                 if all(a != b for a, b in zip(word, word[1:]))]
        for left, right in itertools.product(clean, repeat=2):
            assert moving_spans(left, right) == gap_spans(left, right) == brute_spans(left, right)
            total += 1
    return {"specified": len(examples), "exhaustive": total}


def repeated_distinct(row):
    return sum(count >= 2 for count in Counter(row).values())


def search_registrations(bodies, cut=OPENING, length_floor=min(LENGTHS), repeat_floor=min(REPEAT_FLOORS)):
    records = []
    all_maximal = 0
    examined_cells = 0
    retained_by_pair = Counter()
    for a, b in itertools.combinations(range(len(bodies)), 2):
        for d in (-1, 1):
            start = max(cut, cut - d)
            stop = min(len(bodies[a]), len(bodies[b]) - d)
            left = bodies[a][start:stop]
            right = bodies[b][start + d:stop + d]
            examined_cells += len(left)
            spans = moving_spans(left, right)
            assert spans == gap_spans(left, right)
            all_maximal += len(spans)
            for i, j in spans:
                if j - i < length_floor:
                    continue
                count = repeated_distinct(left[i:j])
                assert count == repeated_distinct(right[i:j])
                if count < repeat_floor:
                    continue
                name = f"S{len(records) + 1:04d}"
                records.append((Core(name, a, start + i, b, start + i + d, j - i), count))
                retained_by_pair[(PANELS[a], PANELS[b], d)] += 1
    summary = {"lanes": 2 * len(bodies) * (len(bodies) - 1) // 2, "lane_cells_examined": examined_cells,
               "maximal_intervals": all_maximal, "retained_minimum": len(records),
               "counts_by_pair": [[a, b, d, n] for (a, b, d), n in sorted(retained_by_pair.items())]}
    return records, summary


def run_menu(bodies, atlas, records):
    lengths = tuple(map(len, bodies))
    menus, observed, audits = {}, {}, {}
    for length, repeats, width in itertools.product(LENGTHS, REPEAT_FLOORS, WIDTHS):
        label = f"length{length}_repeats{repeats}_width{width}"
        rows = tuple(core for core, count in records if core.length >= length and count >= repeats)
        covered = atlas + rows
        menus[label] = geometry = build_geometry(lengths, covered, rows, width=width)
        audit = audit_geometry(bodies, covered, rows, geometry, width=width)
        audits[label] = {"core_pattern_pair_checks": audit["core_pattern_pair_checks"], "flank": audit["flank"]}
        detail = summarize_geometry(geometry, bodies)
        del detail["core_cells"]
        del detail["flank_cells"]
        del detail["row_sides_in_bounds_then_masked_in"]
        detail["registration_count"] = len(rows)
        detail["active_panel_pairs"] = sorted({(PANELS[core.first], PANELS[core.second]) for core in rows})
        observed[label] = detail
    best = max(item["score"] for item in observed.values())
    geometry_best = max(item["ceiling"][0] for item in observed.values())
    return menus, {"menus": observed, "geometry_best": geometry_best, "joint_observed": best, "replays": audits}


def compare_references(bodies, atlas, records, menus, joint_observed):
    union = atlas + tuple(core for core, _ in records)
    held = protected_positions(bodies, union, True)
    references = {}
    for law, seed in (("equal_count", 24592026), ("positional", 24602026)):
        report = reference_scores(bodies, menus, union, law, seed, held if law == "positional" else None)
        count = sum(draw >= joint_observed for draw in report["joint"])
        report["ge"] = count
        report["inclusive_tail"] = (1 + count) / (1 + report["count"])
        report["by_menu_frequency"] = {
            key: {str(grade): n for grade, n in sorted(Counter(scores).items())}
            for key, scores in report.pop("by_menu").items()
        }
        references[law] = report
    return references


def timeout(_signum, _frame):
    raise TimeoutError("W245 signed-offset-one scan reached the 900-second elapsed cap")


def main():
    started = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 900)
    receipt = {}
    try:
        receipt["controls"] = scanner_controls()
        values, metadata = load_csv()
        bodies, count = audit_corpus(values, metadata)
        atlas = load_atlas()
        records, inventory = search_registrations(bodies)
        receipt.update({"registry": inventory, "triangles_verified": count,
                        "retained_core_coordinates": [[row.id, PANELS[row.first], row.start, PANELS[row.second],
                                                       row.other_start, row.length, repeat] for row, repeat in records]})
        menus, summary = run_menu(bodies, atlas, records)
        receipt.update(summary)
        receipt["nulls"] = compare_references(bodies, atlas, records, menus, receipt["joint_observed"])
    except TimeoutError as error:
        receipt["cap"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        write_receipt("registered_scan.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key in ("controls", "registry", "geometry_best", "joint_observed", "cap")}))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
