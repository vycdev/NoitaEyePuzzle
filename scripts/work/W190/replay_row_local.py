"""Verify the nine-stream row-local recipe that recovered the viewer totals."""

import itertools
import json

from compare import (
    EXPECTED, NAMES, ROOT, Stream, body_pairs, count_windows, explain_families,
    load_inputs, ordered_values, physical_families, select, viewer_totals,
)
from recipe import compare_enumerators, relation_windows, report
from reversal import tracks


def build_paths(panels):
    paths = []
    for panel_index, panel in enumerate(panels):
        indices = []
        key = lambda t: t["row_pair"]
        for _, group in itertools.groupby(panel["trigrams"], key=key):
            triangles = list(group)
            for orientation in ("up", "down"):
                selected = [tri for tri in triangles if tri["type"] == orientation]
                selected.sort(key=lambda t: min(col for _, col in t["coordinates"]),
                              reverse=orientation == "down")
                indices.extend(tri["index"] for tri in selected)
        assert sorted(indices) == list(range(len(panel["trigrams"])))
        paths.append(Stream(panel_index, tuple(indices)))
    return paths


def main():
    panels, values, _, _, _ = load_inputs()
    paths = build_paths(panels)
    rows = ordered_values(values, paths)
    parity = tracks(panels, values, "parity")
    assert rows == tuple(tuple(itertools.chain.from_iterable(
        first + second[::-1] for first, second in zip(d, u))) for d, u in parity)
    relation = relation_windows(rows, 42)
    independent_counts = compare_enumerators(rows, relation)
    candidates = count_windows(rows, (0,) * len(rows)).candidates
    with_shared = select(candidates, rows, True)
    without_shared = select(candidates, rows, False)
    totals = report(rows, with_shared)["totals"]
    assert totals == viewer_totals(with_shared, candidates, rows) == EXPECTED["A18"]
    families = physical_families(paths, with_shared)
    replayed = explain_families(panels, paths, families, families.keys())
    larger = []
    for pattern, sites in sorted(with_shared.items()):
        if len(sites) < 3:
            continue
        literal = {rows[p][start:start + len(pattern)] for p, start in sites}
        larger.append({"pattern": pattern, "width": len(pattern), "literal_variants": len(literal),
                       "coordinates": replayed[pattern]})
    panel_pairs, window_pairs = body_pairs(values, families)
    data = {
        "tally": totals,
        "tally_without_literal_only": report(rows, without_shared)["totals"],
        "independent_counts": independent_counts,
        "larger_families": larger,
        "body_panel_pairs": panel_pairs,
        "body_window_pair_count": window_pairs,
        "paths": [{"panel": NAMES[path.panel], "framed_indices": path.indices,
                   "eye_coordinates": [panels[path.panel]["trigrams"][i]["coordinates"]
                                       for i in path.indices]} for path in paths],
        "families_replayed": replayed,
    }
    target = ROOT / "results/work/W190/row_local_replay.json"
    target.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in data.items()
                      if key not in {"paths", "families_replayed"}}, sort_keys=True))


if __name__ == "__main__":
    main()
