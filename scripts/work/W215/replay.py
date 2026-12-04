"""Replay W215 by physical row chunks and previous-occurrence distances."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product

from joins import ATLAS, NAMES, WIDTHS, Scan, Window


def physical_replay(source, panels):
    """Derive trigrams and alternating paths from the raw top/bottom rows."""
    masked = {name: set(range(25)) for name in NAMES}
    for line in ATLAS.read_text().split("## Passage table")[1].split("##")[0].splitlines():
        if not line.startswith("| P"):
            continue
        _, passage_id, endpoints, *_ = line.split("|")
        if passage_id.strip() == "ID":
            continue
        for endpoint in endpoints.strip().split(" / "):
            name, bounds = endpoint.split()
            start, end = map(int, bounds[1:-1].split(","))
            masked[name].update(range(start + 1, end + 1))

    coordinates = []
    for record, panel, name in zip(source, panels, NAMES):
        rows = record["rows"]
        consumed = []
        values = []
        by_row = []
        path = []
        cuts = []
        for upper in range(0, len(rows), 2):
            lower = upper + 1
            d, u = [], []
            # A triangle is identified by its two same-row vertices. The
            # third vertex is in the other row in the same column block.
            for block in range((max(len(rows[upper]), len(rows[lower])) + 2) // 3):
                col = 3 * block
                if col + 1 < len(rows[upper]):
                    d.append(len(values))
                    coords = ((upper, col), (upper, col + 1), (lower, col))
                    a, b, c = (rows[r][x] for r, x in coords)
                    values.append((a * 5 + b) * 5 + c)
                    consumed.append(coords)
                if col + 2 < len(rows[lower]):
                    u.append(len(values))
                    coords = ((lower, col + 2), (lower, col + 1), (upper, col + 2))
                    a, b, c = (rows[r][x] for r, x in coords)
                    values.append((a * 5 + b) * 5 + c)
                    consumed.append(coords)
            path.extend(d)
            if d and u:
                cuts.append(len(path) - 1)  # Frame is before every scored cut.
            path.extend(u[::-1])
            by_row.extend(indices for indices in (u, d) if indices)
        expected_coordinates = [tuple(map(tuple, tri["coordinates"]))
                                for tri in record["trigrams"]]
        assert consumed == expected_coordinates
        assert sorted(point for coords in consumed for point in coords) == [
            (row, column) for row, values_at_row in enumerate(rows)
            for column in range(len(values_at_row))
        ]
        assert tuple(values) == panel.framed
        assert path[0] == 0 and tuple(path[1:]) == panel.path
        assert tuple(cuts) == panel.cuts and masked[name] == panel.masked
        assert sorted(map(tuple, by_row)) == sorted(panel.strata)
        coordinates.append(consumed)
    return coordinates


def components(qualified):
    """Independent event replay by flood fill in a two-interval graph."""
    by_panel = defaultdict(set)
    for a, b in qualified:
        by_panel[a.panel, b.panel].add((a, b))
    result = []
    for candidates in by_panel.values():
        while candidates:
            component = {candidates.pop()}
            frontier = list(component)
            while frontier:
                a, b = frontier.pop()
                reached = {
                    (c, d) for c, d in candidates
                    if max(a.start, c.start) < min(a.stop, c.stop)
                    and max(b.start, d.start) < min(b.stop, d.stop)
                }
                component.update(reached)
                frontier.extend(reached)
                candidates.difference_update(reached)
            result.append(tuple(sorted(component)))
    return tuple(sorted(result))


def scan_gaps(packet, panels, all_cuts=None, widths=WIDTHS):
    width_min, width_max = widths.start, widths.stop - 1
    if all_cuts is None:
        all_cuts = tuple(panel.cuts for panel in panels)
    families = defaultdict(lambda: defaultdict(list))
    legal, repeated = Counter(), Counter()
    for number, (row, panel, cuts) in enumerate(zip(packet, panels, all_cuts)):
        for start in range(len(panel.path) - width_min + 1):
            if any(i in panel.masked for i in panel.path[start:start + width_min]):
                continue
            stop = min(start + width_max, len(panel.path))
            offsets = [(cut, cut - start) for cut in cuts if start < cut < stop]
            last_seen, distance = {}, []
            duplicate_types, edges = set(), []
            for end in range(start, stop):
                index = panel.path[end]
                if index in panel.masked:
                    break
                label = row[index]
                previous = last_seen.get(label)
                if previous is None:
                    distance.append(0)
                else:
                    distance.append(end - previous)
                    duplicate_types.add(label)
                    edges.append((previous, end))
                last_seen[label] = end
                width = end - start + 1
                if width < width_min:
                    continue
                legal[width] += 1
                if len(duplicate_types) < 2:
                    continue
                repeated[width] += 1
                support = []
                for cut, offset in offsets:
                    if cut > end:
                        break
                    crossing = [edge for edge in edges if edge[0] < cut <= edge[1]]
                    if len(crossing) >= 2:
                        support.append((offset, len(crossing)))
                families[tuple(distance)][number].append((Window(number, start, width),
                                                          tuple(support)))

    pairs = {}
    for members in families.values():
        numbers = sorted(members)
        for i, number in enumerate(numbers):
            for other in numbers[i + 1:]:
                for (a, support_a), (b, support_b) in product(members[number], members[other]):
                    pairs[a, b] = support_a, support_b
    kept = [pair for pair, (left, right) in pairs.items() if left and right]
    return Scan(tuple(legal[w] for w in widths), tuple(repeated[w] for w in widths),
                pairs, components(kept))


def distances(values):
    previous = {}
    result = []
    for i, value in enumerate(values):
        result.append(i - previous[value] if value in previous else 0)
        previous[value] = i
    return result


def describe_pairs(result, panels, coordinates, all_cuts=None):
    """Reconstruct every Eye pair, including rejected witnesses, for inspection."""
    if all_cuts is None:
        all_cuts = tuple(panel.cuts for panel in panels)
    event_number = {pair: index for index, event in enumerate(result.events, 1)
                    for pair in event}
    data = []
    for pair, expected in sorted(result.pairs.items()):
        record = {"event": event_number.get(pair), "windows": []}
        signatures, physical_values = [], []
        for window, expected_support in zip(pair, expected):
            number, start, width = window
            panel = panels[number]
            indices = panel.path[start:start + width]
            glyphs = [panel.framed[i] for i in indices]
            gaps = distances(glyphs)
            edges = [(right - gap, right) for right, gap in enumerate(gaps) if gap]
            cuts = {
                cut - start: [[indices[left], indices[right]] for left, right in edges
                              if left < cut - start <= right]
                for cut in all_cuts[number] if start < cut < start + width
            }
            assert tuple((cut, len(edges)) for cut, edges in cuts.items() if len(edges) >= 2
                         ) == expected_support
            assert not set(indices) & panel.masked
            record["windows"].append({
                "panel": NAMES[number], "row_local_body_start": start, "width": width,
                "canonical_framed_indices": indices,
                "physical_coordinates": [coordinates[number][i] for i in indices],
                "cuts_with_crossing_links": cuts,
            })
            signatures.append(gaps)
            physical_values.append(glyphs)
        assert signatures[0] == signatures[1]
        mapping = dict(zip(*physical_values))
        assert len(mapping) == len(set(mapping.values()))
        assert [mapping[glyph] for glyph in physical_values[0]] == physical_values[1]
        record["previous_distances"] = signatures[0]
        record["literal_match"] = physical_values[0] == physical_values[1]
        data.append(record)
    return data
