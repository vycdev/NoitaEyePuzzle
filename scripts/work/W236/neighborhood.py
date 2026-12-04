"""Proof-capable Hamming-ball queries around the independently replayed near charts."""

import itertools
from time import process_time

from pysat.solvers import Glucose42

from model import ANCHOR, NAMES, PHASES, RESULTS, at_most, read, write_json
from run import query
from sign import assemble_sign

RADIUS = 8


def audit_cardinality():
    tests = 0
    for limit in range(8):
        mismatch = (1, -2, 3, -4, 5, -6, 7, -8)
        clauses, _ = at_most(mismatch, limit, 8)
        with Glucose42(bootstrap_with=clauses) as kernel:
            for signs in itertools.product((False, True), repeat=8):
                bits = [i if sign else -i for i, sign in enumerate(signs, start=1)]
                actual = kernel.solve(assumptions=bits)
                assert actual == (sum(lit in bits for lit in mismatch) <= limit)
                tests += 1
    return tests


def neighborhood(center):
    def builder(tapes_by_panel, labels, classes=1, anchor=ANCHOR, min_side=1):
        formula = assemble_sign(tapes_by_panel, labels, classes, anchor, min_side)
        mismatch = [-bits[0] if glyph in center else bits[0]
                    for glyph, bits in formula.glyphs.items() if glyph != anchor]
        bound, size = at_most(mismatch, RADIUS, formula.size)
        formula.clauses.extend(bound)
        formula.size = size
        return formula

    return builder


def main():
    began = process_time()
    count = audit_cardinality()
    print("Signed cardinality audits:", count, flush=True)
    for label, phases in (("common_2", (2,)), ("mixed", PHASES)):
        candidate = read(RESULTS / f"eye_witness_{label}.json")["rows"][0]
        if candidate["defects"] != 3:
            raise ValueError("the candidate differs from the registered center")
        center = set(candidate["members"])
        name = f"eye_neighborhood_{label}"
        row = query(name, [phases] * len(NAMES), 45, 25, builder=neighborhood(center))
        row.update(center=sorted(center), radius=RADIUS, signed_cardinality_audits=count)
        if row["status"] == "SAT":
            actual = {g for g, color in row["witness"]["chart"] if color == 0}
            row["distance"] = len(center ^ actual)
            if row["distance"] > RADIUS:
                raise ValueError("witness outside radius")
        write_json(RESULTS, f"{name}.json", row)
    print("Stage CPU", process_time() - began, flush=True)


if __name__ == "__main__":
    main()
