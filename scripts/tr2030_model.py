"""Exact fixed-space repairs and copy-preserving cuts for Noita puzzle sheets."""

from collections import Counter, defaultdict
from itertools import product

from ortools.sat.python import cp_model

from sc2029_model import Encoding, components, violations


MODES = ("A", "B", "C")
END_CAP = 6


def window_pairs(windows):
    """Expand ordered, zero-based window coordinates without deduplicating overlaps."""
    return [[((i, s + d), (j, t + d)) for d in range(width)] for i, s, j, t, width in windows]


def supports(windows):
    found = defaultdict(list)
    for w, window in enumerate(windows):
        for offset, pair in enumerate(window):
            found[tuple(sorted(pair))].append((w, offset))
    return dict(sorted(found.items()))


def glyph_pair(bodies, pair):
    return tuple(sorted(bodies[b][j] for b, j in pair))


def crossing(labels, pair):
    a, b = pair
    return (a in labels) != (b in labels)


def trim_options(width):
    # Full removal remains legal at every width. Equal-cost full endpoint cover
    # is represented once as a whole-window drop.
    for left, right in product(range(END_CAP + 1), repeat=2):
        if left + right < width:
            yield left + right, (left, right)
    yield width, None


def literal_plan(bodies, windows, mode, selected):
    """Replay the minimum repair for a fixed class without consulting CP-SAT."""
    selected = set(selected)
    present = supports(windows)
    bad = {p for p in present if crossing(selected, glyph_pair(bodies, p))}
    if mode == "A":
        return len(bad), bad, {}, bad
    choices = {}
    total = 0
    for w, window in enumerate(windows):
        mismatches = [j for j, p in enumerate(window) if tuple(sorted(p)) in bad]
        if not mismatches:
            continue
        if mode == "C":
            total += 1
            choices[w] = [None]
            continue
        width = len(window)
        options = [(cost, ends) for cost, ends in trim_options(width)
                   if ends is None or all(j < ends[0] or j >= width - ends[1] for j in mismatches)]
        best = min(cost for cost, _ in options)
        total += best
        choices[w] = [ends for cost, ends in options if cost == best]
    dropped = set()
    for pair, witnesses in present.items():
        if all(w in choices and (choices[w][0] is None or
                                 j < choices[w][0][0] or j >= len(windows[w]) - choices[w][0][1])
               for w, j in witnesses):
            dropped.add(pair)
    assert bad <= dropped
    return total, dropped, choices, bad


def difference_vars(model, variables, edges):
    """One XOR per distinct glyph edge. Callers preserve pair multiplicity."""
    differences = {}
    for a, b in sorted(set(edges)):
        if a == b:
            continue
        diff = model.new_bool_var(f"diff[{a},{b}]")
        model.add(variables[a] != variables[b]).only_enforce_if(diff)
        model.add(variables[a] == variables[b]).only_enforce_if(~diff)
        differences[a, b] = diff
    return differences


class Repair:
    def __init__(self, bodies, windows, mode, limit=20):
        self.space = Encoding(bodies, (), limit, True)
        self.model = model = self.space.model
        self.glyphs = self.space.glyphs
        pairs = supports(windows)
        glyph_edges = {pair: glyph_pair(bodies, pair) for pair in pairs}
        diff = difference_vars(model, self.glyphs, glyph_edges.values())
        self.pair_drop = {}
        if mode == "A":
            # Identical glyph XORs can be shared. Each distinct position pair
            # still contributes one objective unit, even when glyphs repeat.
            self.pair_drop = {pair: diff.get(edge, 0) for pair, edge in glyph_edges.items()}
            self.cost = sum(self.pair_drop.values())
        else:
            whole = [model.new_bool_var(f"window[{w}]") for w in range(len(windows))]
            if mode == "B":
                left, right = [], []
                for w, window in enumerate(windows):
                    cap = min(END_CAP, len(window) - 1)
                    l, r = [[model.new_bool_var(f"{end}[{w},{i + 1}]") for i in range(cap)]
                            for end in ("left", "right")]
                    for end in (l, r):
                        for outer, inner in zip(end, end[1:]):
                            model.add_implication(inner, outer)
                    model.add(sum(l + r) <= len(window) - 1).only_enforce_if(~whole[w])
                    model.add(sum(l + r) == 0).only_enforce_if(whole[w])
                    left.append(l)
                    right.append(r)
                self.cost = sum(len(window) * whole[w] + sum(left[w] + right[w])
                                for w, window in enumerate(windows))
            else:
                self.cost = sum(whole)
            for pair, locations in pairs.items():
                edge = glyph_edges[pair]
                releases = []
                for w, j in locations:
                    alternatives = [whole[w]]
                    if mode == "B":
                        from_right = len(windows[w]) - 1 - j
                        if j < len(left[w]):
                            alternatives.append(left[w][j])
                        if from_right < len(right[w]):
                            alternatives.append(right[w][from_right])
                    release = alternatives[0]
                    if len(alternatives) > 1:
                        release = model.new_bool_var(f"release[{w},{j}]")
                        model.add_max_equality(release, alternatives)
                    releases.append(release)
                dropped = releases[0]
                if len(releases) > 1:
                    dropped = model.new_bool_var(f"drop[{pair}]")
                    model.add_min_equality(dropped, releases)
                self.pair_drop[pair] = dropped
                if edge in diff:
                    model.add_implication(diff[edge], dropped)
        model.minimize(self.cost)


