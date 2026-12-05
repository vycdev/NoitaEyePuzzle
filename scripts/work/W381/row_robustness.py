"""Separate row-local from shared-order failures and optimize the pair relaxation."""

import argparse
import random
import resource
from collections import defaultdict
from itertools import combinations
from time import process_time

from obstructions import fingerprint, minimum_chain, pair_groups, walk
from zigzag import compile_edges, frame, graph_decision, lazy, load_rows, save

WIDTH_CAP = 18


class WidthCap(Exception):
    pass


def local_pass(word):
    return graph_decision(compile_edges((word,)), sorted(set(word)), 1)[0] is not None


def cross_panel_and_null(panels):
    native = frame(panels, True)
    segment_panels = [i for i, panel in enumerate(panels) for _ in panel]
    edges = compile_edges(native)
    labels = sorted({glyph for word in native for glyph in word})
    individually_feasible = [i for i, word in enumerate(native) if local_pass(word)]
    eligible = set(individually_feasible)
    omitted = {i for i, edge in enumerate(edges) if edge.segment not in eligible}
    chain = minimum_chain(pair_groups(edges), omitted, segment_panels)
    anchor, anchor_moves = walk(panels, "W381|cross-panel-anchor")
    draws = []
    for number in range(199):
        proposal, moves = walk(anchor, f"W381|cross-panel-null|{number}")
        rows = frame(proposal, True)
        bad_rows = [i for i, word in enumerate(rows) if not local_pass(word)]
        result = lazy(compile_edges(rows), labels) if not bad_rows else None
        draws.append({"number": number, "sha256": fingerprint(proposal), "moves": moves,
                      "bad_rows": bad_rows, "joint": result})
    return {"individually_feasible": individually_feasible, "chain": chain,
            "anchor_moves": anchor_moves, "anchor_sha256": fingerprint(anchor), "draws": draws}


def factorize(segments):
    factors = []
    for occurrences in pair_groups(compile_edges(segments)).values():
        if len(occurrences) < 2:
            continue
        scope = tuple(sorted({segment for _, segment, _ in occurrences}))
        if len(scope) > WIDTH_CAP:
            raise WidthCap(len(scope))
        positions = {variable: i for i, variable in enumerate(scope)}
        costs = []
        for assignment in range(1 << len(scope)):
            ascents = sum(((assignment >> positions[segment]) & 1) ^ parity
                          for _, segment, parity in occurrences)
            costs.append(min(ascents, len(occurrences) - ascents))
        factors.append((scope, costs))
    return factors


def next_phase(factors):
    neighbors = defaultdict(set)
    for scope, _ in factors:
        for variable in scope:
            neighbors[variable].update(other for other in scope if other != variable)

    def cost(variable):
        peers = neighbors[variable]
        fill = sum(right not in neighbors[left] for left, right in combinations(sorted(peers), 2))
        return fill, len(peers), variable

    return min(neighbors, key=cost) if neighbors else None


def project(scope, target):
    indices = [0]
    project_bits = {variable: 1 << idx for idx, variable in enumerate(target)}
    for variable in scope:
        offset = project_bits.get(variable, 0)
        indices += [previous + offset for previous in indices]
    return indices


def optimum(segments):
    factors = factorize(segments)
    history = []
    while True:
        variable = next_phase(factors)
        if variable is None:
            break
        bucket = [factor for factor in factors if variable in factor[0]]
        factors = [factor for factor in factors if variable not in factor[0]]
        scope = tuple(sorted({other for args, _ in bucket for other in args if other != variable}))
        if len(scope) + 1 > WIDTH_CAP:
            raise WidthCap(len(scope) + 1)
        lows = [0] * (1 << len(scope))
        highs = list(lows)
        for args, values in bucket:
            bit = 1 << args.index(variable)
            for assignment, key in enumerate(project(scope, args)):
                lows[assignment] += values[key]
                highs[assignment] += values[key + bit]
        selection = [high < low for low, high in zip(lows, highs)]
        factors.append((scope, [min(low, high) for low, high in zip(lows, highs)]))
        history.append((variable, scope, selection))

    mask = 0
    for variable, scope, selection in reversed(history):
        assignment = sum(((mask >> other) & 1) << index for index, other in enumerate(scope))
        if selection[assignment]:
            mask |= 1 << variable
    return {"minimum": sum(values[0] for _, values in factors), "mask": mask,
            "order": [variable for variable, _, _ in history],
            "width": max((len(scope) + 1 for _, scope, _ in history), default=0)}


def tiny_segments(number):
    rng = random.Random(f"W381|row-optimality|{number}")
    words = []
    for _ in range(rng.randrange(3, 7)):
        word = [rng.randrange(5)]
        for _ in range(rng.randrange(3, 9)):
            word.append(rng.choice([glyph for glyph in range(5) if glyph != word[-1]]))
        words.append(tuple(word))
    return tuple(words)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    panels = load_rows()
    cross = cross_panel_and_null(panels)
    save("cross_panel.json", {**cross, "cpu_seconds": process_time() - started})
    started = process_time()
    controls = [optimum(tiny_segments(i)) for i in range(256)]
    try:
        eye = optimum(frame(panels, True))
    except WidthCap as error:
        eye = {"status": "UNKNOWN", "capped_width": error.args[0]}
    save("row_optimum.json", {"controls": controls, "eye": eye, "cpu_seconds": process_time() - started})
    eligible = [draw for draw in cross["draws"] if draw["joint"] is not None]
    print({"cross_panel_chain": cross["chain"], "branch_eligible": len(eligible),
           "branch_feasible": sum(draw["joint"]["status"] == "feasible" for draw in eligible),
           "optimum": eye})


if __name__ == "__main__":
    main()
