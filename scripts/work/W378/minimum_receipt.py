"""Verify tightness of a minimum witness and replay each single restoration."""

from time import process_time

from integer_frontier import center
from model import RESULTS
from repair_audit import archive_eye, historical
from replay import direct_prefix, grouped_replay
from solve import load, store


def main():
    began = process_time()
    audit, keys = archive_eye()
    proof_bundle = load(RESULTS / "frontier_certificates.json")
    selected = load(RESULTS / "weighted.json")["selected"]
    removed = set(selected["deletions"])
    assert len(removed) == 6 and list(sorted(removed)) in proof_bundle["open_masks"]
    replay = audit.witness(selected)
    crosscheck = grouped_replay(audit, selected)
    historical_entries, _ = historical(load)
    available = historical_entries + [center(entry) for entry in proof_bundle["certificates"]]
    outcomes = []
    for restored in sorted(removed):
        failed = (entry for entry in available if set(entry["support"]) & removed == {restored})
        proof = min(failed, key=lambda e: (len(e["support"]), len(e["proof"]["terms"]), e["support"]))
        assert audit.proof(proof) == direct_prefix(audit, proof)
        outcomes.append({"restored_column": restored, "pattern": keys[restored], **proof})
    report = {"deletions": sorted(removed), "witness_replay": replay, "alternative_replay": crosscheck,
              "restoration_proofs": outcomes, "cpu_seconds": process_time() - began}
    store(RESULTS / "minimum.json", report)
    print("minimum", report["deletions"], "single restorations", len(outcomes),
          "distinct proof links", [len(p["support"]) for p in outcomes],
          "CPU", report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
