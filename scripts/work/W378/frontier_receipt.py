"""Publish original-row certificates and independently cover the six-mask frontier."""

from time import process_time

from model import GENERATED, RESULTS
from repair_audit import archive_eye, historical
from repair_witness import hit_candidate
from replay import direct_prefix
from solve import load, store
from split_start import BudgetReached


def main():
    began = process_time()
    deadline = began + 60
    audit, keys = archive_eye()
    frontier = load(RESULTS / "frontier_field.json")
    assert frontier["unclassified"] == 0
    open_masks = [tuple(row["deletions"]) for row in frontier["open"]]
    historical_entries, _ = historical(load)
    primary_entries = load(GENERATED / "search_proofs.json")[:frontier["started_with_primary_cuts"]]
    frontier_entries = load(GENERATED / "frontier_cuts.json")
    assert len(frontier_entries) == frontier["extra_proofs"]
    checked = primary_entries + frontier_entries
    terms = 0
    for entry in checked:
        if process_time() >= deadline:
            raise BudgetReached
        terms += direct_prefix(audit, entry)
    supports = [entry["support"] for entry in historical_entries + checked]
    assert all(all(set(mask).intersection(support) for support in supports) for mask in open_masks)
    alternate = hit_candidate(supports, audit.eligible, 6, open_masks, deadline)
    assert alternate is None
    data = {"prime": 83, "certificates": checked, "prefix_terms": terms,
            "historical_supports": len(historical_entries), "open_masks": open_masks,
            "common_deletions": sorted(set(open_masks[0]).intersection(*map(set, open_masks[1:]))),
            "independent_cover": "all other masks of size at most six excluded",
            "column_ids": keys, "cpu_seconds": process_time() - began}
    store(RESULTS / "frontier_certificates.json", data)
    print("verified", len(checked), "certificates and", len(open_masks), "open masks",
          "CPU", data["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
