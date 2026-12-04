"""Attribute historical viewer families to the joins in the two paths."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from time import perf_counter

from joins import NAMES, canonical_signature, prepare, support, write_receipt
from compare import Stream, count_windows, count_windows_by_gap, select
from replay import distances, physical_replay

DU, UD, SAME = "D_to_U", "U_to_next_D", "same_orientation_to_next_row"
FULL_WIDTHS = range(2, 41)
LONG_WIDTHS = range(25, 35)


def boundaries(path, source):
    trigrams = source[path.panel]["trigrams"]
    cuts = {}
    for offset, (i, j) in enumerate(zip(path.indices, path.indices[1:]), 1):
        a, b = trigrams[i], trigrams[j]
        if a["row_pair"] == b["row_pair"]:
            if a["type"] != b["type"]:
                assert (a["type"], b["type"]) == ("up", "down")
                cuts[offset] = DU
        else:
            assert a["row_pair"] < b["row_pair"]
            if a["type"] == b["type"]:
                cuts[offset] = SAME
            else:
                assert (a["type"], b["type"]) == ("down", "up")
                cuts[offset] = UD
    return cuts


def make_paths(panels, source):
    joined = [Stream(i, (0,) + panel.path) for i, panel in enumerate(panels)]
    separate, strips = [], []
    for i, panel in enumerate(panels):
        ordered = joined[i].indices
        trigrams = source[i]["trigrams"]
        for orientation in ("up", "down"):
            indices = tuple(index for index in ordered if trigrams[index]["type"] == orientation)
            separate.append(Stream(i, indices))
        for stratum in panel.strata:
            direction = trigrams[stratum[0]]["type"]
            strips.append(Stream(i, tuple(sorted(stratum, reverse=direction == "down"))))
    return joined, separate, strips


def remove_boundaries(paths, cuts, forbidden):
    pieces = []
    for path, boundaries_by_offset in zip(paths, cuts):
        starts = [0] + [offset for offset, kind in boundaries_by_offset.items() if kind in forbidden]
        stops = starts[1:] + [len(path.indices)]
        pieces.extend(Stream(path.panel, path.indices[a:b]) for a, b in zip(starts, stops))
    return pieces


def physical_catalogue(found, paths):
    return {
        pattern: {(paths[stream].panel, paths[stream].indices[start:start + len(pattern)])
                  for stream, start in sites}
        for pattern, sites in found.items()
    }


def catalogue(paths, rows, cuts, values, forbidden, widths):
    raw = count_windows(rows, (0,) * len(rows)).candidates
    filtered = {}
    for signature, sites in raw.items():
        width = len(signature)
        if width not in widths:
            continue
        acceptable = [
            (stream, start) for stream, start in sites
            if not any(start < offset < start + width and kind in forbidden
                       for offset, kind in cuts[stream].items())
        ]
        if acceptable:
            filtered[signature] = acceptable
    selected = select(filtered, rows, shared_sections=True)
    result = physical_catalogue(selected, paths)

    pieces = remove_boundaries(paths, cuts, forbidden)
    split = values_on(pieces, values)
    replay = count_windows_by_gap(split, (0,) * len(split)).candidates
    replay_eligible = {sig: sites for sig, sites in replay.items() if len(sig) in widths}
    replay_selected = select(replay_eligible, split, shared_sections=True)
    assert physical_catalogue(filtered, paths) == physical_catalogue(replay_eligible, pieces)
    assert result == physical_catalogue(replay_selected, pieces)
    return result, {
        "legal_windows": sum(max(0, len(piece.indices) - width + 1)
                             for piece in pieces for width in widths),
        "repeat_eligible_anchors": sum(map(len, filtered.values())),
        "families": len(result),
        "occurrences": sum(map(len, result.values())),
    }


def values_on(paths, values):
    return [tuple(values[path.panel][index] for index in path.indices) for path in paths]


def verify_occurrence(panel, indices, values, locations, coordinates):
    window = tuple(values[panel][index] for index in indices)
    seams = {
        offset: kind for offset, kind in locations.items()
        if 0 < offset < len(indices)
    }
    gaps = distances(window)
    links = [(right - gap, right) for right, gap in enumerate(gaps) if gap]
    canonical, spans, repeat_count = canonical_signature(window)
    assert repeat_count >= 2
    repeated = Counter(window)
    assert repeated[window[0]] > 1 and repeated[window[-1]] > 1
    crossing = {
        offset: [[left, right] for left, right in links if left < offset <= right]
        for offset in seams
    }
    du = tuple(offset for offset, kind in seams.items() if kind == DU)
    assert support(spans, du) == tuple(
        (offset, len(crossing[offset])) for offset in du if len(crossing[offset]) >= 2
    )
    return {
        "panel": NAMES[panel], "framed_indices": indices,
        "canonical": canonical, "previous_distances": gaps, "seams": seams,
        "crossing_links": crossing, "du_supported": any(len(crossing[k]) >= 2 for k in du),
        "coordinates": [coordinates[panel][i] for i in indices],
    }


def window_records(groups, paths, cuts, values, coordinates):
    positions = [{cell: i for i, cell in enumerate(path.indices)} for path in paths]
    path_ids = { (path.panel, cell): i for i, path in enumerate(paths) for cell in path.indices}
    records = {}
    for signature, windows in groups.items():
        family = []
        for panel, indices in sorted(windows):
            number = path_ids[panel, indices[0]]
            index = positions[number][indices[0]]
            assert paths[number].indices[index:index + len(indices)] == indices
            locations = {offset - index: kind for offset, kind in cuts[number].items()}
            family.append(verify_occurrence(panel, indices, values, locations, coordinates))
        assert all(w["previous_distances"] == family[0]["previous_distances"] for w in family)
        for window in family:
            # Reconstruct the viewer's repeated-only alphabet from the direct
            # first-position indices, including its singleton placements.
            counts = Counter(window["canonical"])
            repeated = {first: chr(65 + i) for i, first in
                        enumerate(sorted(first for first, n in counts.items() if n > 1))}
            assert "".join(repeated.get(first, ".") for first in window["canonical"]) == signature
        records[signature] = family
    return records


def compare_widths(paths, source, values, coordinates, widths):
    joined, separate, strips = paths
    arms = {
        "joined": (joined, set()),
        "joined_no_du": (joined, {DU}),
        "joined_no_ud": (joined, {UD}),
        "joined_no_boundaries": (joined, {DU, UD}),
        "separate": (separate, set()),
        "separate_no_row_changes": (separate, {SAME}),
        "common_strips": (strips, set()),
    }
    groups, tallies, layouts = {}, {}, {}
    for name, (path, forbidden) in arms.items():
        cuts = [boundaries(p, source) for p in path]
        groups[name], tallies[name] = catalogue(
            path, values_on(path, values), cuts, values, forbidden, widths)
        layouts[name] = path, cuts
    assert (groups["joined_no_boundaries"] == groups["common_strips"]
            == groups["separate_no_row_changes"])
    row_families, sep_families = groups["joined"], groups["separate"]
    manifests = {
        key: window_records(groups[key], *layouts[key], values, coordinates)
        for key in ("joined", "separate")
    }
    gained = sorted(row_families.keys() - sep_families.keys(), key=lambda key: (len(key), key))
    lost = sorted(sep_families.keys() - row_families.keys(), key=lambda key: (len(key), key))
    retained = sorted(row_families.keys() & sep_families.keys())
    attribution = []
    for signature in gained:
        family = manifests["joined"][signature]
        supported = sorted({tuple(sorted((a["panel"], b["panel"])))
                            for a, b in combinations(family, 2)
                            if a["panel"] != b["panel"] and a["du_supported"] and b["du_supported"]})
        attribution.append({
            "signature": signature, "width": len(signature),
            "lost_without_du": signature not in groups["joined_no_du"],
            "lost_without_ud": signature not in groups["joined_no_ud"],
            "two_link_du_panel_pairs": supported,
        })
    assert all(r["signature"] not in groups["common_strips"] for r in attribution)
    comparison = {
        "tallies": tallies,
        "gained": gained, "lost": lost, "retained": retained,
        "added_physical_occurrences": sum(len(physical - sep_families.get(signature, set()))
                                           for signature, physical in row_families.items()),
        "lost_physical_occurrences": sum(len(physical - row_families.get(signature, set()))
                                          for signature, physical in sep_families.items()),
        "retained_physical_occurrences": sum(len(row_families[key] & sep_families[key])
                                              for key in retained),
        "gained_lost_without_du": sum(r["lost_without_du"] for r in attribution),
        "gained_lost_without_ud": sum(r["lost_without_ud"] for r in attribution),
        "gained_two_link_du": sum(bool(r["two_link_du_panel_pairs"]) for r in attribution),
        "gained_detail": attribution, "occurrences": manifests,
    }
    return comparison


def main():
    start = perf_counter()
    panels, source, historical, hashes = prepare()
    coordinates = physical_replay(source, panels)
    paths = make_paths(panels, source)
    values = tuple(panel.framed for panel in panels)
    output = {
        "input_sha256": hashes, "history": historical,
        "all": compare_widths(paths, source, values, coordinates, FULL_WIDTHS),
        "long": compare_widths(paths, source, values, coordinates, LONG_WIDTHS),
    }
    for label, totals in zip(("separate", "joined"), ((16, 33), (22, 47))):
        tally = output["all"]["tallies"][label]
        assert (tally["families"], tally["occurrences"]) == totals
    write_receipt("catalogue_attribution.json", output)
    for scope in ("all", "long"):
        print(scope, {key: value for key, value in output[scope].items()
                      if key not in {"occurrences", "gained_detail"}})
    print(f"wall_seconds={perf_counter() - start:.4f}")


if __name__ == "__main__":
    main()
