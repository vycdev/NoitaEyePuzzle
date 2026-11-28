"""Check the connected-sides interpretation of the step 2030 graph cut."""

import argparse
from collections import Counter
from time import process_time

from ortools.sat.python import cp_model

from sc2029_model import components
from tr2030_model import crossing, difference_vars, glyph_pair, optimize
from tr2030_run import OUT, TAGS, WORK, geometry, read, receipt, remaining, verified, write


def connected_groups(nodes, neighbors):
    unseen = set(nodes)
    groups = []
    while unseen:
        first = unseen.pop()
        stack = [first]
        group = {first}
        while stack:
            for g in neighbors[stack.pop()] & unseen:
                unseen.remove(g)
                stack.append(g)
                group.add(g)
        groups.append(group)
    return groups


def connected_cut(bodies, pairs, known_minimum, small_side=10):
    largest = components(bodies, pairs)[0]
    labels = set(largest)
    edges = {p: glyph_pair(bodies, p) for p in pairs}
    weights = Counter(edge for edge in edges.values() if edge[0] in labels and edge[0] != edge[1])
    neighbors = {g: set() for g in largest}
    for a, b in weights:
        neighbors[a].add(b)
        neighbors[b].add(a)

    model = cp_model.CpModel()
    variables = {g: model.new_bool_var(f"side[{g}]") for g in largest}
    model.add_linear_constraint(sum(variables.values()), small_side, len(largest) // 2)
    different = difference_vars(model, variables, weights)
    cost = sum(n * different[pair] for pair, n in weights.items())
    floor = known_minimum
    model.add(cost >= floor)
    model.minimize(cost)
    sides = (variables, {g: ~x for g, x in variables.items()})

    def exclude_fragment(assignment, fragment):
        boundary = set().union(*(neighbors[g] for g in fragment)) - fragment
        guarded = [assignment[g] for g in sorted(fragment)] + [~assignment[g] for g in sorted(boundary)]
        if len(fragment) < small_side:
            model.add_bool_or([~lit for lit in guarded])
        else:
            outside = labels - fragment - boundary
            model.add_bool_and([~assignment[g] for g in sorted(outside)]).only_enforce_if(guarded)

    # A valid side cannot contain an isolated vertex or pair. Adding these
    # small fragments in advance avoids discovering each one in a solve.
    initial_fragments = [{g} for g in largest] + [set(edge) for edge in sorted(weights)]
    for assignment in sides:
        for fragment in initial_fragments:
            exclude_fragment(assignment, fragment)

    forbidden = 0
    while True:
        solver, status = optimize(model, remaining)
        assert status == cp_model.OPTIMAL
        minimum = int(solver.objective_value)
        chosen = {g for g in largest if solver.value(variables[g])}
        groups = [connected_groups(side, neighbors) for side in (chosen, labels - chosen)]
        if all(len(found) == 1 for found in groups):
            dropped = sorted(p for p, edge in edges.items() if edge[0] in labels and crossing(chosen, edge))
            assert len(dropped) == solver.objective_value == solver.best_objective_bound
            stay = [set(group) for group in components(bodies, set(pairs) - set(dropped))]
            assert chosen in stay and labels - chosen in stay
            return dict(minimum=len(dropped), lower_bound=len(dropped), connectivity_constraints=forbidden,
                        prespecified_constraints=2 * len(initial_fragments),
                        side_sizes=[len(chosen), len(labels - chosen)],
                        side_glyphs=[sorted(chosen), sorted(labels - chosen)], removed_pairs=dropped)

        if minimum > floor:
            floor = minimum
            model.add(cost >= floor)
        # An isolated fragment cannot be just part of a connected side. If it
        # is small, even the entire fragment is too small to make that side.
        for assignment, found in zip(sides, groups, strict=True):
            if len(found) == 1:
                continue
            for fragment in found:
                exclude_fragment(assignment, fragment)
                forbidden += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("eye", *TAGS))
    args = parser.parse_args()
    started = process_time()
    remaining()
    if not (OUT / "CONNECTED_CUT_START.json").exists():
        receipt("CONNECTED_CUT_START", status="STARTED")
    stage2 = read(OUT / "STAGE2.json")
    bodies = verified(read(OUT / "STAGE0.json")["eye_cache"])
    cohorts = verified(read(OUT / "FREEZE.json")["practice_pins"]["PRACTICE_INPUTS.json"])
    _, _, pairs = geometry()
    names = [("eye", bodies, stage2["cuts"]["eye"])]
    names.extend((tag, cohorts[tag]["separator"], stage2["cuts"]["separator"][tag]) for tag in TAGS)
    cuts = {}
    for name, rows, unconditioned in names:
        if args.case and name != args.case:
            continue
        path = WORK / f"connected-{name}.json"
        if not path.exists():
            case_started = process_time()
            result = connected_cut(rows, pairs, unconditioned["minimum"])
            result.update(unrestricted_minimum=unconditioned["minimum"], cpu_s=process_time() - case_started)
            write(path, result, compact=True)
        cuts[name] = read(path)
        print("connected cut", name, cuts[name]["minimum"], flush=True)
    if args.case:
        return
    receipt("CONNECTED_CUT", status="EXACT", stage_cpu_s=process_time() - started, cuts=cuts,
            solver_cpu_s=sum(r["cpu_s"] for r in cuts.values()),
            definition="Two connected induced sides of the original largest component, each with at least 10 glyphs.",
            homophonic="Largest component is four glyphs on all four sheets, so no eligible component.")


if __name__ == "__main__":
    main()
