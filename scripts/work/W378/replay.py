"""Reopen the serialized repair and audit its endpoints from CSV alone."""

import argparse
from collections import Counter
import resource
from time import process_time

from model import ARCHIVE, GENERATED, RESULTS
from repair_audit import OLD_WITNESSES, archive_eye, historical, lower_audit
from repair_witness import hit_candidate
from solve import load, store
from split_start import BudgetReached
from tagged_decks import verify_physical


def direct_prefix(audit, entry):
    """Expand the literal prefixes, independently of suffix-carry certificates."""
    kept = audit.anchors | set(entry["support"])
    labels = audit.labels(kept)
    remainder = Counter()
    seen = set()
    for p, t, coefficient in entry["proof"]["terms"]:
        assert (p, t) in labels and (p, t) not in seen and coefficient
        seen.add((p, t))
        remainder["start", p] -= coefficient
        remainder["glyph", p, audit.rows[p][t - 1]] += coefficient
        for preceding in range(1, t + 1):
            remainder["action", labels[p, preceding]] -= coefficient
    a, b = entry["proof"]["cards"]
    assert a[0] == b[0] and a[1] != b[1]
    expected = {("glyph", *a): 1, ("glyph", *b): -1}
    modulus = entry.get("modulus")
    if modulus:
        expected = {name: coefficient % modulus for name, coefficient in expected.items()}
        remainder = {name: coefficient % modulus for name, coefficient in remainder.items()}
    assert {name: coefficient for name, coefficient in remainder.items() if coefficient} == expected
    return len(seen)


def grouped_replay(audit, selection):
    label = audit.labels(audit.anchors | (audit.eligible - set(selection["deletions"])))
    words = tuple(tuple(label[p, t] for t in range(1, len(row) + 1))
                  for p, row in enumerate(audit.rows))
    return verify_physical(selection["witness"], words, audit.rows, tuple(sorted(audit.alphabet)))


def check_lower(audit, entries, low, high, deadline):
    first_open = None
    checks = []
    for degree in range(low, high):
        def stop():
            if process_time() >= deadline:
                raise BudgetReached

        try:
            possibility, nodes = lower_audit(entries, degree, stop)
            supports = [entry["support"] for entry in entries]
            selected = hit_candidate(supports, audit.eligible, degree, (), deadline)
        except BudgetReached:
            return degree, checks, first_open, True
        assert possibility == (selected is not None)
        checks.append({"degree": degree, "hits_all_cuts": possibility,
                       "include_exclude_nodes": nodes, "cover_example": selected})
        if possibility:
            assert len(selected) <= degree and all(set(selected).intersection(c) for c in supports)
            first_open = selected
            return degree, checks, first_open, False
    return high, checks, first_open, False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=int, default=120)
    args = parser.parse_args()
    began = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu, args.cpu))
    deadline = began + args.cpu - 4
    audit, keys = archive_eye()
    reports = {"historical_witnesses": {}, "proofs": {}, "checks": []}
    for name in OLD_WITNESSES:
        selection = load(ARCHIVE / f"{name}.json")["selected"]
        reports["historical_witnesses"][name] = {
            "deletions": len(selection["deletions"]),
            "orbit": selection["witness"]["orbit_size"],
            "position_replay": audit.witness(selection),
            "alternative_replay": grouped_replay(audit, selection),
        }
    sources = {}
    for filename in ("solve", "transfer", "weighted", "restore"):
        path = RESULTS / f"{filename}.json"
        if path.is_file():
            candidate = load(path)["selected"]
            assert candidate["witness"]["orbit_size"] == 83
            sources[filename] = {"selection": candidate, "check": audit.witness(candidate)}
    chosen = min(sources, key=lambda source: (len(sources[source]["selection"]["deletions"]), source))
    selection = sources[chosen]["selection"]
    reports["stage_witnesses"] = {name: {"deletions": proof["selection"]["deletions"], "check": proof["check"]}
                                 for name, proof in sources.items()}
    report = {"source": chosen, "deletions": selection["deletions"], "qualified_witness": audit.witness(selection),
              "alternative_replay": grouped_replay(audit, selection), "orbit": selection["witness"]["orbit_size"]}
    upper = len(selection["deletions"])
    reports["selected"] = report
    integer, count = historical(load)
    retained = []
    for entry in integer:
        retained.append(entry)
        direct_prefix(audit, entry)
    reports["proofs"]["archived"] = {"raw": count, "minimal": len(integer)}
    lower, checks, first_open, capped = check_lower(audit, integer, 0, upper, deadline)
    assert lower >= 6
    reports["integer_only"] = {"lower": lower, "checks": checks, "first_open": first_open,
                               "capped": capped}
    frontier_path = RESULTS / "frontier_certificates.json"
    if frontier_path.is_file():
        bundle = load(frontier_path)
        new = bundle["certificates"]
    else:
        bundle = None
        new = load(GENERATED / "search_proofs.json")
    verified = 0
    for entry in new:
        if process_time() >= deadline:
            break
        direct_prefix(audit, entry)
        verified += 1
        retained.append(entry)
    reports["proofs"]["new"] = {"supplied": len(new), "verified": verified}
    if lower < upper:
        lower, checks, first_open, capped = check_lower(audit, retained, lower, upper, deadline)
        reports["modulo_83"] = {"lower": lower, "checks": checks, "first_open": first_open,
                                "capped": capped}
    if bundle is not None:
        reports["six_mask_frontier"] = {"open_masks": bundle["open_masks"],
                                        "common_deletions": bundle["common_deletions"],
                                        "prefix_terms": bundle["prefix_terms"]}
    reports["bounds"] = [lower, upper]
    reports["ambient_bounds"] = [reports["integer_only"]["lower"], upper]
    reports["exact"] = upper == lower
    reports["cpu_seconds"] = process_time() - began
    assert len(keys) == 371
    store(RESULTS / "replay.json", reports)
    print("audited", reports["bounds"], "ambient", reports["ambient_bounds"], "proofs",
          reports["proofs"], "CPU", reports["cpu_seconds"])


if __name__ == "__main__":
    main()
