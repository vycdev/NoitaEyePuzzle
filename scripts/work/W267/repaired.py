"""W267 follow-up D: replay the archived repaired-copy coordinate spans."""

import json
import time
from collections import Counter, defaultdict

from membership import minimum_cell_cut, verify_cut
from origins import graph_components
from replay import ATLAS, NAMES, OUT, PERIODS, ROOT, attach, count_test, eye_records, geometry, physical_bodies, sha, utc, winner
from screen import Edge, ZERO, observe, train, transfer


ARCHIVE = ROOT / "results/windowimply_2013_20261128/STAGE0.json"


def archived_coordinates(raw_legs, lengths):
    archive = json.loads(ARCHIVE.read_text())
    windows = archive["layout"]["windows"]
    assert archive["layout"]["lengths"] == lengths and len(windows) == 18
    assert archive["unique_aligned_pairs"] == 246 and archive["trimmed_audit"]["injective"]
    assert not archive["trimmed_chart_closure_conflict"]
    registered = {}
    for k, (u, a, v, b, count) in enumerate(windows, 1):
        assert 0 < count and a + count <= lengths[u] and b + count <= lengths[v]
        registered[k] = [((u, a + offset), (v, b + offset)) for offset in range(count)]

    expanded = {k: set(pairs) for k, pairs in registered.items()}
    for edit in reversed(archive["extra_removals"]):
        before = set().union(*expanded.values())
        for record in edit["removed_occurrences"]:
            slot = expanded[record["window"]]
            for u, t, v, s in record["pairs"]:
                assert ((u, t), (v, s)) not in slot
                slot.add(((u, t), (v, s)))
        after = set().union(*expanded.values())
        expected = {((u, t), (v, s)) for u, t, v, s in edit["lost_unique_pairs"]}
        assert after - before == expected

    # Identify parents by exact directed, four-glyph-trimmed coordinate sets.
    parent_by_trim = {frozenset(pairs[4:-4]): name for name, pairs in raw_legs.items()}
    assert len(parent_by_trim) == 18
    names = {k: parent_by_trim[frozenset(pairs)] for k, pairs in expanded.items()}
    assert sorted(names.values()) == sorted(raw_legs)
    for k, name in names.items():
        assert archive["original_audit"]["windows"][k - 1]["width"] == len(raw_legs[name])
        assert archive["four_glyph_audit"]["windows"][k - 1]["width"] == len(expanded[k])
        assert archive["trimmed_audit"]["windows"][k - 1]["width"] == len(registered[k])
    return names, sorted((names[i], a, b) for i, pairs in registered.items() for a, b in pairs), len(archive["extra_removals"])


def label_edges(records, frames):
    return [(name, frames[u][t], frames[v][s], (u, t), (v, s)) for name, (u, t), (v, s) in records]


def audit_injectivity(rows):
    local = defaultdict(set)
    combined = defaultdict(set)
    for name, x, y, (u, t), (v, s) in rows:
        local[name].add((x, y))
        combined[u, v, s - t].add((x, y))
    for arrows in (*local.values(), *combined.values()):
        assert len(arrows) == len({x for x, _ in arrows}) == len({y for _, y in arrows})
    return len(local), len(combined)


def physical(frame, pupils, cell):
    panel, pos = cell
    return NAMES[panel], pos, frame[panel][pos], *pupils[panel][pos]


