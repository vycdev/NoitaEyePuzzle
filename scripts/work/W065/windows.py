"""Upper-bound the length of contiguous clean spans in W065 bodies."""

import hashlib
import itertools
import json
import random
import time

import screen
import support

RECEIPT = screen.ROOT / "results/work/W065/window_receipt.json"
HEADING = b"## Follow-up \xe2\x80\x94 Bound a clean passage between arbitrary prefix and suffix material"
PROBE_LENGTHS = (20, 40, 60)


def capacity_allows(start, stop, first_misses, intervals, room):
    if any(start <= end < stop for end in first_misses):
        return False

    differences = [0] * (stop + 1)
    for left, right, emission in intervals:
        if start <= emission < stop:
            differences[left] += 1
            differences[right + 1] -= 1
    return all(
        occupied <= cap for occupied, cap in zip(itertools.accumulate(differences), room[:stop])
    )


def maximum_stops(body, deck, ordinary, partners):
    misses, intervals, room = support.build_intervals(body, deck, ordinary, partners)
    spans = [(left, end, end) for left, end in intervals]
    return stops_from_constraints({clock for clock, _ in misses}, spans, room)


def stops_from_constraints(first_misses, intervals, room):
    stops = []
    for start in range(len(room)):
        low, high = start, len(room) + 1
        while high - low > 1:
            stop = (low + high) // 2
            if capacity_allows(start, stop, first_misses, intervals, room):
                low = stop
            else:
                high = stop
        stops.append(low)
    return stops


def physical_intervals(body, deck, ordinary, partners):
    origin = {glyph: site for site, glyph in enumerate(deck)}
    first_appearance = {}
    for clock, glyph in reversed(list(enumerate(body))):
        first_appearance[glyph] = clock
    pinned_until = [
        first_appearance.get(glyph, len(body))
        for site, glyph in enumerate(deck)
        if site in ordinary and site not in partners
    ]
    capacity = [
        len(ordinary) - sum(clock <= last for last in pinned_until) - bool(clock)
        for clock in range(len(body))
    ]
    most_recent = {}
    required_since = {}
    forced_misses = set()
    for clock, glyph in enumerate(body):
        if glyph in most_recent:
            prior = most_recent[glyph]
            if prior + 1 < clock:
                required_since[clock] = (prior + 2, clock)
        elif origin[glyph] in partners:
            required_since[clock] = (0, clock)
        elif origin[glyph] not in ordinary:
            forced_misses.add(clock)
        most_recent[glyph] = clock
    return capacity, required_since, forced_misses


def replay_all_windows(room, required_since, forced_misses):
    stops = []
    for start in range(len(room)):
        left_over = room.copy()
        stop = start
        while stop < len(room) and stop not in forced_misses:
            if stop in required_since:
                left, right = required_since[stop]
                if not all(left_over[clock] for clock in range(left, right + 1)):
                    break
                for clock in range(left, right + 1):
                    left_over[clock] -= 1
            stop += 1
        stops.append(stop)
    return stops


def greedy_deletions(room, required_since):
    arrivals = [[] for _ in room]
    for start, end in required_since.values():
        arrivals[start].append(end)
    active = []
    removed = 0
    for cut, ends in enumerate(arrivals):
        active = sorted([end for end in active if end >= cut] + ends)
        overflow = max(0, len(active) - room[cut])
        if overflow:
            del active[-overflow:]
            removed += overflow
    return removed


def finite_window_truth(ordinary, partners, n):
    length = 5
    longest_stops = {}
    lowest_counts = {}
    for source in itertools.product(range(n), repeat=length):
        exceptions = sum(site not in ordinary for site in source)
        source_stops = []
        for start in range(length):
            stop = next((t for t in range(start, length) if source[t] not in ordinary), length)
            source_stops.append(stop)
        for clock in itertools.product(sorted(partners), repeat=length):
            deck = list(range(n))
            glyphs = []
            for p, q in zip(source, clock):
                glyphs.append(deck[p])
                deck[p], deck[q] = deck[q], deck[p]
            key = tuple(glyphs)
            if key not in longest_stops:
                longest_stops[key] = source_stops.copy()
                lowest_counts[key] = exceptions
            else:
                longest_stops[key] = [
                    max(a, b) for a, b in zip(longest_stops[key], source_stops)
                ]
                lowest_counts[key] = min(lowest_counts[key], exceptions)
    return longest_stops, lowest_counts