def solver_for(timeout):
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 2030
    solver.parameters.max_time_in_seconds = timeout
    return solver


def optimize(model, remaining):
    solver = solver_for(remaining())
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.INFEASIBLE):
        raise TimeoutError(f"Exact proof unfinished ({solver.status_name(status)}): "
                           f"incumbent {solver.objective_value}, bound {solver.best_objective_bound}")
    return solver, status


def repairs(bodies, windows, mode, remaining, cap=65, limit=20):
    encoding = Repair(bodies, windows, mode, limit)
    model = encoding.model
    solver, status = optimize(model, remaining)
    if status == cp_model.INFEASIBLE:
        return dict(minimum=None, exhaustive=True, classes=[])
    best = int(solver.objective_value)
    assert best == solver.best_objective_bound
    model.clear_objective()
    model.add(encoding.cost == best)
    classes = []
    # Block just the glyph assignments. Different but equally good endpoint
    # settings for the same class do not exhaust the class budget.
    while status != cp_model.INFEASIBLE and len(classes) < cap:
        selected = encoding.space.projection(solver)
        classes.append(selected)
        chosen = set(selected)
        model.add_bool_or([~var if g in chosen else var for g, var in encoding.glyphs.items()])
        if len(classes) < cap:
            solver, status = optimize(model, remaining)
    return dict(minimum=best, lower_bound=best, exhaustive=status == cp_model.INFEASIBLE,
                classes=sorted(classes))


def minimum_cut(bodies, pairs, remaining, small_side=10):
    groups = components(bodies, pairs)
    largest = groups[0]
    sizes = [len(group) for group in groups]
    # Whole connected components can be grouped without deleting any edge.
    attainable = {0}
    for size in sizes:
        attainable |= {n + size for n in attainable}
    global_zero = any(small_side <= n <= sum(sizes) - small_side for n in attainable)
    result = dict(component_sizes=sizes, global_zero_cost_partition=global_zero)
    if len(largest) < 2 * small_side:
        return result | dict(status="NO_ELIGIBLE_COMPONENT", minimum=None)

    side = set(largest)
    edges = {p: glyph_pair(bodies, p) for p in pairs}
    weights = Counter(edge for edge in edges.values() if edge[0] in side and edge[0] != edge[1])
    model = cp_model.CpModel()
    variables = {g: model.new_bool_var(f"side[{g}]") for g in largest}
    mass = sum(variables.values())
    model.add_linear_constraint(mass, small_side, len(largest) // 2)
    different = difference_vars(model, variables, weights)
    model.minimize(sum(n * different[edge] for edge, n in weights.items()))
    solver, status = optimize(model, remaining)
    assert status == cp_model.OPTIMAL
    selected = {g for g, var in variables.items() if solver.value(var)}
    removed = {p for p, edge in edges.items() if edge[0] in side and crossing(selected, edge)}
    assert len(removed) == solver.objective_value == solver.best_objective_bound
    survivors = components(bodies, set(pairs) - removed)
    assert all(set(group) <= selected or set(group).isdisjoint(selected) for group in survivors)
    return result | dict(status="OPTIMAL", minimum=len(removed), lower_bound=len(removed),
                         side_sizes=[len(selected), len(side - selected)],
                         side_glyphs=[sorted(selected), sorted(side - selected)],
                         dropped=sorted(removed), remaining_component_sizes=list(map(len, survivors)))


def witness(bodies, windows, mode, selected, best, limit=20):
    pairs = supports(windows)
    cost, dropped, choices, incompatible = literal_plan(bodies, windows, mode, selected)
    assert cost == best
    assert not violations(bodies, set(pairs) - dropped, set(selected), limit, True)
    labels = set(selected)
    return dict(glyphs=selected, space_cells=sum(g in labels for row in bodies for g in row),
                removed_pairs=sorted(dropped), mismatched_pairs=sorted(incompatible),
                window_choice_options={w + 1: options for w, options in choices.items()},
                windows_touched=sorted({w + 1 for pair in dropped for w, _ in pairs[pair]}
                                       if mode == "A" else {w + 1 for w in choices}))
