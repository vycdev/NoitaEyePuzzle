"""Rebuild the archived support frontier, then audit the serialized W422 decisions."""

import argparse
from itertools import combinations
from time import process_time

from classify import (PREVIOUS, RESULTS, ROOT, int_mask, load, original_forms, store, verify_cover)
from frontier import as_mask, census, controls as cover_controls
from integer_frontier import center, qualify as integer_controls
from repair_audit import archive_eye, historical
from repair_witness import hit_candidate
from replay import direct_prefix, grouped_replay


def frontier(deadline):
    audit, keys = archive_eye()
    field = load(PREVIOUS / "frontier_field.json")
    bundle = load(PREVIOUS / "frontier_certificates.json")
    historical_frontier = load(PREVIOUS / "frontier.json")
    minimum = load(PREVIOUS / "minimum.json")
    weighted = load(PREVIOUS / "weighted.json")["selected"]
    assert bundle["column_ids"] == [list(key) for key in keys]
    old, source_count = historical(load)
    centered = [center(entry) for entry in bundle["certificates"]]
    stats = {"historical_original_proofs": source_count, "historical_minimal_supports": len(old),
             "centered_support_certificates": len(centered), "hist_prefix_terms": 0,
             "new_integer_prefix_terms": 0}
    for subset, term_key in ((old, "hist_prefix_terms"), (centered, "new_integer_prefix_terms")):
        for entry in subset:
            assert process_time() < deadline
            assert set(entry["support"]) <= audit.eligible
            prefix, suffix = direct_prefix(audit, entry), audit.proof(entry)
            assert prefix == suffix
            stats[term_key] += prefix
    old_masks, capped, visits, clauses = census(old, audit.eligible, 6, deadline, 50000)
    assert not capped and [list(row) for row in old_masks] == historical_frontier["masks"]
    assert hit_candidate([cut["support"] for cut in old], audit.eligible, 5, (), deadline) is None
    cuts = [as_mask(entry["support"]) for entry in centered]
    narrowed = [mask for mask in old_masks if all(as_mask(mask) & cut for cut in cuts)]
    combined, capped, combined_visits, combined_clauses = census(old + centered, audit.eligible,
                                                               6, deadline, 50000)
    assert not capped and combined == narrowed
    expected = [tuple(row["deletions"]) for row in field["open"]]
    assert combined == expected == [tuple(mask) for mask in bundle["open_masks"]]
    assert hit_candidate([cut["support"] for cut in old + centered], audit.eligible, 6,
                         combined, deadline) is None
    assert weighted["deletions"] == minimum["deletions"]
    for row in minimum["restoration_proofs"]:
        assert row["restored_column"] in weighted["deletions"]
        assert not set(row["support"]) & (set(weighted["deletions"]) - {row["restored_column"]})
        assert direct_prefix(audit, row) == audit.proof(row)
    stats.update(historical_masks=len(old_masks), combined_masks=combined, old_cover_nodes=visits,
                 old_minimal_bit_clauses=clauses, combined_cover_nodes=combined_visits,
                 combined_minimal_bit_clauses=combined_clauses,
                 original_inventory=[len(set(row)) for row in audit.rows],
                 common_deletions=sorted(set.intersection(*map(set, combined))),
                 minimum_witness=audit.witness(weighted),
                 minimum_independent=grouped_replay(audit, weighted),
                 checked_restorations=len(minimum["restoration_proofs"]))
    return stats


def link_set(audit, mask):
    return {link for col, cells in audit.columns.items() if col not in mask
            for link in combinations(sorted(cells), 2)}


def bounds(audit, verified, candidate):
    assert verified and set(verified) <= set(candidate)
    always_lower = set.intersection(*(link_set(audit, mask) for mask in candidate))
    always_upper = set.intersection(*(link_set(audit, mask) for mask in verified))
    any_lower = set.union(*(link_set(audit, mask) for mask in verified))
    any_upper = set.union(*(link_set(audit, mask) for mask in candidate))
    return {"verified_masks": verified, "possible_masks": candidate,
            "always_lower": sorted(always_lower), "always_upper": sorted(always_upper),
            "any_lower": sorted(any_lower), "any_upper": sorted(any_upper),
            "sometimes_lower": sorted(any_lower - always_upper),
            "sometimes_upper": sorted(any_upper - always_lower),
            "never_lower": sorted(link_set(audit, ()) - any_upper),
            "never_upper": sorted(link_set(audit, ()) - any_lower)}


def decisions(deadline):
    audit, _ = archive_eye()
    combined = tuple(map(tuple, load(RESULTS / "frontier.json")["combined_masks"]))
    report = load(RESULTS / "classification.json")
    cards = tuple((p, glyph) for p, row in enumerate(audit.rows) for glyph in sorted(set(row)))
    counts, verified, possible = {}, [], []
    for row in report["decisions"]:
        assert process_time() < deadline
        mask = tuple(row["deletions"])
        status = row["status"]
        assert mask in combined and mask not in counts
        checks = {"status": status, "mask": mask, "links": len(link_set(audit, mask))}
        if status == "FEASIBLE":
            checks["physical"] = audit.witness(row)
            checks["independent"] = grouped_replay(audit, row)
            assert checks["physical"]["links"] == checks["links"]
            assert checks["independent"]["reachable_orbit_size"] == 83
            verified.append(mask)
        elif status == "EXHAUSTED":
            kept = set(audit.columns) - set(mask)
            _, forms = original_forms(audit, kept, 83, cards, deadline)
            name = row["cover"]
            path = ROOT / name if "/" in name else RESULTS / f"cover_{int_mask(mask)}.json"
            checks["verified_branch_nodes"] = verify_cover(load(path), forms, 83, deadline)
        else:
            assert status == "UNKNOWN"
        if status != "EXHAUSTED":
            possible.append(mask)
        counts[mask] = checks
    assert sorted(counts) == sorted(combined)
    return {"decisions": [counts[mask] for mask in sorted(counts)],
            "full_orbit_links": bounds(audit, verified, possible),
            "all_orbit_links": bounds(audit, verified, combined),
            "all_orbit_scope": "integer cover allows only the enumerated masks at any orbit size"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("frontier", "decisions"))
    args = parser.parse_args()
    began = process_time()
    if args.stage == "frontier":
        controls = {"support_covers": cover_controls(), "integer_lifts": integer_controls()}
        report = {**frontier(began + 300), "controls": controls}
        target = RESULTS / "frontier.json"
    else:
        report = decisions(began + 250)
        target = RESULTS / "replay.json"
    report["cpu_seconds"] = process_time() - began
    store(target, report)
    print(target.name, report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
