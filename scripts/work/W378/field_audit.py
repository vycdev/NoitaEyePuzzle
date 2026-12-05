"""Audit all six-column masks that survived the verified integer cuts."""

import subprocess
from time import process_time

from frontier import as_mask
from model import Columns, GENERATED, RESULTS, all_cpu, projection
from repair_audit import archive_eye, historical
from replay import direct_prefix
from solve import load, store
from split_start import BudgetReached

BINARY = GENERATED / "frontier_field"


def payload(menu, masks):
    card_index = {card: i for i, card in enumerate(menu.cards)}
    lines = [f"{len(menu.cards)} {len(menu.index)} {len(menu.columns)} {len(masks)}",
             " ".join(str(p) for p, _ in menu.cards)]
    for p, row in enumerate(menu.rows):
        for t, glyph in enumerate(row):
            previous = card_index[p, row[t - 1]] if t else -1
            lines.append(f"{previous} {card_index[p, glyph]}")
    for col in sorted(menu.columns):
        cells = menu.columns[col]
        lines.append(" ".join([str(len(cells)), *(str(menu.index[cell]) for cell in cells)]))
    for mask in masks:
        lines.append(" ".join([str(len(mask)), *map(str, mask)]))
    return "\n".join(lines) + "\n"


def qualify():
    rows = ((0, 1, 0, 2), (0, 3, 0, 4))
    columns = {0: ((0, 2), (0, 4)), 1: ((0, 2), (1, 2)), 2: ((0, 4), (1, 4))}
    menu = Columns(rows, columns, ())
    masks = [tuple(c for c in range(3) if bit & (1 << c)) for bit in range(8)]
    raw = subprocess.run([str(BINARY), "2"], input=payload(menu, masks), text=True,
                         check=True, stdout=subprocess.PIPE).stdout
    native = [tuple(map(int, row.split())) for row in raw.splitlines()]
    assert len(native) == len(masks)
    for (index, _, first, last), mask in zip(native, masks):
        assert masks[index] == mask
        assert (first >= 0) == (last >= 0)
        _, forms, proof = projection(menu, set(columns) - set(mask), 83, float("inf"))
        assert (proof is not None) == (first >= 0)
    return len(masks)


def main():
    start = all_cpu()
    control_count = qualify()
    archive, _ = archive_eye()
    menu = Columns(archive.rows, archive.columns, archive.anchors)
    frontier = load(RESULTS / "frontier.json")
    assert not frontier["capped"] and len(frontier["masks"]) == frontier["frontier_size"]
    masks = [tuple(mask) for mask in frontier["masks"]]

    proofs, _ = historical(load)
    asserted = tuple(map(as_mask, masks))
    archived_cuts = [as_mask(entry["support"]) for entry in proofs]
    assert all(all(mask & cut for cut in archived_cuts) for mask in asserted)
    raw = subprocess.run([str(BINARY), "60"], input=payload(menu, masks), text=True,
                         check=True, stdout=subprocess.PIPE).stdout
    native = [tuple(map(int, row.split())) for row in raw.splitlines()]
    assert [row[0] for row in native] == list(range(len(native)))
    reference = []
    observed_cuts = []
    snapshot = load(GENERATED / "search_proofs.json")
    for entry in snapshot:
        direct_prefix(archive, entry)
        observed_cuts.append(as_mask(entry["support"]))
    base_count = len(observed_cuts)
    report = {"controls": control_count, "frontier_size": len(masks), "native_checked": len(native),
              "started_with_primary_cuts": base_count, "open": [], "covered": 0, "native_collisions": 0,
              "native_collision_rank_counts": {}, "proof_audit_capped": False}
    deadline = start + 350
    new_entries = []
    for index, rank, first, last in native:
        if all_cpu() >= deadline:
            report["proof_audit_capped"] = True
            break
        mask = masks[index]
        bits = asserted[index]
        covering = any(bits & cut == 0 for cut in observed_cuts)
        if first < 0:
            assert not covering
            report["open"].append({"deletions": mask, "field_rank": rank})
            if len(reference) < 16:
                _, forms, proof = projection(menu, set(menu.columns) - set(mask), 83,
                                             process_time() + 5)
                assert proof is None and forms is not None
                reference.append(index)
            continue

        assert first < last and menu.cards[first][0] == menu.cards[last][0]
        report["native_collisions"] += 1
        ranks = report["native_collision_rank_counts"]
        ranks[rank] = ranks.get(rank, 0) + 1
        if not covering:
            kept = set(menu.columns) - set(mask)
            try:
                words, _, proof = projection(menu, kept, 83, process_time() + 10)
            except BudgetReached:
                report["proof_audit_capped"] = True
                break
            assert proof is not None
            support = menu.dependencies(proof, words, kept)
            entry = {"modulus": 83, "support": support, "proof": proof}
            assert not bits & as_mask(support)
            direct_prefix(archive, entry)
            observed_cuts.append(as_mask(support))
            new_entries.append(entry)
        report["covered"] += 1

    report["unclassified"] = len(masks) - report["covered"] - len(report["open"])
    report["extra_proofs"] = len(new_entries)
    report["independent_nocollision_checks"] = len(reference)
    report["cpu_seconds"] = all_cpu() - start
    store(RESULTS / "frontier_field.json", report)
    store(GENERATED / "frontier_cuts.json", new_entries)
    print({key: value for key, value in report.items() if key != "open"})
    print("first open", report["open"][:4], flush=True)


if __name__ == "__main__":
    main()
