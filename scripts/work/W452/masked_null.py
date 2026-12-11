"""Hold the opening, copy cores, and full panel inventories fixed."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import permutations
import json
from math import comb
from random import Random
from statistics import median
from time import perf_counter

import screen
from replay import clock_counts
from verified_split import EARLY, LATE, delete_pair, from_header, within


FIXED_HEAD = 25
DOSES = (1, 3, 6)
HOLD = 256
SEEDS = {"inventory": 452020, "rotation": 452021,
         "inventory_held": 452022, "rotation_held": 452023, "swaps": 452024}


def distinct_rotations(values, left, right):
    legal = set()
    for offset in range(len(values)):
        candidate = values[offset:] + values[:offset]
        if candidate[0] != left and candidate[-1] != right and no_double(candidate):
            legal.add(candidate)
    return tuple(sorted(legal))


def no_double(row):
    return all(a != b for a, b in screen.pairwise(row))


class PanelNull:
    def __init__(self, row, mask):
        self.row = row
        self.fixed = sorted(mask | set(range(FIXED_HEAD)))
        self.free = sorted(set(range(len(row))) - set(self.fixed))
        self.hist = Counter(row)
        self.free_values = tuple(row[i] for i in self.free)
        self.runs = []
        start = None
        for i in range(len(row) + 1):
            if i in self.free:
                if start is None:
                    start = i
            elif start is not None:
                choices = distinct_rotations(row[start:i], row[start - 1], row[i] if i < len(row) else None)
                assert row[start:i] in choices
                self.runs.append((start, i, choices))
                start = None

    def inventory(self, rng):
        values = list(self.free_values)
        row = list(self.row)
        for attempt in range(1, screen.MAX_ATTEMPTS + 1):
            rng.shuffle(values)
            for i, value in zip(self.free, values):
                row[i] = value
            if no_double(row):
                return row, attempt
        raise TimeoutError("masked inventory null exceeded the frozen proposal cap")

    def rotation(self, rng):
        row = list(self.row)
        for start, end, choices in self.runs:
            row[start:end] = rng.choice(choices)
        return row, 1

    def check(self, row):
        assert Counter(row) == self.hist
        assert all(row[i] == self.row[i] for i in self.fixed)
        assert no_double(row)


def draw(layouts, rng, family):
    packet = []
    most_attempts = 0
    for layout in layouts:
        row, attempts = getattr(layout, family)(rng)
        layout.check(row)
        most_attempts = max(most_attempts, attempts)
        packet.append(row)
    return packet, most_attempts


def statistic(rows, masks, minority):
    window_scores = []
    for window in EARLY, LATE:
        totals = screen.pair_counts(rows, masks, window)
        score = screen.score_assignments(totals, (minority,))[minority]
        contrasts = []
        for pair, (h, n) in zip(screen.PAIRS, totals):
            if within(pair, minority):
                omitted = delete_pair(score, h, n)
                assert min(omitted.within_n, omitted.across_n) >= 12
                contrasts.append(omitted.contrast())
        window_scores.append(min(contrasts))
    return min(window_scores)


def replay(rows, spans, minority, wanted):
    found = []
    for window in EARLY, LATE:
        wh, wn, ah, an = clock_counts(rows, spans, window, set(minority))
        hit_counts = Counter()
        opportunities = Counter()
        for t in window:
            alive = [i for i, row in enumerate(rows) if t < len(row)
                     and all(t not in range(start, end) for start, end in spans[i])]
            for i in alive:
                for j in alive:
                    if i < j and within((i, j), minority):
                        opportunities[i, j] += 1
                        if rows[i][t] == rows[j][t]:
                            hit_counts[i, j] += 1
        found.append(min(screen.Fraction(wh - hit_counts[i, j], wn - opportunities[i, j]) - screen.Fraction(ah, an)
                         for i, j in screen.PAIRS if within((i, j), minority)))
    assert min(found) == wanted


def exposure_clocks(layouts, minority, window):
    return [t for t in window if sum(t in layout.free for i, layout in enumerate(layouts) if i in minority) >= 2
            and sum(t in layout.free for i, layout in enumerate(layouts) if i not in minority) >= 2]


def dose_schedule(eligible_by_window, k):
    assert all(len(eligible) >= k for eligible in eligible_by_window)
    return tuple(eligible[((2 * i + 1) * len(eligible)) // (2 * k)]
                 for eligible in eligible_by_window for i in range(k))


def swap_is_legal(row, i, j):
    def new_label(index):
        if index == i:
            return row[j]
        if index == j:
            return row[i]
        return row[index]

    return all(new_label(p) != new_label(p + 1)
               for p in (i - 1, i, j - 1, j) if 0 <= p < len(row) - 1)


def swaps_by_label(rows, donors, clock, participants):
    choices = defaultdict(lambda: defaultdict(list))
    for panel in participants:
        row = rows[panel]
        choices[row[clock]][panel].append(clock)
        for donor in donors[panel]:
            if row[donor] != row[clock] and swap_is_legal(row, clock, donor):
                choices[row[donor]][panel].append(donor)
    return choices


def impose(rows, layouts, minority, schedule, rng, sides=(True, False)):
    rows = [row.copy() for row in rows]
    donors = [sorted(set(layout.free) - set(schedule)) for layout in layouts]
    realized = []
    for clock in schedule:
        group_sizes = []
        used = set()
        for member in sides:
            participants = [i for i, layout in enumerate(layouts)
                            if clock in layout.free and (i in minority) == member]
            choices = swaps_by_label(rows, donors, clock, participants)
            choices = {label: panel_swaps for label, panel_swaps in choices.items()
                       if label not in used and len(panel_swaps) >= 2}
            if not choices:
                group_sizes.append(0)
                continue
            best_size = max(map(len, choices.values()))
            value = rng.choice(sorted(v for v, source in choices.items() if len(source) == best_size))
            used.add(value)
            for panel, source in choices[value].items():
                donor = rng.choice(source)
                row = rows[panel]
                row[clock], row[donor] = row[donor], row[clock]
                assert row[clock] == value
            group_sizes.append(best_size)
        realized.append(group_sizes)
    for layout, row in zip(layouts, rows):
        layout.check(row)
    return rows, realized


def units():
    # Repeated labels and equal circular endpoints reduce legal rotations.
    cases = (((0, 1, 0), 2, 1), ((0, 1, 2), 1, None), ((0, 1, 0, 1), 2, 3))
    for tape, left, right in cases:
        exhaustive = {p for p in permutations(tape) if p[0] != left and p[-1] != right and no_double(p)}
        rotations = set(distinct_rotations(tape, left, right))
        oracle = {candidate for candidate in exhaustive if any(candidate == (tape + tape)[i:i + len(tape)]
                                                               for i in range(len(tape)))}
        assert rotations == oracle and len(rotations) > 0
    for tape, *_ in cases:
        for i in range(len(tape)):
            for j in range(len(tape)):
                swapped = list(tape)
                swapped[i], swapped[j] = swapped[j], swapped[i]
                assert swap_is_legal(tape, i, j) == no_double(swapped)


def p_values(references, observed):
    return {family: (len(values) - bisect_left(values, observed) + 1) / (len(values) + 1)
            for family, values in references.items()}


def flag(references, score):
    return score > 0 and max(p_values(references, score).values()) <= .025


def main():
    start = perf_counter()
    units()
    bodies, _ = screen.verified_bodies()
    spans, masks = screen.atlas_mask(bodies)
    minority = from_header(bodies)
    layouts = [PanelNull(row, mask) for row, mask in zip(bodies, masks)]
    references = {}
    proposal_maxima = {}
    for family in ("inventory", "rotation"):
        rng = Random(SEEDS[family])
        scores = []
        attempts_max = 0
        try:
            for i in range(screen.NULLS):
                packet, attempts = draw(layouts, rng, family)
                attempts_max = max(attempts_max, attempts)
                score = statistic(packet, masks, minority)
                if i < 16:
                    replay(packet, spans, minority, score)
                scores.append(score)
        except TimeoutError:
            screen.save("matched_null.json", {"complete": False, "capped_family": family, "finished_in_family": len(scores)})
            return
        proposal_maxima[family] = attempts_max
        references[family] = sorted(scores)
    actual = statistic(bodies, masks, minority)
    replay(bodies, spans, minority, actual)
    eligible = [exposure_clocks(layouts, minority, window) for window in (EARLY, LATE)]
    schedules = {k: dose_schedule(eligible, k) for k in DOSES}
    swap_rng = Random(SEEDS["swaps"])
    held = {}
    planted = {k: [] for k in DOSES}
    for family in references:
        rng = Random(SEEDS[family + "_held"])
        controls = []
        try:
            for i in range(HOLD):
                packet, _ = draw(layouts, rng, family)
                score = statistic(packet, masks, minority)
                controls.append(score)
                if i < 16:
                    replay(packet, spans, minority, score)
                if family == "inventory":
                    for dose, schedule in schedules.items():
                        mate, realized = impose(packet, layouts, minority, schedule, swap_rng)
                        score = statistic(mate, masks, minority)
                        if i < 16:
                            replay(mate, spans, minority, score)
                        planted[dose].append({"score": str(score), "flag": flag(references, score),
                                              "receivers_by_clock": realized})
        except TimeoutError:
            screen.save("matched_null.json", {"complete": False, "capped_family": family + "_held",
                                              "finished_in_family": len(controls)})
            return
        held[family] = controls
    dose_flags = {k: sum(row["flag"] for row in cells) for k, cells in planted.items()}
    held_flags = {family: sum(flag(references, value) for value in values) for family, values in held.items()}
    summary = {"complete": True, "observed_score": str(actual), "observed_float": float(actual),
               "p_values": p_values(references, actual), "passes_sensitivity": flag(references, actual),
               "reference_medians": {family: float(median(values)) for family, values in references.items()},
               "held_flags": held_flags, "held_count_per_family": HOLD, "dose_flags": dose_flags,
               "calibration_eligible": max(held_flags.values()) <= 32,
               "achieved_pair_clock_medians": {k: median(sum(comb(n, 2) for clocks in row["receivers_by_clock"] for n in clocks)
                                                          for row in cells) for k, cells in planted.items()},
               "both_sides_clock_medians": {k: median(sum(min(clocks) >= 2 for clocks in row["receivers_by_clock"])
                                                    for row in cells) for k, cells in planted.items()},
               "clock_schedules": schedules, "eligible_clocks": eligible, "reference_draws_each": screen.NULLS,
               "proposal_maxima": proposal_maxima,
               "one_rotation_runs": sum(len(choices) == 1 for layout in layouts for _, _, choices in layout.runs),
               "free_runs": sum(len(layout.runs) for layout in layouts), "seeds": SEEDS,
               "independently_replayed_targets_and_draws": 1 + 16 * (len(DOSES) + 2 * len(references)),
               "elapsed_seconds": perf_counter() - start}
    screen.save("matched_null.json", {**summary,
                                       "reference_scores": {family: list(map(str, values)) for family, values in references.items()},
                                       "held_scores": {family: list(map(str, values)) for family, values in held.items()},
                                       "dose_draws": planted})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
