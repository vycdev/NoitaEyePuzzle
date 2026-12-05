"""Audit the pinned community anchor geometry without running the community decoder."""
from collections import Counter
import hashlib
from itertools import combinations, groupby
import json
from time import perf_counter

from calibrate import utc
from openings import ROOT, LENGTHS, RESULTS, dump, from_json, prefixes_from_edges, verify_csv

PUBLIC_PIN = "6dfd9022505e73b46e5481450cea65f2b9b0ef7f"
PUBLIC_BASE = f"https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/{PUBLIC_PIN}/"
CARRIER_SHA256 = "4e5e16d8aaf294e722e0e7d7da5639ec919c9117a1c842e909dfdcfded80558c"
PUBLIC_CARRIER = ROOT / "generated/work_W424/community_trigrams_6dfd902.json"


def literal_runs(panels):
    """Expand maximal equal-glyph runs of length at least two, as in the pinned source."""
    runs = []
    anchors = []
    for a, b in combinations(range(len(panels)), 2):
        pairs = enumerate(zip(panels[a], panels[b]))
        for equal, members in groupby(pairs, key=lambda row: row[1][0] == row[1][1]):
            if equal:
                clocks = [clock for clock, _ in members]
                if len(clocks) >= 2:
                    runs.append((a, b, clocks[0], len(clocks)))
                    anchors.extend(((a, clock), (b, clock)) for clock in clocks)
    return runs, anchors


def neighbor_anchors(panels):
    """Independent expansion using the neighboring equality of each matched cell."""
    unique = set()
    for a, b in combinations(range(len(panels)), 2):
        same_glyph = [left == right for left, right in zip(panels[a], panels[b])]
        for clock, equal in enumerate(same_glyph):
            previous = clock > 0 and same_glyph[clock - 1]
            following = clock + 1 < len(same_glyph) and same_glyph[clock + 1]
            if equal and (previous or following):
                unique.add(((a, clock), (b, clock)))
    return unique


def direct_prefix_closure(panels):
    closure = set()
    for a, b in combinations(range(len(panels)), 2):
        for clock, (left, right) in enumerate(zip(panels[a], panels[b])):
            if left != right:
                break
            closure.add(((a, clock), (b, clock)))
    return closure


def trie_closure(panels):
    prior = [None] * len(panels)
    closure = set()
    for clock in range(max(map(len, panels))):
        children = {}
        parents = [None] * len(panels)
        for panel, glyphs in enumerate(panels):
            if clock < len(glyphs):
                state = (prior[panel], glyphs[clock])
                children.setdefault(state, []).append(panel)
        for members in children.values():
            for a, b in combinations(members, 2):
                closure.add(((a, clock), (b, clock)))
            for panel in members:
                parents[panel] = min(members)
        prior = parents
    return closure


def literal_at(panels, edge):
    (a, t), (b, u) = edge
    return 0 <= t < len(panels[a]) and 0 <= u < len(panels[b]) and panels[a][t] == panels[b][u]


def translate(raw_anchors, offset):
    return {((a, t - offset), (b, u - offset)) for (a, t), (b, u) in raw_anchors
            if t >= offset and u >= offset}


def main():
    start_utc = utc()
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    registered = {tuple(map(tuple, edge)) for edge in registration["aligned"]}
    registered_closure = {
        ((a, clock), (b, clock))
        for clock, nodes in enumerate(prefixes_from_edges(registered, LENGTHS))
        for a, b in combinations(sorted(nodes), 2)
        if nodes[a] == nodes[b]
    }
    local_raw = verify_csv(from_json())
    local_body = [panel[1:] for panel in local_raw]
    source_bytes = PUBLIC_CARRIER.read_bytes()
    assert hashlib.sha256(source_bytes).hexdigest() == CARRIER_SHA256
    source = json.loads(source_bytes)
    assert set(source) == {str(panel) for panel in range(len(LENGTHS))}
    community = [source[str(panel)] for panel in range(len(LENGTHS))]
    assert community == local_raw

    runs, expanded = literal_runs(community)
    raw = set(expanded)
    assert raw == neighbor_anchors(community)
    assert len(raw) == 266
    translated = translate(raw, 1)
    misregistered = translate(raw, 0)
    assert misregistered != translated
    assert sum(literal_at(local_body, edge) for edge in translated) == len(translated)
    misregistered_literal_count = sum(literal_at(local_body, edge) for edge in misregistered)
    assert misregistered_literal_count < len(misregistered)

    raw_closure = direct_prefix_closure(community)
    local_closure = direct_prefix_closure(local_body)
    assert raw_closure == trie_closure(community)
    assert local_closure == trie_closure(local_body) == registered_closure

    # Minimal example of the needed distinction, independent of the Eye data.
    example = [[5, 7], [6, 7]]
    pair = ((0, 1), (1, 1))
    assert literal_at(example, pair) and pair not in trie_closure(example)
    assert translate({pair}, 1) == trie_closure([panel[1:] for panel in example])

    extra = translated - local_closure
    extras_by_run = []
    for a, b, first, length in runs:
        edges = {((a, clock - 1), (b, clock - 1)) for clock in range(first, first + length)
                 if clock > 0}
        n_extra = len(edges & extra)
        if n_extra:
            extras_by_run.append({"panels": [a, b], "first_raw_clock": first,
                                  "run_length": length, "outside_local_opening": n_extra})
    results = {
        "utc_start": start_utc, "utc_end": utc(), "wall_seconds": perf_counter() - start,
        "public_primary_sources": [
            PUBLIC_BASE + name for name in
            ("geometry_base_scan.py", "gak_repeat_attack.py", "isomorphs.py",
             "gak_attack.py", "eyedata.py", "trigrams.json")
        ],
        "public_carrier_sha256": CARRIER_SHA256,
        "public_raw_lengths_in_natural_order": list(map(len, community)),
        "raw_cells_exactly_equal": sum(map(len, community)),
        "raw_head_glyphs": [panel[0] for panel in community],
        "community_raw_anchors": len(raw), "community_raw_runs": len(runs),
        "community_anchor_multiplicity_histogram": dict(Counter(Counter(expanded).values())),
        "community_anchors_on_removed_literal_head": len(raw) - len(translated),
        "community_anchors_with_identical_complete_raw_prefix": len(raw & raw_closure),
        "translated_anchors": len(translated),
        "direct_registration_intersection": len(translated & registered),
        "direct_registration_missing": len(registered - translated),
        "local_opening_closure_size": len(local_closure),
        "local_opening_closure_intersection": len(translated & local_closure),
        "local_opening_closure_missing": len(local_closure - translated),
        "translated_postfork_anchors": len(extra),
        "translated_postfork_runs": extras_by_run,
        "misregistered_zero_offset_literal_count": misregistered_literal_count,
        "scope": "Coordinate transfer and identical-input classification only",
    }
    dump("framing.json", results)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
