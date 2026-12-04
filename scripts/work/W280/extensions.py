"""Finite follow-up selectors for the repeated two-pupil page hypothesis."""

from __future__ import annotations

from itertools import combinations, combinations_with_replacement, permutations, product

PERMUTATIONS = tuple(permutations(range(3)))
FIELD_SLOTS = tuple(combinations(range(5), 2))
EXTENDED_LAYOUTS = tuple(product(PERMUTATIONS, FIELD_SLOTS))
ORIGINAL_LAYOUTS = tuple(layout for layout in EXTENDED_LAYOUTS
                         if layout[0] in ((0, 1, 2), (2, 1, 0)) and layout[1] in ((0, 1), (3, 4)))
UNORDERED_TAGS = tuple(combinations_with_replacement(range(5), 2))
TAG_MASK = (1 << 25) - 1
PAIR_MASK = (1 << 15) - 1
PAIR_IDS = {tag: index for index, tag in enumerate(UNORDERED_TAGS)}
GROUP_PAIR_MASKS = {
    group: sum(1 << PAIR_IDS[tag] for tag in set(combinations(group, 2)))
    for group in combinations_with_replacement(range(5), 5)
}


def population(mask):
    return bin(mask).count("1")


def pupil_stream(trigrams, permutation):
    return bytes(trigram[slot] for trigram in trigrams for slot in permutation)


def fit_column(column):
    """Edit costs for a constant on each side of every possible cut."""
    def prefix_modes(path):
        counts = [0] * 5
        modes = [0]
        mode = 0
        for digit in path:
            counts[digit] += 1
            mode = max(mode, counts[digit])
            modes.append(mode)
        return modes

    left = prefix_modes(column)
    right = prefix_modes(reversed(column))
    return tuple(len(column) - a - b for a, b in zip(left, reversed(right)))


def cheapest(first, second, cuts):
    return min((first[cut] + second[cut], cut) for cut in cuts)


def absences(first, second):
    present = 0
    for a, b in zip(first, second):
        present |= 1 << (5 * a + b)
    return TAG_MASK ^ present


def scan_panel(panel):
    trigrams = tuple(trigram for pair in panel.pairs for trigram in pair)
    seams = frozenset(panel.geometry.seams)
    by_layout = {}
    for permutation in PERMUTATIONS:
        stream = pupil_stream(trigrams, permutation)
        costs_by_column = {}
        for phase in range(5):
            groups = (len(stream) - phase) // 5
            for slot in range(5):
                first = phase + slot
                key = (first, groups)
                if key not in costs_by_column:
                    column = stream[first:first + 5 * groups:5]
                    costs_by_column[key] = (column, fit_column(column))

        for slots in FIELD_SLOTS:
            first_slot, second_slot = slots
            layout = (permutation, slots)
            free, seam, missing = [], [], []
            for phase in range(5):
                groups = (len(stream) - phase) // 5
                free_cuts = (0, *range(2, groups - 1))
                seam_cuts = ((0,) if layout not in ORIGINAL_LAYOUTS else
                             (0, *(cut for cut in free_cuts[1:] if phase + 5 * cut in seams)))
                first, first_cost = costs_by_column[phase + first_slot, groups]
                second, second_cost = costs_by_column[phase + second_slot, groups]
                free_cost, free_cut = cheapest(first_cost, second_cost, free_cuts)
                free.append((free_cost, -groups, phase, free_cut))
                missing.append(absences(first, second))
                if layout in ORIGINAL_LAYOUTS:
                    seam_cost, seam_cut = cheapest(first_cost, second_cost, seam_cuts)
                    seam.append((seam_cost, -groups, phase, seam_cut))
            by_layout[layout] = (min(free), min(seam) if seam else None, tuple(missing))
    return by_layout


def common_repertoire(panel_missing):
    """Largest common missing set, with a phase witness for the minimum repertoire."""
    frontier = {TAG_MASK: ()}
    for phases in panel_missing:
        next_masks = {}
        for prior, path in frontier.items():
            for phase, missing in enumerate(phases):
                mask = prior & missing
                witness = path + (phase,)
                if mask not in next_masks or witness < next_masks[mask]:
                    next_masks[mask] = witness
        frontier = {}
        for mask in sorted(next_masks, key=lambda value: (-population(value), value)):
            if not any(mask & superset == mask for superset in frontier):
                frontier[mask] = next_masks[mask]
    best = next(iter(frontier))
    return 25 - population(best), best, frontier[best]


def aggregate_cost(panel_scans, layouts, cost_index):
    candidates = []
    for layout in layouts:
        panels = tuple(panel[layout][cost_index] for panel in panel_scans)
        candidates.append((sum(row[0] for row in panels), sum(row[1] for row in panels), layout, panels))
    return min(candidates)


def row_local(panel, keep_details):
    reports = []
    for pair_index, trigrams in enumerate(panel.pairs):
        informative = 0
        survivors = []
        for permutation in PERMUTATIONS:
            stream = pupil_stream(trigrams, permutation)
            for phase in range(5):
                starts = range(phase, len(stream) - 4, 5)
                if len(starts) < 2:
                    continue
                informative += 1
                candidates = PAIR_MASK
                for start in starts:
                    block = tuple(sorted(stream[start:start + 5]))
                    candidates &= GROUP_PAIR_MASKS[block]
                    if not candidates:
                        break
                if candidates:
                    survivors.append((permutation, phase, candidates))
        reports.append({"row_pair": pair_index, "trigrams": len(trigrams), "informative_settings": informative,
                        "successful_settings": len(survivors), "witnesses": survivors if keep_details else []})
    return reports


def measure(panels, keep_details=False):
    panel_scans = tuple(scan_panel(panel) for panel in panels)
    edit_menus = {
        "A_seam": aggregate_cost(panel_scans, ORIGINAL_LAYOUTS, 1),
        "B_any_cut": aggregate_cost(panel_scans, ORIGINAL_LAYOUTS, 0),
        "C_any_slots": aggregate_cost(panel_scans, EXTENDED_LAYOUTS, 0),
    }
    repertoires = []
    for layout in EXTENDED_LAYOUTS:
        size, missing, phases = common_repertoire([panel[layout][2] for panel in panel_scans])
        repertoires.append((size, layout, missing, phases))
    local_bounds = tuple(min(25 - population(value) for layout in EXTENDED_LAYOUTS for value in panel[layout][2])
                         for panel in panel_scans)
    row_reports = tuple(row_local(panel, keep_details) for panel in panels)
    row_count = sum(report["successful_settings"] > 0 for panel in row_reports for report in panel)
    informative_rows = sum(report["informative_settings"] > 0 for panel in row_reports for report in panel)
    metrics = (edit_menus["C_any_slots"][0], min(repertoires)[0], row_count)
    return {"metrics": metrics, "edit_menus": edit_menus, "repertoire": min(repertoires),
            "single_panel_minimum": local_bounds, "informative_rows": informative_rows,
            "rows": row_reports if keep_details else None}
