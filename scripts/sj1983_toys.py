"""Compare the support SAT join and its parent with exact physical toy keys."""
from pathlib import Path
import sys

from cb1978_model import FAMILIES
from cb1978_validate import enumerate_all, toy
from ft1578_runtime import write
from jc1962_toys import exhaust
from jl1966_model import build as baseline
from sj1983_model import build


def moved(witness):
    return {p for p, src in enumerate(witness["separator_row"]) if p != src}


def validate(path):
    rows = []
    for variant in range(24):
        seed = 1983000 + variant
        case = toy(seed, variant)
        expected = {tuple(tuple(witness[name]) for name in ("q", "separator_row", "sites")): witness
                    for witness in exhaust(case)}
        for model in (baseline(case), build(case), build(case, families=FAMILIES)):
            found, _ = enumerate_all(model, case)
            assert expected == found, (seed, len(expected), len(found))
        reference = moved(next(iter(expected.values()))) if expected else set(range(case["width"]))
        inside = tuple(sorted(reference))
        outside = tuple(sorted(set(range(case["n"])) - reference))
        wrong = (*inside[1:], outside[0])
        for supplied_in, supplied_out in ((inside, outside), (inside[:1], ()), (wrong, ())):
            found, _ = enumerate_all(build(case, support_in=supplied_in, support_out=supplied_out), case)
            filtered = {key: witness for key, witness in expected.items()
                        if set(supplied_in) <= moved(witness) and not set(supplied_out) & moved(witness)}
            assert found == filtered, (seed, supplied_in, supplied_out)
        found, _ = enumerate_all(build(case, support_in=wrong, relative_support=False), case)
        filtered = {key: witness for key, witness in expected.items()
                    if any({(p - offset) % case["n"] for p in wrong} <= moved(witness)
                           for offset in range(case["n"]))}
        assert found == filtered, (seed, "unknown offset")
        rows.append(dict(seed=seed, n=case["n"], width=case["width"], keys=len(expected)))
    assert sum(row["keys"] > 0 for row in rows) >= 12
    write(path, dict(status="PASS", cases=rows, comparisons=7 * len(rows),
                     reference_keys=sum(row["keys"] for row in rows)))


if __name__ == "__main__":
    validate(Path(sys.argv[1]))
