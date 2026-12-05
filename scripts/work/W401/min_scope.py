"""Find the fewest registered cores that reject all predeclared optical charts."""

import argparse
import base64
import json
from itertools import combinations
from time import perf_counter

from geometry import OUTPUT, load_geometry, write_json
from linear import system
from physical_charts import chart_menu, evaluate
from relax import design_matrix
from replay import FIELD, confirm_conflict, echelon, load_csv_geometry, weighed_sum
from replay_charts import alternate_charts, glyph_forms
from replay_relax import rebuild
from replay_robust import reverse_dependencies
from robust import dependencies


def screen():
    start = perf_counter()
    geometry = load_geometry()
    recipes = chart_menu()
    assert recipes[0][2] == list(range(FIELD))
    _, _, matrix = design_matrix(geometry, "E")
    ranks = [s.rank for s in geometry.sites]
    rhs = [(ranks[c.right] - ranks[c.left]) % FIELD for c in geometry.columns]
    for size in range(1, 5):
        entries, universal = [], []
        examined_all = True
        for selected in combinations(range(1, 19), size):
            if perf_counter() - start >= 600:
                examined_all = False
                break
            ids = [i for i, c in enumerate(geometry.columns) if c.passage in selected]
            fit = system(matrix, rhs, ids)
            item = {"cores": selected, "rank": fit.rank, "canonical_conflict": fit.conflict}
            if fit.conflict is not None:
                mapping = [[(ids[i], k) for i, k in w] for w in dependencies([matrix[i] for i in ids])]
                outcome = evaluate(geometry.columns, mapping, ranks, recipes)
                compatible = outcome["compatible"]
                compact = bytearray()
                for proof in outcome["certificates"]:
                    compact.extend((0, 0) if proof is None else (proof[0] + 1, proof[1]))
                item["optical"] = {"dependency_recipes": mapping, "compatible": compatible,
                                   "certificate_bytes_base64": base64.b64encode(compact).decode("ascii")}
                if not compatible:
                    universal.append(selected)
            entries.append(item)
        receipt = {"size": size, "complete": examined_all, "scopes": entries, "universal": universal,
                   "cumulative_seconds": round(perf_counter() - start, 6)}
        # Partition rows into compact receipts if a larger cardinality yields many chart scans.
        for part, offset in enumerate(range(0, len(entries), 100)):
            write_json(f"min_scope_{size}_{part:02d}.json", {"size": size, "scopes": entries[offset:offset + 100]})
        write_json(f"min_scope_summary_{size}.json", {k: v for k, v in receipt.items() if k != "scopes"} |
                   {"scopes": len(entries), "tested_optical": sum("optical" in row for row in entries)})
        print(size, len(entries), universal, flush=True)
        if universal or not examined_all:
            break


def verify_optical(columns, selected, matrix, physical, charts):
    scope, optical = selected
    stored = optical["dependency_recipes"]
    lab_rows, rank = reverse_dependencies([matrix[j] for j in scope])
    assert len(lab_rows) == len(stored) == len(scope) - rank
    for proof in stored:
        assert not any(weighed_sum(matrix, proof, scope)[:-1])
    reverse = [[(scope[i], k) for i, k in w] for w in lab_rows]
    reverse_forms = [r for r in glyph_forms(columns, reverse, physical) if r]
    primary_forms = glyph_forms(columns, stored, physical)
    code = base64.b64decode(optical["certificate_bytes_base64"], validate=True)
    assert len(code) == 2 * len(charts)
    compatible = []
    for i, chart in enumerate(charts):
        possible = all(sum(chart[g] * v for g, v in form.items()) % FIELD == 0 for form in reverse_forms)
        proof_id, residue = code[2 * i:2 * i + 2]
        if possible:
            assert proof_id == residue == 0
            compatible.append(i)
        else:
            assert proof_id and residue == sum(chart[g] * v for g, v in primary_forms[proof_id - 1].items()) % FIELD != 0
    assert compatible == optical["compatible"]
    return not compatible


def replay():
    start = perf_counter()
    sites, columns, _, _, _ = load_csv_geometry()
    recipes = alternate_charts()
    charts = [c for _, _, c in recipes]
    eyes = [s[-1] for s in sites]
    _, _, matrix, _ = rebuild(sites, columns, eyes, "E", charts[0])
    controls = json.loads((OUTPUT / "physical_charts_controls.json").read_text())["cases"]
    replayed, universal, menus = 0, [], []
    for size in range(1, 5):
        path = OUTPUT / f"min_scope_summary_{size}.json"
        if not path.exists():
            break
        summary = json.loads(path.read_text())
        entries = []
        for part in range((summary["scopes"] + 99) // 100):
            entries.extend(json.loads((OUTPUT / f"min_scope_{size}_{part:02d}.json").read_text())["scopes"])
        expected = [list(t) for t in combinations(range(1, 19), size)]
        assert [x["cores"] for x in entries] == expected[:len(entries)]
        assert summary["complete"] == (len(entries) == len(expected))
        completed, optical_count, found = 0, 0, []
        for item in entries:
            if perf_counter() - start >= 600:
                break
            subset = item["cores"]
            ids = [i for i, c in enumerate(columns) if c[0] in subset]
            pivots, _, mismatch = echelon(matrix, ids)
            assert len(pivots) == item["rank"] and mismatch == bool(item["canonical_conflict"])
            if mismatch:
                confirm_conflict(matrix, item["canonical_conflict"], ids)
                optical_count += 1
                if verify_optical(columns, (ids, item["optical"]), matrix, eyes, charts):
                    for pack in controls:
                        chart = charts[pack["setting"]]
                        _, _, numeric, _ = rebuild(sites, columns, pack["physical"], "E", chart)
                        assert echelon(numeric, ids)[2] == 0
                        replayed += 1
                    found.append(subset)
            else:
                assert "optical" not in item
            completed += 1
        menus.append({"size": size, "scopes_verified": completed, "optical_verified": optical_count,
                      "complete": completed == len(expected)})
        universal.extend(found)
        if completed == len(entries):
            assert found == summary["universal"] and optical_count == summary["tested_optical"]
        if found or completed != len(expected):
            break
    result = {"menus": menus, "universal": universal, "control_scope_replays": replayed,
              "seconds": round(perf_counter() - start, 6)}
    write_json("replay_min_scope.json", result)
    print(result, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    if args.stage == "screen":
        screen()
    else:
        replay()


if __name__ == "__main__":
    main()
