"""Optimize constructive whole-column repairs by checked lazy constraints."""

from collections import Counter
import json
import resource
from time import monotonic

from model import ARCHIVE, NAME, GENERATED, RESULTS, all_cpu, eye_problem, finish, projection
from model import remove_unsatisfied
from repair_audit import Independent, OLD_WITNESSES, historical, lower_audit
from split_start import BudgetReached


def load(path):
    return json.loads(path.read_text())


def store(path, value):
    data = json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    if path.parent == RESULTS:
        assert len(data.encode()) < 2 ** 20
    temporary = path.with_suffix(".tmp")
    temporary.write_text(data)
    temporary.replace(path)


def find_mask(cuts, eligible, budget, tested, priority, stop):
    """Choose one Boolean assignment hitting every checked collision cut."""
    clauses = tuple(sorted({tuple(entry["support"]) for entry in cuts},
                           key=lambda col: (len(col), col)))
    masks = tuple((sum(1 << c for c in col), col) for col in clauses)
    miss = {sum(1 << c for c in removed) for removed in tested}
    seen = set()
    ascending = sorted(eligible, key=lambda col: (col not in priority, col))

    def visit(selected, size):
        if selected in seen:
            return None
        seen.add(selected)
        if len(seen) % 128 == 1:
            stop()
        missing = [(mask, columns) for mask, columns in masks if selected & mask == 0]
        if not missing and selected not in miss:
            return tuple(col for col in sorted(eligible) if selected & (1 << col))
        slots = budget - size
        if not slots:
            return None
        packed = packing = 0
        for mask, columns in missing:
            if packed & mask == 0:
                packing += 1
                if packing > slots:
                    return None
                packed |= mask
        if missing:
            frequency = Counter(col for _, columns in missing for col in columns)
            _, smallest = missing[0]
            options = sorted(smallest, key=lambda col: (col not in priority, -frequency[col], col))
        else:
            options = ascending
        for col in options:
            bit = 1 << col
            if selected & bit:
                continue
            witness = visit(selected | bit, size + 1)
            if witness is not None:
                return witness
        return None

    return visit(0, 0), len(seen)


