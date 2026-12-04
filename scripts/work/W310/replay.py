"""Independent physical digit assembly and tail-first window replay."""

from collections import Counter, defaultdict
from itertools import combinations

from scan import Census, NAMES


def physical_cells(message):
    groups = defaultdict(dict)
    for row, orientations in enumerate(message["rows"]):
        for column, digit in enumerate(orientations):
            lateral, residue = divmod(column, 3)
            if row % 2 == 0:
                upward, digit_index = ((True, 0), (True, 1), (False, 2))[residue]
            else:
                upward, digit_index = ((True, 2), (False, 1), (False, 0))[residue]
            slots = groups[row // 2, lateral, not upward]
            assert digit_index not in slots
            slots[digit_index] = (digit, [row, column])
    cells = []
    for (row_pair, _, down), slots in sorted(groups.items()):
        digits = "".join(str(slots[k][0]) for k in range(3))
        coords = [slots[k][1] for k in range(3)]
        cells.append((row_pair, int(digits, 5), "down" if down else "up", digits, coords))
    return cells


def replay_atlas(text):
    rows = text.split("## Passage table\n", 1)[1].split("\n## ", 1)[0].splitlines()
    endpoints = {}
    for line in rows:
        fields = line.strip("|").split("|")
        name = fields[0].strip()
        if name.startswith("P") and name[1:].isdigit():
            for endpoint in fields[1].split("/"):
                panel, lo, hi = endpoint.translate(str.maketrans("[,)", "   ")).split()
                endpoints.setdefault(name, []).append((NAMES.index(panel), int(lo), int(hi)))
            assert all(hi - lo == int(fields[3]) for _, lo, hi in endpoints[name])
    assert len(endpoints) == 18
    return list(endpoints.items())


def native(physical, csv, atlas_text, intervals, masks):
    native_intervals = replay_atlas(atlas_text)
    assert native_intervals == intervals
    available, geometry = [], []
    for index, name in enumerate(NAMES):
        message = physical[name]
        cells = physical_cells(message)
        assert len(cells) == len(message["trigrams"]) == len(csv[name])
        assert [cell[1] for cell in cells] == message["values"]
        for raw, cell in enumerate(cells):
            test = message["trigrams"][raw]
            assert test["index"] == raw
            assert cell[:4] == csv[name][raw]
            assert cell[4] == test["coordinates"]
        geometry.append(cells[1:])
        local_mask = set(range(24))
        for _, ends in native_intervals:
            for panel, start, end in ends:
                if panel == index:
                    local_mask |= set(range(start, end))
        assert local_mask == masks[index]
        available.append({at: (cell[0], cell[1]) for at, cell in enumerate(cells[1:])
                          if at not in local_mask})
    return available, geometry


def from_runs(runs, n_panels=9):
    slots = [{} for _ in range(n_panels)]
    for panel, row, start, word in runs:
        for offset, glyph in enumerate(word):
            point = start + offset
            assert point not in slots[panel]
            slots[panel][point] = row, glyph
    return slots


def inventory(slots, width, panels, join_rows=False):
    heads = defaultdict(list)
    for panel in sorted(panels):
        for at, (row, _) in slots[panel].items():
            following = [slots[panel].get(cell) for cell in range(at, at + width)]
            if all(point is not None and (join_rows or point[0] == row) for point in following):
                heads[tuple(point[1] for point in following)].append((panel, at))
    return dict(heads)


def tail_first(slots, width, panels, join_rows=False):
    head_sets = defaultdict(set)
    hits = defaultdict(list)
    counts = Counter()
    for panel in sorted(panels):
        accessible = slots[panel]
        for tail_at, (row, _) in accessible.items():
            for gap in range(1, 9):
                start = tail_at - gap - width
                span = [accessible.get(i) for i in range(start, tail_at + width)]
                if not all(point is not None and (join_rows or point[0] == row) for point in span):
                    continue
                head = tuple(point[1] for point in span[:width])
                tail = tuple(point[1] for point in span[-width:])
                hits[head, tail].append((panel, start, gap))
                head_sets[head].add((panel, start))
                counts[gap] += 1
    return Census({head: sorted(points) for head, points in head_sets.items()},
                  {pair: sorted(witnesses) for pair, witnesses in hits.items()}, counts)


def score(training, held):
    # Visit pairs in the chronological order of their first physical success.
    candidates = 0
    best_pair, maximum = None, (0, 0)
    for pair, witnesses in sorted(training.hits.items(), key=lambda item: item[1][0]):
        if len(training.heads[pair[0]]) < 2:
            continue
        groups = defaultdict(set)
        for panel, start, gap in witnesses:
            groups[panel].add(start)
        first_gap = witnesses[0][-1]
        if all(gap == first_gap for _, _, gap in witnesses):
            continue
        candidates += 1
        measures = len(groups), sum(map(len, groups.values()))
        if measures > maximum:
            best_pair, maximum = pair, measures
    witnesses = held.hits.get(best_pair, [])
    opportunities = held.heads.get(best_pair[0], []) if best_pair else []
    realized = sorted({gap for _, _, gap in witnesses})
    successes = len({w[:2] for w in witnesses})
    exposure_panels = len({w[0] for w in opportunities})
    success_panels = len({w[0] for w in witnesses})
    exposed = len(opportunities) >= 4 and exposure_panels >= 2
    trial_stat = successes if exposed and success_panels >= 2 and len(realized) >= 2 else 0
    return best_pair, candidates, dict(opportunities=len(opportunities), opportunity_panels=exposure_panels,
                                      successful_heads=successes, success_panels=success_panels,
                                      gaps=realized, exposed=exposed, score=trial_stat)


def compare(main, independent):
    assert main.heads == independent.heads
    assert main.hits == independent.hits
    assert main.windows == independent.windows


def selected_table(census, pair, width, geometry):
    if pair is None:
        return dict(opportunities=[], overlap_windows=[], overlap_markers=[])
    witnesses = census.hits.get(pair, [])
    table = []
    for panel, start in census.heads.get(pair[0], []):
        head_cells = geometry[panel][start:start + width]
        assert tuple(cell[1] for cell in head_cells) == pair[0]
        local = []
        for p, h, gap in witnesses:
            if (p, h) != (panel, start):
                continue
            end = h + width + gap
            tail_cells = geometry[panel][end:end + width]
            assert tuple(cell[1] for cell in tail_cells) == pair[1]
            local.append(dict(gap=gap, tail_body=end, tail_raw=end + 1,
                              gap_glyphs=[cell[1] for cell in geometry[panel][h + width:end]],
                              span_eye_coords=[cell[4] for cell in geometry[panel][h:end + width]]))
        table.append(dict(panel=NAMES[panel], head_body=start, head_raw=start + 1,
                          row_pair=head_cells[0][0], head_eye_coords=[cell[4] for cell in head_cells],
                          matches=local))
    window_overlaps, marker_overlaps = [], []
    for left, right in combinations(witnesses, 2):
        if left[0] != right[0]:
            continue
        _, a, gap_a = left
        _, b, gap_b = right
        end_a, end_b = a + 2 * width + gap_a, b + 2 * width + gap_b
        if max(a, b) < min(end_a, end_b):
            window_overlaps.append([left, right])
        lit_a = set(range(a, a + width)) | set(range(end_a - width, end_a))
        lit_b = set(range(b, b + width)) | set(range(end_b - width, end_b))
        if lit_a & lit_b:
            marker_overlaps.append([left, right])
    return dict(opportunities=table, overlap_windows=window_overlaps, overlap_markers=marker_overlaps)
