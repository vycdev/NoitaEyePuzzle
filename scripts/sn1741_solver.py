"""Exact shared naming for partial copy-window maps on the 83 puzzle labels."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
import time

from ortools.sat.python import cp_model

from digitmap_1740 import BANK, DIGITS, compose, inverse, shape

GROUPS = ('G2S', 'G3', 'G4-125')
CAP = 600
IDENTITY = tuple(BANK)


def digit_coordinate(action, label):
    h, m, l = DIGITS[label]
    return 25 * DIGITS[action[25*h]][0] + 5 * DIGITS[action[5*m]][1] + DIGITS[action[l]][2]


def direct_action(group, action, label):
    if group == 'G2S':
        return digit_coordinate(action, label)
    if group == 'G4-125':
        return ((action[1] - action[0]) * label + action[0]) % 125
    point = DIGITS[label]
    origin = DIGITS[action[0]]
    columns = [DIGITS[action[x]] for x in (25, 5, 1)]
    coordinates = [(t + sum((col[i] - t) * v for col, v in zip(columns, point))) % 5
                   for i, t in enumerate(origin)]
    return sum(c * place for c, place in zip(coordinates, (25, 5, 1)))


def elements_by_cycle(actions):
    result = {}
    for index, action in enumerate(actions):
        cycles = tuple(shape(tuple(enumerate(action)))['cycle_lengths'])
        result.setdefault(cycles, []).append(index)
    return result


@lru_cache(maxsize=None)
def place_paths(paths, capacities):
    if not paths:
        return True
    size = paths[0]
    for capacity in sorted(set(capacities), reverse=True):
        if capacity < size:
            break
        remainder = list(capacities)
        remainder.remove(capacity)
        if capacity > size:
            remainder.append(capacity - size)
        if place_paths(paths[1:], tuple(sorted(remainder))):
            return True
    return False


def shape_fits(partial, full):
    left = Counter(full)
    closed = Counter(partial['cycle_lengths'])
    if not closed <= left:
        return False
    paths = tuple(sorted((k + 1 for k in partial['open_path_arrows']), reverse=True))
    return place_paths(paths, tuple(sorted((left - closed).elements())))


def action_orbits(actions):
    return tuple(sorted({tuple(sorted({p[x] for p in actions})) for x in BANK},
                        key=lambda orbit: (-len(orbit), orbit)))


def components(maps):
    neighbors = [set() for _ in BANK]
    for arrows in maps.values():
        for a, b in arrows:
            neighbors[a].add(b)
            neighbors[b].add(a)
    unseen = set(BANK)
    result = []
    while unseen:
        stack = [min(unseen)]
        unseen.remove(stack[0])
        members = []
        while stack:
            a = stack.pop()
            members.append(a)
            for b in sorted(neighbors[a] & unseen):
                unseen.remove(b)
                stack.append(b)
        result.append(tuple(sorted(members)))
    return sorted(result, key=lambda row: (-len(row), row))


@dataclass
class Group:
    name: str
    actions: tuple

    def __post_init__(self):
        self.index = {action: i for i, action in enumerate(self.actions)}
        self.cycles = elements_by_cycle(self.actions)
        self.orbits = action_orbits(self.actions)
        assert len(self.index) == len(self.actions)
        assert all(tuple(direct_action(self.name, act, x) for x in BANK) == act
                   for act in self.actions)
        self.generators = self.group_generators()

    def group_generators(self):
        generators = []
        generated = {IDENTITY}
        for action in self.actions:
            if action in generated:
                continue
            generators.append(action)
            queue = list(generated)
            for p in queue:
                for g in generators:
                    product = compose(p, g)
                    if product not in generated:
                        generated.add(product)
                        queue.append(product)
        assert generated == set(self.actions)
        return generators

    def normalizes(self, p):
        pinv = inverse(p)
        return all(compose(p, compose(g, pinv)) in self.index for g in self.generators)

    def equivalent(self, first, second):
        return self.normalizes(compose(second, inverse(first)))

    def allowed(self, arrows):
        description = shape(arrows)
        return tuple(sorted(i for cycle, indices in self.cycles.items()
                            if shape_fits(description, cycle) for i in indices))

    def verify(self, maps, naming, moves):
        assert sorted(naming) == list(BANK) and moves.keys() == maps.keys()
        for window, arrows in maps.items():
            action = self.actions[moves[window]]
            assert all(naming[b] == direct_action(self.name, action, naming[a]) for a, b in arrows)

    def normalize_hint(self, naming, moves):
        if self.name == 'G4-125':
            pairs = sorted((min(x, y), max(x, y)) for x, y in
                           ((naming.index(i), naming.index(82-i)) for i in range(41)))
            normalized = list(naming)
            for label, (x, y) in enumerate(pairs):
                normalized[x], normalized[y] = label, 82-label
            return normalized, moves
        h = min(self.actions, key=lambda p: p[naming[0]])
        moved = {w: self.index[compose(h, compose(self.actions[i], inverse(h)))]
                 for w, i in moves.items()}
        return compose(h, naming), moved


def directed_parts(arrows):
    forward = dict(arrows)
    used = set()
    paths, cycles = [], []
    for x in sorted(set(forward) - set(forward.values())):
        path = [x]
        while x in forward:
            x = forward[x]
            path.append(x)
        used.update(path)
        paths.append(path)
    for x in sorted(forward):
        if x in used:
            continue
        cycle = []
        while x not in used:
            used.add(x)
            cycle.append(x)
            x = forward[x]
        assert x == cycle[0]
        cycles.append(cycle)
    return paths, cycles


def single_map_witness(group, maps):
    if not maps:
        return IDENTITY, {}
    w, arrows = next(iter(maps.items()))
    allowed = group.allowed(arrows)
    if not allowed:
        return None
    action = group.actions[allowed[0]]
    _, free = directed_parts(tuple(enumerate(action)))
    paths, cycles = directed_parts(arrows)
    images = {}
    for cycle in cycles:
        chosen = next(part for part in free if len(part) == len(cycle))
        free.remove(chosen)
        images.update(zip(cycle, chosen, strict=True))
    paths.sort(key=len, reverse=True)
    for i, path in enumerate(paths):
        suffix = tuple(map(len, paths[i+1:]))
        for j, sites in enumerate(free):
            if len(sites) < len(path):
                continue
            rest = sites[len(path):]
            sizes = [len(part) for k, part in enumerate(free) if k != j]
            if rest:
                sizes.append(len(rest))
            if place_paths(suffix, tuple(sorted(sizes))):
                images.update(zip(path, sites[:len(path)], strict=True))
                free[j:j+1] = [rest] if rest else []
                break
        else:
            raise AssertionError('Feasible path packing did not produce a witness')
    images.update(zip(sorted(set(BANK) - images.keys()), sorted(set(BANK) - set(images.values())),
                      strict=True))
    return tuple(images[x] for x in BANK), {w: allowed[0]}


def add_normalizer_break(model, group, names):
    if group.name == 'G4-125':
        # The fixed point and 41 unordered pairs describe the full normalizer.
        positions = [model.new_int_var(0, 82, f'p{x}') for x in BANK]
        model.add_inverse(names, positions)
        for a in range(41):
            model.add(positions[a] < positions[82-a])
        for a in range(40):
            model.add(positions[a] < positions[a+1])
    else:
        # Every group element normalizes the group, so the site's orbit
        # representative is safe. The sampler blocks full normalizer classes.
        minima = sorted(min(orbit) for orbit in group.orbits)
        model.add_linear_expression_in_domain(names[0], cp_model.Domain.from_values(minima))


def exclude_normalizer_class(model, group, names, known):
    # A prospective N is equivalent to known B iff N B^-1 normalizes G.
    # It suffices to check conjugation of a generating set. Each generator
    # must map to one tabulated group action under that conjugation.
    positions = [model.new_int_var(0, 82, f'block_pos{x}') for x in BANK]
    model.add_inverse(names, positions)
    witness_inverse = inverse(known)
    nonmembers = []
    for gen in group.generators:
        transported = compose(witness_inverse, compose(gen, known))
        conjugate = []
        for x in BANK:
            glyph = model.new_int_var(0, 82, f'block_glyph{x}')
            model.add_element(positions[x], transported, glyph)
            element_image = model.new_int_var(0, 82, f'block_image{x}')
            model.add_element(glyph, names, element_image)
            conjugate.append(element_image)
        outside = model.new_bool_var('outside_group')
        model.add_forbidden_assignments(conjugate, group.actions).only_enforce_if(outside)
        nonmembers.append(outside)
    model.add_bool_or(nonmembers)


def build_model(group, maps, hint=None, blocked=()):
    options = {w: group.allowed(arrows) for w, arrows in maps.items()}
    model = cp_model.CpModel()
    if any(not ids for ids in options.values()):
        failed = [w for w, ids in options.items() if not ids]
        model.add_bool_or([])
        return model, None, None, dict(reason='cycle_type', windows=failed)
    parts = components(maps)
    if len(parts[0]) > len(group.orbits[0]):
        model.add_bool_or([])
        return model, None, None, dict(reason='orbit_size', component=list(parts[0]),
                                       maximum_orbit=len(group.orbits[0]))
    names = [None] * len(BANK)
    orbit_number = {v: j for j, orbit in enumerate(group.orbits) for v in orbit}
    for part in parts:
        sites = sorted(v for orbit in group.orbits if len(orbit) >= len(part) for v in orbit)
        for x in part:
            names[x] = model.new_int_var_from_domain(cp_model.Domain.from_values(sites), f'n{x}')
        if len(part) > 1:
            allowed = [(v, orbit_number[v]) for v in sites]
            orbit_var = model.new_int_var(0, len(group.orbits) - 1, f'orbit{part[0]}')
            for x in part:
                model.add_allowed_assignments([names[x], orbit_var], allowed)
    model.add_all_different(names)
    for excluded in blocked:
        exclude_normalizer_class(model, group, names, excluded)
    moves = {}
    for w, arrows in maps.items():
        choices = options[w]
        index = model.new_int_var_from_domain(cp_model.Domain.from_values(choices), f'g{w}')
        moves[w] = index
        fixed = [(i, x) for i in choices for x in BANK if group.actions[i][x] == x]
        moving = [(i, x, group.actions[i][x]) for i in choices for x in BANK
                  if group.actions[i][x] != x]
        for a, b in arrows:
            if a == b:
                model.add_allowed_assignments([index, names[a]], fixed)
            else:
                model.add_allowed_assignments([index, names[a], names[b]], moving)
    add_normalizer_break(model, group, names)
    if hint is not None:
        naming, action = group.normalize_hint(*hint)
        group.verify(maps, naming, action)
        for x, variable in enumerate(names):
            model.add_hint(variable, naming[x])
        for w, variable in moves.items():
            model.add_hint(variable, action[w])
    return model, names, moves, dict(reason='table')


def solve(group, maps, cap=CAP, hint=None, blocked=()):
    start = time.monotonic()
    cpu = time.process_time()
    if hint is None and not blocked and len(maps) <= 1:
        hint = single_map_witness(group, maps)
    model, names, moves, record = build_model(group, maps, hint, blocked)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1741
    remaining = cap - (time.monotonic() - start)
    if remaining <= 0:
        return dict(status='UNRESOLVED', reason='model_build_cap',
                    cpu_seconds=time.process_time() - cpu, elapsed_seconds=time.monotonic() - start)
    solver.parameters.max_time_in_seconds = remaining
    if hint is not None:
        solver.parameters.fix_variables_to_their_hinted_value = True
    status = solver.solve(model)
    assert status != cp_model.MODEL_INVALID, solver.response_stats()
    record.update(status={cp_model.OPTIMAL: 'SAT', cp_model.FEASIBLE: 'SAT',
                          cp_model.INFEASIBLE: 'UNSAT', cp_model.UNKNOWN: 'UNRESOLVED'}[status],
                  cpu_seconds=round(time.process_time() - cpu, 6),
                  elapsed_seconds=round(time.monotonic() - start, 6),
                  cp_status=solver.status_name(status), branches=solver.num_branches)
    if record['status'] == 'SAT':
        naming = [solver.value(x) for x in names]
        actions = {w: solver.value(x) for w, x in moves.items()}
        group.verify(maps, naming, actions)
        record.update(naming=naming, elements=actions, arrows_verified=sum(map(len, maps.values())))
    return record