def run():
    began, wall_start = all_cpu(), monotonic()
    cap = began + 2380
    resource.setrlimit(resource.RLIMIT_CPU, (2385, 2385))
    menu, _, keys = eye_problem()
    audit = Independent(menu.rows, menu.columns, menu.anchors)
    cuts, original_proofs = historical(load)
    archived_proof_terms = sum(audit.proof(entry) for entry in cuts)
    archive_checks = {}
    best = None
    for name in OLD_WITNESSES:
        data = load(ARCHIVE / f"{name}.json")
        if "column_ids" in data:
            assert data["column_ids"] == [list(key) for key in keys]
        selected = data["selected"]
        archive_checks[name] = {"deletions": selected["deletions"], "replay": audit.witness(selected)}
        if best is None or len(selected["deletions"]) < len(best["deletions"]):
            best = selected

    def stop():
        if all_cpu() >= cap:
            raise BudgetReached

    possible, nodes = lower_audit(cuts, 5, stop)
    assert not possible
    assert len(best["deletions"]) == 16
    archived_target = load(ARCHIVE / "constructive_retention.json")
    target = tuple(sorted(menu.removable - set(archived_target["retained"])))
    assert len(target) == 6 and all(set(target).intersection(cut["support"]) for cut in cuts)
    report = {"scope": NAME, "eligible": 225, "anchors": 146, "unlinked": [6, 68],
              "historical_proofs": original_proofs, "historical_minimal_supports": len(cuts),
              "historical_proof_terms": archived_proof_terms, "historical_floor_nodes": nodes,
              "archive_witnesses": archive_checks, "target": target, "bounds": [6, 16],
              "attempts": [], "levels": [], "incumbents": [], "capped": False}
    selected_masks, deferred, new_proofs = set(), set(), []

    def save():
        report["cpu_seconds"] = all_cpu() - began
        report["wall_seconds"] = monotonic() - wall_start
        report["selected"] = best
        store(GENERATED / "search_proofs.json", new_proofs)
        store(RESULTS / "solve.json", report)

    def try_mask(removed, local, exact):
        nonlocal best
        stop()
        remaining = cap - all_cpu() - 3
        if remaining <= 1:
            raise BudgetReached
        local = min(local, remaining / 2)
        exact = min(exact, remaining - local)
        removed = tuple(sorted(removed))
        selected_masks.add(removed)
        kept = set(menu.columns) - set(removed)
        # Sparse field elimination is small relative to a native completion slice.
        words, forms, proof = projection(menu, kept, 83, float("inf"))
        entry = {"deletions": removed}
        report["attempts"].append(entry)
        if proof is not None:
            support = menu.dependencies(proof, words, kept)
            certificate = {"support": support, "proof": proof, "modulus": 83}
            assert not set(removed).intersection(support)
            entry.update(status="COLLISION", support=support, terms=audit.proof(certificate))
            if not any(set(old["support"]) <= set(support) for old in cuts):
                cuts.append(certificate)
                new_proofs.append(certificate)
            return "COLLISION"
        witness, result = finish(menu, kept, forms, 83, best["witness"], local, exact,
                                 378001 + len(report["attempts"]))
        entry.update(result)
        if witness is None:
            deferred.add(removed)
            return result["status"]
        deferred.discard(removed)
        chosen, normalized = remove_unsatisfied(menu, kept, witness)
        proposal = {"deletions": chosen, "witness": normalized}
        checks = audit.witness(proposal)
        entry["checked_cost"] = len(chosen)
        if len(chosen) < len(best["deletions"]):
            best = proposal
            report["bounds"][1] = len(chosen)
            report["incumbents"].append({"deletions": chosen, "replay": checks,
                                         "cpu_seconds": all_cpu() - began})
            print("incumbent", chosen, "CPU", round(all_cpu() - began, 3), flush=True)
            save()
        return "FEASIBLE"

    def run_level(degree):
        level = {"cap": degree, "tested": 0, "collision_free": 0, "selection_nodes": 0}
        report["levels"].append(level)
        while level["tested"] < 128 and level["collision_free"] < 12:
            search_deadline = min(cap, all_cpu() + 16)

            def limit_selection():
                if all_cpu() >= search_deadline:
                    raise BudgetReached

            try:
                mask, count = find_mask(cuts, menu.removable, degree, selected_masks, target,
                                        limit_selection)
            except BudgetReached:
                level["selection_capped"] = True
                return
            level["selection_nodes"] += count
            if mask is None:
                level["remaining_untried"] = False
                return
            level["tested"] += 1
            status = try_mask(mask, 2, 3)
            level["collision_free"] += status != "COLLISION"
            if len(best["deletions"]) <= degree:
                return

    print("verified archive", len(cuts), "supports", report["bounds"], "target", target, flush=True)
    save()
    # An incumbent probe after the exact target explores the nearest relaxations.
    try:
        try_mask(target, 30, 45)
        if len(best["deletions"]) > 6:
            incumbent = set(best["deletions"])
            rest = sorted(menu.removable - set(target), key=lambda col: (col not in incumbent, col))
            for col in rest:
                if len(best["deletions"]) <= 7:
                    break
                try_mask((*target, col), 2, 3)
                # Retain the cheapest objective until the Boolean pass can
                # investigate a wider set of bases, including other size-six masks.
                if len(report["attempts"]) >= 25:
                    break
        for degree in range(6, 16):
            if degree >= len(best["deletions"]):
                break
            run_level(degree)
            save()
            print("level", report["levels"][-1], "CPU", round(all_cpu() - began, 3), flush=True)
        for mask in sorted(deferred, key=lambda mask: (len(mask), mask)):
            if len(mask) >= len(best["deletions"]):
                break
            try_mask(mask, 12, 25)
            if len(best["deletions"]) == 6:
                break
    except BudgetReached:
        report["capped"] = True
    report["unresolved_sizes"] = dict(sorted(Counter(map(len, deferred)).items()))
    report["new_proofs"] = len(new_proofs)
    report["serialized_witness_replay"] = audit.witness(best)
    save()
    print("primary", report["bounds"], len(report["attempts"]), len(new_proofs),
          report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    run()
