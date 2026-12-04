"""Exhaustive crossing envelope with consistent reuse and at most two role edits."""

from collections import defaultdict
from itertools import combinations
from time import perf_counter

from geometry import MENU, RESIDUES, Panel, csv_labels, load_geometry, popcount, write_receipt
from independent import decode, direct_windows, physical_panels, shift, slots_from_rows


class MotifMasks:
    def __init__(self, panel, roles, order):
        self.zero = 0
        self.interior = 0
        self.one = defaultdict(int)
        self.two = defaultdict(int)
        self.conflicts = defaultdict(int)
        for i, (horizontal, vertical, _) in enumerate(panel.motifs()):
            assignment = dict(zip(horizontal.cells, order))
            for cell, role in zip(vertical.cells, order):
                assert cell not in assignment or assignment[cell] == role
                assignment[cell] = role
            mismatches = tuple(sorted((cell, role) for cell, role in assignment.items() if roles[cell] != role))
            bit = 1 << i
            if not mismatches:
                self.zero |= bit
            elif len(mismatches) == 1:
                self.one[mismatches[0]] |= bit
            elif len(mismatches) == 2:
                self.two[mismatches] |= bit
            if horizontal.interior:
                self.interior |= bit
            for cell, required in assignment.items():
                for role in range(3):
                    if role != required:
                        self.conflicts[cell, role] |= bit

    def cross(self, edits):
        accepted = self.zero
        conflicts = 0
        for edit in edits:
            accepted |= self.one[edit]
            conflicts |= self.conflicts[edit]
        if len(edits) == 2:
            accepted |= self.two[edits]
        accepted &= ~conflicts
        return popcount(accepted), popcount(accepted & self.interior)


class AxisReplay:
    def __init__(self, windows, roles, order):
        self.roles = roles.copy()
        self.order = order
        self.window_rows = []
        self.incident = [set() for _ in roles]
        self.before = [0, 0, 0]
        for axis, starts in enumerate(windows):
            for slot, cells in starts.items():
                targets = (0, 2) if axis == 0 and shift(slot, axis, -1) in starts else (axis,)
                mask = sum(1 << cell for cell in cells)
                accepted = tuple(roles[cell] for cell in cells) == order
                if accepted:
                    for target in targets:
                        assert not (self.before[target] & mask)
                        self.before[target] |= mask
                for cell in cells:
                    self.incident[cell].add(len(self.window_rows))
                self.window_rows.append((cells, targets, mask, accepted))

    def cross(self, edits):
        coverage = self.before.copy()
        cells_to_visit = set()
        reset = []
        for cell, new_role in edits:
            cells_to_visit.update(self.incident[cell])
            reset.append((cell, self.roles[cell]))
            self.roles[cell] = new_role
        for index in cells_to_visit:
            (a, b, c), bins, mask, was_good = self.window_rows[index]
            now_good = (self.roles[a], self.roles[b], self.roles[c]) == self.order
            if was_good != now_good:
                for bin_index in bins:
                    coverage[bin_index] ^= mask
        for cell, previous in reset:
            self.roles[cell] = previous
        return popcount(coverage[0] & coverage[1]), popcount(coverage[2] & coverage[1])


def full_scan(windows, roles, order, edits):
    proposed = roles.copy()
    for cell, value in edits:
        proposed[cell] = value
    coverage = [set(), set(), set()]
    for axis, starts in enumerate(windows):
        for slot, cells in starts.items():
            if [proposed[cell] for cell in cells] == list(order):
                coverage[axis].update(cells)
                if axis == 0 and shift(slot, axis, -1) in starts:
                    coverage[2].update(cells)
    return len(coverage[0] & coverage[1]), len(coverage[2] & coverage[1])


