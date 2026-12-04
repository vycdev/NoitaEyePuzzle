"""Restrict how many fixed-phase panels need a genuine intact reset."""

import argparse
from time import process_time

from pysat.solvers import Glucose42

from model import ANCHOR, NAMES, PHASES, RESULTS, at_most, write_json
from run import query
from sign import assemble_sign


def with_budget(tapes, labels, classes=1, anchor=ANCHOR, min_side=1, max_panels=3):
    formula = assemble_sign(tapes, labels, classes, anchor, min_side)
    activity = tuple(range(formula.size + 1, formula.size + 1 + len(tapes)))
    for choices, panel_active in zip(formula.panels, activity, strict=True):
        cuts = tuple(cut for panel in choices for cut in panel.cuts)
        formula.clauses.extend((-cut, panel_active) for cut in cuts)
        formula.clauses.append((-panel_active, *cuts))
        for panel in choices:
            if panel.gate is not None:
                formula.clauses.extend((-cut, panel.gate) for cut in panel.cuts)
    bound, top = at_most(activity, max_panels, activity[-1])
    formula.clauses.extend(bound)
    formula.size = top
    return formula


def qualify():
    tape = [(0, 0, 1), (0, 0, 1)]
    tapes = [[(0, tape)], [(0, tape)]]
    for budget in (0, 1, 2):
        model = with_budget(tapes, (0, 1), anchor=0, max_panels=budget)
        with Glucose42(bootstrap_with=model.clauses) as kernel:
            result = kernel.solve(assumptions=model.assumptions({0: 0, 1: -1}))
            assert result == (budget == 2)
            if result:
                witness = model.witness(kernel.get_model())
                assert witness["cuts"] == [1, 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("common", "mixed"), nargs="?", default="common")
    args = parser.parse_args()
    began = process_time()
    qualify()
    if args.stage == "mixed":
        def one_reset(tapes, labels, classes=1, anchor=ANCHOR, min_side=1):
            return with_budget(tapes, labels, classes, anchor, min_side, max_panels=1)

        name = "eye_one_reset_panel_mixed"
        row = query(name, [PHASES] * len(NAMES), 42, 16, builder=one_reset)
        row["maximum_panels_with_reset"] = 1
        if row["status"] == "SAT" and sum(cut is not None for cut in row["witness"]["cuts"]) > 1:
            raise ValueError("the witness exceeds the registered reset count")
        write_json(RESULTS, f"{name}.json", row)
        print("Stage CPU", process_time() - began, flush=True)
        return
    for phase in PHASES:
        name = f"eye_three_reset_panels_{phase}"
        row = query(name, [(phase,)] * len(NAMES), 35, 20, builder=with_budget)
        row["maximum_panels_with_reset"] = 3
        if row["status"] == "SAT" and sum(cut is not None for cut in row["witness"]["cuts"]) > 3:
            raise ValueError("the witness exceeds the registered reset count")
        write_json(RESULTS, f"{name}.json", row)
    print("Stage CPU", process_time() - began, flush=True)


if __name__ == "__main__":
    main()
