"""Withdrawal coverage and archived geometry for chart-free contradictions."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import time

import replay as audit
import periodic as primary
import relaxations as relax

REPAIR = primary.ROOT / "results/windowimply_2013_20261128/STAGE0.json"


def audit_injectivity(rows, bodies):
    by_row = {}
    by_alignment = defaultdict(set)
    for row, links in rows.items():
        by_row[row] = set()
        for (u, a), (v, b) in links:
            labels = bodies[u][a], bodies[v][b]
            by_row[row].add(labels)
            by_alignment[(u, v, b-a)].add(labels)
    for arrows in (*by_row.values(), *by_alignment.values()):
        assert len(arrows) == len({x for x, _ in arrows}) == len({y for _, y in arrows})
    return len(by_row), len(by_alignment)


def archived_rows(raw):
    archive = json.loads(REPAIR.read_text())
    lengths = archive["layout"]["lengths"]
    windows = archive["layout"]["windows"]
    assert tuple(lengths) == primary.LENGTHS and len(windows) == 18
    final = {}
    for catalog, (a, lo, b, start, width) in enumerate(windows, 1):
        assert 0 < width and 0 <= lo < lo + width <= lengths[a]
        assert 0 <= start < start + width <= lengths[b]
        final[catalog] = [((a, lo+i), (b, start+i)) for i in range(width)]

    rewound = {row: set(links) for row, links in final.items()}
    for edit in reversed(archive["extra_removals"]):
        before = set().union(*rewound.values())
        for record in edit["removed_occurrences"]:
            older = {((a, i), (b, j)) for a, i, b, j in record["pairs"]}
            assert not rewound[record["window"]].intersection(older)
            rewound[record["window"]].update(older)
        after = set().union(*rewound.values())
        assert after - before == {((a, i), (b, j)) for a, i, b, j in edit["lost_unique_pairs"]}

    four_trim = {frozenset(links[4:-4]): row for row, links in raw.items()}
    assert len(four_trim) == 18
    parents = {old: four_trim[frozenset(links)] for old, links in rewound.items()}
    assert set(parents.values()) == set(raw)
    restored = {parent: final[old] for old, parent in parents.items()}
    repaired = {row: restored[row] for row in sorted(restored)}
    assert all(set(links).issubset(raw[row]) for row, links in repaired.items())
    assert len(audit.registration(repaired)) == 246
    return repaired, parents, len(archive["extra_removals"])


def primary_layout(audited):
    rows = []
    for row, pairs in audited.items():
        start, stop = pairs[0], pairs[-1]
        ends = tuple((left[0], left[1], right[1] + 1) for left, right in zip(start, stop))
        widths = [hi - lo for _, lo, hi in ends]
        assert all(width == len(pairs) for width in widths)
        rows.append((f"P{row:02}", ends))
    return rows


def repaired_menu(bodies, coords, raw):
    repaired, parents, edits = archived_rows(raw)
    validated = audit_injectivity(repaired, bodies)
    settings = list(product((False, True), repeat=3))
    outcomes = {}
    for period in primary.PERIODS:
        outcomes[period] = {}
        for label, scope in (("training", {r: v for r, v in repaired.items() if r <= 9}),
                             ("all_atlas", repaired)):
            layout = primary_layout(scope)
            outcomes[period][label] = {
                relax.variant_name(*variant): relax.audit_case(bodies, layout, scope, period, variant, coords)
                for variant in settings
            }
    return {
        "periods": outcomes, "parents": parents, "edits": edits, "injectivity": validated,
        "unique_pairs": len(audit.registration(repaired)),
        "train_pairs": len(audit.registration({r: v for r, v in repaired.items() if r <= 9})),
        "input_sha256": primary.sha(REPAIR),
    }


def raw_menu(bodies, coords, raw, original):
    results = {}
    for period in primary.PERIODS:
        decisions = []
        first_remaining_certificate = None
        for deleted_count in range(3):
            for gone in combinations(range(1, 19), deleted_count):
                rows = {r: v for r, v in raw.items() if r not in gone}
                layout = [row for row in original if int(row[0][1:]) not in gone]
                needs_proof = bool(gone) and first_remaining_certificate is None
                fixed = relax.audit_case(bodies, layout, rows, period, (True, True, False))
                symbolic = relax.audit_case(bodies, layout, rows, period, (True, True, True),
                                            coords if needs_proof else None)
                if needs_proof and symbolic["certificate"]:
                    first_remaining_certificate = {"deleted": gone, "proof": symbolic["certificate"]}
                decisions.append({
                    "deleted": gone, "fixed_inconsistent": fixed["contradiction"],
                    "forced_equalities": symbolic["forced_equalities"],
                    "fixed_rank": fixed["coefficient_rank"], "symbolic_rank": symbolic["coefficient_rank"],
                })
        results[period] = {
            "decisions": decisions,
            "first_surviving_after_deletion": first_remaining_certificate,
            "fixed_consistent_counts": dict(Counter(len(row["deleted"]) for row in decisions
                                                    if not row["fixed_inconsistent"])),
            "symbolic_no_forced_equality_counts": dict(Counter(len(row["deleted"]) for row in decisions
                                                               if not row["forced_equalities"])),
        }
    return results


def run():
    began = time.monotonic()
    raw = audit.passages()
    bodies, coords = audit.reconstruct_eye()
    repaired = repaired_menu(bodies, coords, raw)
    removal = raw_menu(bodies, coords, raw, primary.atlas_rows())
    primary.save("chart_robustness", {
        "repaired": repaired, "deletions": removal,
        "elapsed_seconds": time.monotonic() - began, "finished": primary.utc(),
    })
    for period, cases in removal.items():
        print(period, cases["fixed_consistent_counts"], cases["symbolic_no_forced_equality_counts"])
        for scope, variants in repaired["periods"][period].items():
            print(scope, {
                k: (v["contradiction"], [len(group) for group in v["forced_equalities"]])
                for k, v in variants.items()
            })


if __name__ == "__main__":
    run()
