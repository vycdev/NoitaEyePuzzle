"""Audit whether the six-deletion obstruction certificates hold over integers."""

from time import process_time

from frontier import as_mask
from model import Columns, RESULTS, projection
from repair_audit import Independent, archive_eye
from replay import direct_prefix
from solve import load, store
from split_start import BudgetReached
from column_repair import first_collision


def center(entry):
    prime = entry["modulus"]
    proof = entry["proof"]
    terms = [[p, t, w if w <= prime // 2 else w - prime] for p, t, w in proof["terms"]]
    return {"support": entry["support"], "proof": {**proof, "terms": terms}}


def qualify():
    tests = (
        (((0, 1, 0, 2),), {0: ((0, 2), (0, 4))}, True),
        (((0, 1, 2, 3),), {0: ((0, 2), (0, 3), (0, 4))}, False),
    )
    for rows, columns, expected in tests:
        menu = Columns(rows, columns, ())
        audit = Independent(rows, columns, ())
        words, _, proof = projection(menu, set(columns), 3, process_time() + 2)
        assert proof is not None
        entry = {"modulus": 3, "support": sorted(columns), "proof": proof}
        direct_prefix(audit, entry)
        try:
            direct_prefix(audit, center(entry))
        except AssertionError:
            matches = False
        else:
            matches = True
        assert matches == expected
        integer = first_collision(menu, words, process_time() + 2)
        assert bool(integer) == expected
    return len(tests)


def main():
    began = process_time()
    deadline = began + 150
    checks = qualify()
    audit, _ = archive_eye()
    bundle = load(RESULTS / "frontier_certificates.json")
    masks = load(RESULTS / "frontier.json")["masks"]
    candidates = [(as_mask(mask), mask) for mask in masks]
    open_field = {as_mask(mask) for mask in bundle["open_masks"]}
    proofs, cuts = [], []
    rejected = 0
    for entry in bundle["certificates"]:
        lifted = center(entry)
        try:
            direct_prefix(audit, lifted)
        except AssertionError:
            rejected += 1
        else:
            proofs.append(lifted)
            cuts.append(as_mask(lifted["support"]))
    centered_proofs = len(proofs)
    ruled_by_centering = sum(any(bits & cut == 0 for cut in cuts) for bits, _ in candidates)
    menu = Columns(audit.rows, audit.columns, audit.anchors)
    no_integer_pair, pending = [], []
    fresh = checked = 0
    for bits, mask in candidates:
        if bits in open_field:
            continue
        if any(bits & cut == 0 for cut in cuts):
            continue
        if process_time() >= deadline:
            pending.append(mask)
            continue
        kept = set(menu.columns) - set(mask)
        words = menu.partition(kept)
        try:
            proof = first_collision(menu, words, deadline)
        except BudgetReached:
            pending.append(mask)
            continue
        checked += 1
        if not proof:
            no_integer_pair.append(mask)
            continue
        support = menu.dependencies(proof, words, kept)
        entry = {"support": support, "proof": proof}
        direct_prefix(audit, entry)
        proofs.append(entry)
        cuts.append(as_mask(support))
        fresh += 1
    ruled_out = sum(any(bits & cut == 0 for cut in cuts) for bits, _ in candidates)
    assert ruled_out + len(no_integer_pair) + len(pending) + len(open_field) == len(candidates)
    report = {"controls": checks, "centered_proofs": centered_proofs, "did_not_center": rejected,
              "ruled_by_centering": ruled_by_centering, "ruled_out": ruled_out,
              "fresh_integer_checks": checked, "fresh_proofs": fresh, "known_field_open": len(open_field),
              "additional_no_integer_pair": no_integer_pair, "pending": pending,
              "cpu_seconds": process_time() - began}
    store(RESULTS / "integer_frontier.json", report)
    if fresh:
        store(RESULTS / "integer_frontier_certificates.json", {"proofs": proofs[centered_proofs:]})
    print({**report, "additional_no_integer_pair": len(no_integer_pair), "pending": len(pending)}, flush=True)


if __name__ == "__main__":
    main()
