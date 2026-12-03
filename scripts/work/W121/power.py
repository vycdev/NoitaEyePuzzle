"""Exact partial-obstruction power under uniform permutation and support nulls."""

from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
import json
from math import comb, factorial
from pathlib import Path
from time import perf_counter

from inventory import allowed, shape_by_powers
from replay import classify
from screen import OUT, save


@lru_cache(maxsize=None)
def fillings(open_slots, forbidden_fixed):
    """Bijections on unmapped positions, omitting the stated diagonal cells."""
    assert 0 <= forbidden_fixed <= open_slots
    return sum(
        (-1)**j * comb(forbidden_fixed, j) * factorial(open_slots - j)
        for j in range(forbidden_fixed + 1)
    )


def graph_types(disclosed, permit_loops):
    loop_counts = range(disclosed + 1) if permit_loops else [0]
    for loops in loop_counts:
        after_loops = disclosed - loops
        for closed_two in range(after_loops // 2 + 1):
            after_twos = after_loops - 2 * closed_two
            for closed_three in range(after_twos // 3 + 1):
                if closed_two and closed_three:
                    continue
                available = after_twos - 3 * closed_three
                for two_edge in range(available // 2 + 1):
                    one_edge = available - 2 * two_edge
                    yield loops, one_edge, two_edge, closed_two, closed_three


def no_obstruction(size, disclosed, derangement, inventory):
    """Count complete null permutations which survive each partial test."""
    residual = size - disclosed
    primary = exact = 0
    for loops, one_edge, two_edge, c2, c3 in graph_types(disclosed, not derangement):
        paths = one_edge + two_edge
        if paths > residual:
            continue
        labelled = factorial(disclosed) * factorial(residual) // factorial(residual - paths)
        symmetry = factorial(loops) * factorial(one_edge) * factorial(two_edge)
        symmetry *= 2**c2 * factorial(c2) * 3**c3 * factorial(c3)
        distinct, remainder = divmod(labelled, symmetry)
        assert remainder == 0
        complete = fillings(residual, residual - paths if derangement else 0)
        count = distinct * complete
        primary += count
        identity = disclosed == loops
        two = not (two_edge or c3) and loops <= inventory["two"][1] and paths + c2 <= inventory["two"][2]
        three = not c2 and loops <= inventory["three"][1] and paths + c3 <= inventory["three"][2]
        if identity or two or three:
            exact += count
    total = fillings(size, size if derangement else 0)
    assert 0 <= exact <= primary <= total
    return {"total": total, "primary_survive": primary, "exact_survive": exact}


def check_tiny():
    size = 6
    inventory = {"identity": (1, 6, 0), "two": (2, 2, 2), "three": (3, 0, 2)}
    checked = 0
    for q in range(size + 1):
        full_maps = list(permutations(range(size)))
        legal_projections = {full[:q] for full in full_maps if shape_by_powers(full, inventory)}
        for derangement in (False, True):
            nulls = [
                full for full in full_maps
                if not derangement or all(i != j for i, j in enumerate(full))
            ]
            primary_survive = 0
            exact_survive = 0
            for full in nulls:
                rows = [(0, i, i, j) for i, j in enumerate(full[:q])]
                primary_survive += not classify(rows)[3]
                exact_survive += full[:q] in legal_projections
            assert no_obstruction(size, q, derangement, inventory) == {
                "total": len(nulls), "primary_survive": primary_survive, "exact_survive": exact_survive,
            }
            checked += len(nulls)
    return checked


def curve(size, max_disclosed, derangement, inventory):
    rows = []
    for q in range(max_disclosed + 1):
        result = no_obstruction(size, q, derangement, inventory)
        row = {"disclosed": q, **result}
        for kind in ("primary", "exact"):
            row[f"{kind}_rejection"] = 1 - result[f"{kind}_survive"] / result["total"]
            if rows:
                assert result[f"{kind}_survive"] <= rows[-1][f"{kind}_survive"]
        rows.append(row)
    return rows


def probability(row, kind):
    return Fraction(row["total"] - row[f"{kind}_survive"], row["total"])


def check_observed(cases, curves):
    comparisons = {}
    for arm in ("unrestricted", "equal-support"):
        expected = {"primary": Fraction(), "exact": Fraction()}
        observed = {"primary": 0, "exact": 0}
        for case in cases:
            answer = case["answers"][arm]
            if arm == "unrestricted":
                index = len(set(case["disclosed_left"]))
                row = curves["unrestricted"][index]
            else:
                support = sum(i != j for i, j in enumerate(answer["oracle_map"]))
                index = answer["moved_observed"]
                assert index == case["answers"]["single"]["moved_observed"]
                if not support:
                    assert not index and answer["fixed"]["admissible"]
                    continue
                row = curves[f"support_{support}"][index]
            for kind in expected:
                expected[kind] += probability(row, kind)
            observed["primary"] += bool(answer["fixed"]["primary"])
            observed["exact"] += not answer["fixed"]["admissible"]
        comparisons[arm] = {
            "expected_total": {k: float(v) for k, v in expected.items()},
            "observed_total": observed,
        }
    return comparisons


def main():
    started = perf_counter()
    tiny = check_tiny()
    inventory = allowed(13, 5)
    curves = {"unrestricted": curve(83, 43, False, inventory)}
    for support in (33, 40):
        curves[f"support_{support}"] = curve(support, support, True, inventory)
    floors = {
        model: {
            kind: next((row["disclosed"] for row in rows
                        if probability(row, kind) >= Fraction(4, 5)), None)
            for kind in ("primary", "exact")
        }
        for model, rows in curves.items()
    }
    raw = (OUT / "inventory.json").read_bytes()
    comparisons = check_observed(json.loads(raw)["fresh_cases"], curves)
    summary = {
        "input_sha256": sha256(raw).hexdigest(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "tiny_permutation_disclosures": tiny,
        "80_percent_floors": floors,
        "comparisons": comparisons,
        "seconds_before_write": perf_counter() - started,
    }
    save("power.json", {**summary, "curves": curves})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