def split_audit(frames, pupils, records):
    (training, train_geom), (heldout, held_geom) = geometry(records, 9)
    first, second = [attach(frames, rows, pupils) for rows in (training, heldout)]
    outcome, candidates, _ = winner(*first, *second, ZERO, True)
    assert outcome == (None, None) or candidates[outcome[0]]
    check_train = observe(frames, tuple(Edge(*row) for row in training))
    check_held = observe(frames, tuple(Edge(*row) for row in heldout))
    results = {}
    for p in PERIODS:
        fitted, repeated, off_repeated, raw_equal, identity_errors, bad = candidates[p]
        diagnostic = count_test(*second, p, ZERO, fitted, True)
        other_train = train(check_train, p, ZERO)
        other_held = transfer(check_held, p, ZERO, other_train["map"])
        assert other_train["repeats"] == repeated
        assert other_train["off_repeats"] == off_repeated and other_train["equal"] == raw_equal
        assert len(identity_errors) == len(other_train["identity_errors"])
        assert len(bad) == len({key for key, _, _ in other_train["map_errors"]})
        assert diagnostic["equal"] == len(other_held["equal"]) and diagnostic["mapped"] == len(other_held["mapped"])
        assert diagnostic["off_mapped"] == other_held["off_mapped"]
        assert len(diagnostic["identity_errors"]) == len(other_held["identity_errors"])
        assert len(diagnostic["map_errors"]) == len(other_held["map_errors"])
        results[p] = {"train_equal": raw_equal, "train_identity_errors": len(identity_errors),
                      "train_repeats": repeated, "train_conflicting_keys": len(bad), "held_equal": diagnostic["equal"],
                      "held_mapped": diagnostic["mapped"], "held_identity_errors": len(diagnostic["identity_errors"]),
                      "held_map_errors": len(diagnostic["map_errors"])}
    primary = {"train": train_geom, "held": held_geom, "train_both_center": len(first[0]), "held_both_center": len(second[0]),
               "train_membership_breaks": len(first[1]), "held_membership_breaks": len(second[1]), "nominee": outcome[0],
               "period_diagnostics": results}
    return primary


def main():
    started, tick = utc(), time.monotonic()
    frames, pupils = physical_bodies()
    raw_legs = defaultdict(list)
    for name, a, b in eye_records():
        raw_legs[name].append((a, b))
    names, rows, num_edits = archived_coordinates(raw_legs, list(map(len, frames)))
    labels = label_edges(rows, frames)
    windows, alignments = audit_injectivity(labels)
    pair_set = {tuple(sorted((a, b))) for _, a, b in rows}
    assert len(pair_set) == 246 and pair_set <= set().union(*raw_legs.values())
    crossings = {(a, b) for a, b in pair_set if (pupils[a[0]][a[1]][-1] == 0) != (pupils[b[0]][b[1]][-1] == 0)}
    archive_crossings = {tuple(sorted((a, b))) for _, x, y, a, b in labels if (x < 25) != (y < 25)}
    assert crossings == archive_crossings
    cut, matching = minimum_cell_cut(crossings, lambda cell: pupils[cell[0]][cell[1]][-1] == 0)
    verify_cut(crossings, cut, matching)
    legs = Counter(name for name, _, _, a, b in labels if tuple(sorted((a, b))) in crossings)
    first = {}
    for name, a, b in rows:
        if tuple(sorted((a, b))) in crossings:
            first.setdefault(name, [physical(frames, pupils, point) for point in (a, b)])
    assert first.keys() == legs.keys()
    components = sorted((sorted(component) for component in graph_components([(x, y) for _, x, y, _, _ in labels]
                                                                             + [(x, x) for x in range(83)])),
                        key=lambda component: (-len(component), component))
    assert list(map(len, components)) == [78, 1, 1, 1, 1, 1]
    largest = components[0]
    output = {"started": started, "atlas_sha256": sha(ATLAS), "archive_sha256": sha(ARCHIVE),
              "archive_ids_to_atlas_ids": names, "edit_receipts_verified": num_edits, "unique_pairs": len(pair_set),
              "raw_registrations": len(rows), "injective_legs": windows, "injective_alignments": alignments,
              "both_center": sum(pupils[a[0]][a[1]][-1] == pupils[b[0]][b[1]][-1] == 0 for a, b in pair_set),
              "minimum_pair_withdrawals": len(crossings), "minimum_site_withdrawals": len(cut),
              "minimum_leg_withdrawals": len(legs), "membership_violations_by_leg": dict(legs),
              "first_leg_witnesses": first, "minimum_cell_cover": [physical(frames, pupils, cell) for cell in sorted(cut)],
              "maximum_matching": [[physical(frames, pupils, cell) for cell in pair] for pair in matching],
              "glyph_components": components, "largest_class_counts": [sum(glyph < 25 for glyph in largest),
                                                                       sum(glyph >= 25 for glyph in largest)],
              "split": split_audit(frames, pupils, rows), "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "repaired.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key.endswith("withdrawals")}))


if __name__ == "__main__":
    main()
