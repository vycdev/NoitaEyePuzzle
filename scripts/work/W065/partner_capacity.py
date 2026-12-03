"""Audit the next-read partner support with a second occupancy constraint."""

import hashlib
import json
import time

import screen
import support
import windows

RECEIPT = screen.ROOT / "results/work/W065/partner_capacity_receipt.json"
HEADING = "## Follow-up — Test the partner sites' own residency constraint".encode()


def partner_spans(body, first_misses, ordinary_spans):
    no_transfer = first_misses | {
        clock for clock in range(1, len(body)) if body[clock - 1] == body[clock]
    }
    length = len(body)
    next_transfer = [length] * (length + 1)
    for clock in range(length - 1, -1, -1):
        next_transfer[clock] = next_transfer[clock + 1] if clock in no_transfer else clock

    spans = []
    for left, emission in ordinary_spans:
        limit = min(emission, next_transfer[max(0, left - 1)])
        if left <= limit:
            spans.append((left, limit, emission))
    return spans


def independent_spans(body, first_misses, ordinary_spans):
    possible_transfers = [
        clock
        for clock, glyph in enumerate(body)
        if clock not in first_misses and (clock == 0 or glyph != body[clock - 1])
    ]
    limits = {}
    for emission, (left, right) in ordinary_spans.items():
        for clock in possible_transfers:
            # A repeated card is emitted two clocks before its optional start.
            if left and clock <= left - 2:
                continue
            right = min(right, clock)
            break
        if left <= right:
            limits[emission] = (left, right)
    return limits


def compare(body, physical, deck, ordinary, partners):
    misses, ordinary_intervals, ordinary_room = support.build_intervals(
        body, deck, ordinary, partners
    )
    first = {clock for clock, _ in misses}
    partner_room = [len(partners) - bool(clock) for clock in range(len(body))]
    partner_intervals = partner_spans(body, first, ordinary_intervals)
    ordinary_spans = [(left, end, end) for left, end in ordinary_intervals]
    ordinary_stops = windows.stops_from_constraints(first, ordinary_spans, ordinary_room)
    partner_stops = windows.stops_from_constraints(first, partner_intervals, partner_room)

    _, independent_ordinary, independent_first = windows.physical_intervals(
        physical, deck, ordinary, partners
    )
    independent_partner = independent_spans(physical, independent_first, independent_ordinary)
    assert first == independent_first
    assert partner_stops == windows.replay_all_windows(
        partner_room, independent_partner, independent_first
    )

    bonus_ordinary, _ = support.best_cuts(ordinary_intervals, ordinary_room)
    bonus_partner, cuts = support.best_cuts(
        [(left, right) for left, right, _ in partner_intervals], partner_room
    )
    covered = sum(
        any(left <= cut <= right for cut in cuts)
        for left, right in independent_partner.values()
    )
    assert bonus_partner == covered - sum(partner_room[cut] for cut in cuts)
    assert bonus_partner == windows.greedy_deletions(partner_room, independent_partner)

    return {
        "ordinary_bound": len(first) + bonus_ordinary,
        "partner_bound": len(first) + bonus_partner,
        "partner_cuts": cuts,
        "ordinary_stops": ordinary_stops,
        "combined_stops": [min(a, b) for a, b in zip(ordinary_stops, partner_stops)],
    }


def check_tiny():
    ordinary, partners = frozenset((0, 1, 2)), frozenset((0, 1))
    stops, counts = windows.finite_window_truth(ordinary, partners, n=5)
    assert len(stops) == len(counts) == 5**5
    raised = removed = remaining_slack = 0
    counterexample = (2, 3, 4, 2, 3)
    witness = None
    for body, exact_stops in stops.items():
        result = compare(body, body, (0, 1, 2, 3, 4), ordinary, partners)
        exact_min = counts[body]
        combined_bound = max(result["ordinary_bound"], result["partner_bound"])
        assert combined_bound <= exact_min
        assert all(exact <= bound for exact, bound in zip(exact_stops, result["combined_stops"]))
        raised += result["partner_bound"] > result["ordinary_bound"]
        removed += sum(a - b for a, b in zip(result["ordinary_stops"], result["combined_stops"]))
        remaining_slack += sum(upper - true for true, upper in zip(exact_stops, result["combined_stops"]))
        if body == counterexample:
            assert exact_min == combined_bound == 3 and result["ordinary_bound"] == 2
            assert result["ordinary_stops"][3] == 5 > result["combined_stops"][3] == exact_stops[3]
            witness = {
                "ciphertext": body,
                "exact_minimum": exact_min,
                "exact_stops": exact_stops,
                **result,
            }

    plants_checked = 0
    for body, deck, _, start, stop in windows.authored_passages():
        for scope in support.PROSE_SLOTS.values():
            result = compare(body, body, deck, scope, support.PARTNERS)
            assert result["combined_stops"][start] >= stop
            plants_checked += 1
    return {
        "tiny_ciphertexts": len(stops),
        "tiny_source_schedule_pairs": 5**5 * 2**5,
        "tiny_windows": len(stops) * 15,
        "whole_bounds_raised": raised,
        "windows_removed": removed,
        "windows_still_only_admitted_by_relaxation": remaining_slack,
        "authored_passage_checks": plants_checked,
        "witness": witness,
    }


def full_checks(raw, physical, chart, support_report, window_report):
    cases = {}
    for frame, start in (("canonical", 1), ("after_indicator", 2)):
        for reset, keyword in (("ascending", False), ("keyword", True)):
            deck = screen.initial_deck(chart, keyword)
            for width, ordinary in support.PROSE_SLOTS.items():
                for panel in screen.NAMES:
                    key = f"{frame}/{reset}/{width}/{panel}"
                    result = compare(
                        raw[panel][start:], physical[panel][start:], deck, ordinary, support.PARTNERS
                    )
                    new = windows.summarize(result["combined_stops"])
                    old = windows.summarize(result["ordinary_stops"])
                    assert json.dumps(old) == json.dumps(window_report[frame][reset][str(width)][panel])
                    assert result["ordinary_bound"] == support_report[frame]["fixed_resets"][reset][
                        str(width)
                    ][panel]["total_outside_lower_bound"]
                    cases[key] = {
                        "ordinary_bound": result["ordinary_bound"],
                        "partner_bound": result["partner_bound"],
                        "partner_cuts": result["partner_cuts"],
                        "windows_removed": sum(
                            a - b for a, b in zip(result["ordinary_stops"], result["combined_stops"])
                        ),
                        "longest_possible_before": old["longest_possible"],
                        "longest_possible_after": new["longest_possible"],
                    }
    return cases


def main():
    start = time.perf_counter()
    note_bytes = screen.NOTE.read_bytes()
    protocol = note_bytes.split(HEADING, 1)[1].split(b"\n## ", 1)[0].strip()
    controls = check_tiny()
    print("All partner-residency controls passed.", flush=True)
    raw = screen.read_eye(screen.CSV_PATH.read_bytes())
    physical = screen.replay.physical_panels(screen.NAMES, screen.triangles)
    assert raw == physical
    chart = sorted({glyph for panel in screen.NAMES for glyph in raw[panel][1:]})
    earlier_bounds = json.loads(support.RECEIPT.read_text(encoding="utf-8"))["framings"]
    earlier_windows = json.loads(windows.RECEIPT.read_text(encoding="utf-8"))["window_results"]
    eyes = full_checks(raw, physical, chart, earlier_bounds, earlier_windows)
    screen.write_json(RECEIPT, {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "controls": controls,
        "scope_body_cells": eyes,
        "runtime_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
