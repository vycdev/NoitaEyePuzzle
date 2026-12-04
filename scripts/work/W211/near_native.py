"""An independent native-cardinality solver for capped 71-member cells."""

from contextlib import ExitStack
from threading import Timer
import sys

from pysat.solvers import Minicard

from projection import LENGTHS, MENU, finish, guard, library, limited, timed_sets
from attribution import check_local
from near_occupancy import RelaxedOccupancy, complete, qualify
from replay import QuartetAccess


def propose_native(model, budgets, deadline):
    keys = model.initial_rows(budgets) + model.clique_rows(budgets)
    with Minicard() as solver:
        for i, key in enumerate(keys):
            if i % 2048 == 0:
                guard(deadline, "native cardinality loading CPU cap")
            if key[0] == "box":
                continue
            columns, sign, bound = model.coefficients(key, budgets)
            if sign == -1:
                literals = [-position - 1 for position in columns]
                limit = len(columns) + bound
            else:
                literals = [position + 1 for position in columns]
                limit = bound
            if limit == 0:
                for literal in literals:
                    solver.add_clause([-literal])
            elif limit == len(literals) - 1:
                solver.add_clause([-literal for literal in literals])
            elif limit < len(literals):
                solver.add_atmost(literals, limit)
        solver.conf_budget(100_000)
        watchdog = Timer(min(32, guard(deadline) - 3), solver.interrupt)
        watchdog.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            watchdog.cancel()
            watchdog.join()
        stats = {"solver_status": {True: "OPTIMAL", False: "INFEASIBLE", None: "UNKNOWN"}[status],
                 **solver.accum_stats()}
        if not status:
            return None, stats
        chosen = set(solver.get_model())
        groups = tuple(tuple(label for label in range(model.n) if group * model.n + label + 1 in chosen)
                       for group in range(len(model.lengths)))
        return groups, stats


def main(index):
    start, wall, deadline = limited(110)
    times = timed_sets()
    labels = sorted(times)
    budgets = MENU[index]
    lib = library()
    result = {"status": "UNKNOWN", "ceilings": [10, *budgets], "attempts": [],
              "controls": qualify(lib, deadline, solver=propose_native)}
    try:
        with ExitStack() as stack:
            model = RelaxedOccupancy([times[label] for label in labels], LENGTHS, lib, stack, deadline)
            result["menu"] = complete(model, budgets)
            for sizes in ((34, 37), (35, 36)):
                model.target_sizes = sizes
                candidate, stats = propose_native(model, budgets, deadline)
                result["attempts"].append({"occupancy": sizes, **stats})
                if candidate is None:
                    continue
                if len(candidate) != 2 or set(candidate[0]) & set(candidate[1]):
                    raise ValueError("Native cardinality witness overlaps")
                audit = QuartetAccess(times, labels, budgets, deadline)
                replay = [check_local(audit, group, members, sizes[group], budgets[group], deadline)
                          for group, members in enumerate(candidate)]
                guard(deadline)
                result.update(status="EXACT_MAXIMUM_71", occupancy=sizes, replays=replay,
                              witness=[[labels[label] for label in members] for members in candidate])
                break
        guard(deadline)
    except TimeoutError as error:
        result["reason"] = str(error)
    finish(f"near_native_{index}", result, start, wall)


if __name__ == "__main__":
    main(int(sys.argv[1]))