def check_tiny():
    ordinary, partners = frozenset((0, 1, 2)), frozenset((0, 1))
    truth, _ = finite_window_truth(ordinary, partners, n=4)
    assert len(truth) == 4**5
    checked_windows = 0
    loose_windows = 0
    for body, true_stops in truth.items():
        definition = physical_intervals(body, (0, 1, 2, 3), ordinary, partners)
        ends = maximum_stops(body, (0, 1, 2, 3), ordinary, partners)
        assert ends == replay_all_windows(*definition)
        for start, (actual, upper) in enumerate(zip(true_stops, ends)):
            assert start <= actual <= upper
            checked_windows += len(body) - start
            loose_windows += upper - actual

    sweep_compares = 0
    sweep_gaps = 0
    for deck in ((0, 1, 2, 3), (2, 3, 0, 1)):
        for body in itertools.product(range(4), repeat=5):
            room, required_since, first = physical_intervals(body, deck, ordinary, partners)
            deletions = greedy_deletions(room, required_since)
            cert = support.certify(body, deck, ordinary, partners)
            assert len(first) == cert["first_outside_count"]
            difference = len(first) + deletions - cert["total_outside_lower_bound"]
            assert difference >= 0
            sweep_gaps += difference > 0
            sweep_compares += 1
    return {
        "tiny_ciphertexts": len(truth),
        "tiny_windows": checked_windows,
        "tiny_windows_admitted_only_by_relaxation": loose_windows,
        "tiny_sweep_compares": sweep_compares,
        "tiny_sweep_gaps": sweep_gaps,
    }


def authored_passages():
    rng = random.Random(screen.SEED)
    chart = list(range(83))
    cover_prefix = "[12]#_=+@"
    cover_suffix = "@+%=#000"
    for keyword_reset in (False, True):
        for plain in screen.PLANT[:-1]:
            deck = screen.initial_deck(chart, keyword_reset)
            sites = screen.ranks(cover_prefix + plain + cover_suffix)
            schedule = rng.choices(sorted(support.PARTNERS), k=len(sites))
            cards = deck.copy()
            body = []
            for read_site, partner in zip(sites, schedule):
                body.append(cards[read_site])
                screen.swap(cards, read_site, partner)

            start = len(cover_prefix)
            stop = start + len(plain)
            yield body, deck, sites, start, stop


def check_authored_passages():
    checks = 0
    for body, deck, sites, start, stop in authored_passages():
        for ordinary in support.PROSE_SLOTS.values():
            assert all(site in ordinary for site in sites[start:stop])
            assert all(site not in ordinary for site in sites[:start] + sites[stop:])
            ends = maximum_stops(body, deck, ordinary, support.PARTNERS)
            physical = physical_intervals(body, deck, ordinary, support.PARTNERS)
            assert ends == replay_all_windows(*physical) and ends[start] >= stop
            checks += 1
    return checks


def summarize(ends):
    length = max(end - start for start, end in enumerate(ends))
    return {
        "longest_possible": length,
        "longest_window_examples": [
            [start, end] for start, end in enumerate(ends) if end - start == length
        ][:3],
        "possible_window_counts": {
            width: sum(end - start >= width for start, end in enumerate(ends))
            for width in PROBE_LENGTHS
        },
        "all_windows": len(ends) * (len(ends) + 1) // 2,
    }


def full_window_checks(primary, physical, chart, support_receipt):
    results = {}
    sweep_compares = 0
    sweep_gaps = []
    for frame, body_start in (("canonical", 1), ("after_indicator", 2)):
        by_reset = {}
        for reset, keyword in (("ascending", False), ("keyword", True)):
            deck = screen.initial_deck(chart, keyword)
            by_prose = {}
            for width, ordinary in support.PROSE_SLOTS.items():
                rows = {}
                reference = support_receipt[frame]["fixed_resets"][reset][str(width)]
                for panel in screen.NAMES:
                    ends = maximum_stops(primary[panel][body_start:], deck, ordinary, support.PARTNERS)
                    independent = physical_intervals(
                        physical[panel][body_start:], deck, ordinary, support.PARTNERS
                    )
                    assert ends == replay_all_windows(*independent)
                    room, required_since, first = independent
                    optimum = len(first) + greedy_deletions(room, required_since)
                    gap = optimum - reference[panel]["total_outside_lower_bound"]
                    assert gap >= 0
                    if gap:
                        sweep_gaps.append([frame, reset, width, panel, gap])
                    sweep_compares += 1
                    rows[panel] = summarize(ends)
                by_prose[width] = rows
            by_reset[reset] = by_prose
        results[frame] = by_reset
    return results, sweep_compares, sweep_gaps


def main():
    start = time.perf_counter()
    note_bytes = screen.NOTE.read_bytes()
    protocol = note_bytes.split(HEADING, 1)[1].split(b"\n## ", 1)[0].strip()
    controls = check_tiny()
    controls["authored_span_checks"] = check_authored_passages()
    print("All window controls passed.", flush=True)

    raw = screen.read_eye(screen.CSV_PATH.read_bytes())
    physical = screen.replay.physical_panels(screen.NAMES, screen.triangles)
    assert raw == physical
    chart = sorted({glyph for panel in screen.NAMES for glyph in raw[panel][1:]})
    earlier = json.loads(support.RECEIPT.read_text(encoding="utf-8"))["framings"]
    results, compares, gaps = full_window_checks(raw, physical, chart, earlier)
    screen.write_json(RECEIPT, {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "controls": controls,
        "window_results": results,
        "whole_body_independent_sweep_compares": compares,
        "whole_body_sweep_gaps": gaps,
        "runtime_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