def summarize(panel, axes, roles, order):
    motifs = MotifMasks(panel, roles, order)
    axis = AxisReplay(axes, roles, order)
    maxima = [[{"crossings": -1, "ties": 0} for _ in range(2)] for _ in range(3)]
    edits = [(i, possibility) for i in panel.eligible for possibility in range(3) if possibility != roles[i]]
    tried = [0, 0, 0]
    alternatives = ([()], ((edit,) for edit in edits),
                    ((a, b) for a, b in combinations(edits, 2) if a[0] != b[0]))
    for size, trials in enumerate(alternatives):
        for trial in trials:
            scores = motifs.cross(trial)
            assert scores == axis.cross(trial)
            tried[size] += 1
            for objective, count in enumerate(scores):
                maximum = maxima[size][objective]
                if count > maximum["crossings"]:
                    maximum["crossings"] = count
                    maximum["ties"] = 1
                    maximum["witness"] = trial
                elif count == maximum["crossings"]:
                    maximum["ties"] += 1
    for rows in maxima:
        for index, row in enumerate(rows):
            assert full_scan(axes, roles, order, row["witness"])[index] == row["crossings"]
    return {"by_exact_size": maxima, "evaluated": tried}


def overlap_toy():
    demanded = {(2, 0): 2}
    for col in (1, 2, 3):
        for role in range(3):
            demanded[3 - col + role, col] = role
    slots = {(*place, 0): cell for cell, place in enumerate(sorted(demanded))}
    roles = [demanded[row, col] for row, col, _ in slots]
    points = {(col * 18, row * 6): cell for (row, col, _), cell in slots.items()}
    panel = Panel("toy_overlap", len(slots), (points, {}))
    axes = direct_windows(slots)
    masks = MotifMasks(panel, roles, (0, 1, 2))
    assert masks.cross(()) == full_scan(axes, roles, (0, 1, 2), ()) == (3, 3)
    replay = summarize(panel, axes, roles, (0, 1, 2))
    for row in replay["by_exact_size"][0]:
        assert row["crossings"] == 3
    concrete = [h.mask | v.mask for h, v, _ in panel.motifs()
                if all(tuple(roles[i] for i in path.cells) == (0, 1, 2) for path in (h, v))]
    assert len(concrete) == 3 and all(a & b for a, b in combinations(concrete, 2))
    return {"overlapping_crossings": 3, "disjoint_limit": 1, "checks": sum(replay["evaluated"])}


def joint(reports):
    result = []
    for budget in range(3):
        for objective in range(2):
            for panels in (2, 3):
                settings = []
                for chart in range(len(MENU)):
                    for group in combinations(reports, panels):
                        score = min(max(row[objective]["crossings"]
                                        for row in reports[name][chart]["by_exact_size"][:budget + 1])
                                    for name in group)
                        settings.append((score, chart, group))
                upper = max(score for score, _, _ in settings)
                result.append({"budget_per_panel": budget, "objective": ("all", "interior")[objective],
                               "panels": panels, "shared_upper_bound": upper,
                               "attaining_chart_and_panels": [[chart, group] for score, chart, group in settings
                                                              if score == upper]})
    return result


def main():
    start = perf_counter()
    toy = overlap_toy()
    raw = physical_panels()
    panels = load_geometry()
    all_labels = csv_labels(panels)
    reports = {}
    for panel, labels in zip(panels[6:], all_labels[6:]):
        assert [cell[3] for cell in raw[panel.name]] == labels
        axes = direct_windows(slots_from_rows(raw[panel.name]))
        reports[panel.name] = []
        for pupil, order in MENU:
            if perf_counter() - start > 600:
                write_receipt("overlap.json", {"status": "UNKNOWN", "per_panel": reports, "toy": toy})
                return
            roles = [RESIDUES[pupil][label] for label in labels]
            assert roles == [decode(label)[pupil] for label in labels]
            reports[panel.name].append(summarize(panel, axes, roles, order))
    bounds = joint(reports)
    tried = sum(sum(row["evaluated"]) for panel in reports.values() for row in panel)
    receipt = {"status": "exact", "per_panel": reports, "joint": bounds, "toy": toy,
               "evaluated_chart_panel_assignments": tried, "elapsed_seconds": perf_counter() - start}
    write_receipt("overlap.json", receipt)
    for row in bounds:
        print({key: value for key, value in row.items() if key != "attaining_chart_and_panels"})
    print({"assignments": tried, "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
