"""Finite coordinate and distance domains, with literal proof replay."""

import argparse
from collections import Counter, defaultdict, deque
import json
from random import Random
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached, checkpoint
from geometry import build_geometry
from model import Model, check_witness, physical_rows
from replay import rebuild
from reset_graph import eye_inputs, replay_incidence
from sensitivity import encode, incidence_words, union_words
from solve import parity_add, parity_residual, parity_value
from w357_controls import SEED, chart_oracle, literal_oracle, normalized_witness


def values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def population(mask):
    # Python 3.9 lacks int.bit_count.
    return bin(mask).count('1')


def one(mask):
    return mask != 0 and not mask & (mask - 1)


def alternate_groups(model):
    graph = defaultdict(set)
    for i, j in model.clauses:
        a, b = model.steps[i].edge, model.steps[j].edge
        graph[a].add(b)
        graph[b].add(a)
    seen, groups = set(), []
    for a in sorted(graph):
        if a in seen:
            continue
        component, pending = {a}, [a]
        while pending:
            adjacent = graph[pending.pop()] - component
            component.update(adjacent)
            pending.extend(adjacent)
        seen.update(component)
        groups.append(tuple(sorted(component)))
    return tuple(sorted(groups))


class Domains:
    def __init__(self, model, literal=False):
        self.coords = (*model.cards, model.start)
        self.count = len(model.cards)
        self.prime = model.prime
        self.full = (1 << model.prime) - 1
        self.distances = (1 << (model.prime // 2 + 1)) - 1
        self.literal = literal
        index = {glyph: pos for pos, glyph in enumerate(self.coords)}
        groups = alternate_groups(model) if literal else tuple(sorted(edges for edges, _ in build_geometry(model)))
        active = [group for group in groups if len(group) > 1]
        self.edges = []
        self.incidence = [[] for _ in range(len(self.coords) + len(active))]
        for k, group in enumerate(active, len(self.coords)):
            for x, y in group:
                edge = (index[x], index[y], k)
                folder = len(self.edges)
                self.edges.append(edge)
                for v in set(edge):
                    self.incidence[v].append(folder)
        self.cnt = tuple(len(indices) for indices in self.incidence)
        self.initial = [self.full] * len(self.coords) + [self.distances] * len(active)
        self.initial[0], self.initial[1] = 1, 2

    def rotate(self, mask, shift):
        return ((mask << shift) | (mask >> (self.prime - shift))) & self.full

    def support(self, state, a, b, j):
        u, v, d = state[a], state[b], state[j]
        if a == b:
            return u, v, d & 1
        distinct = a < self.count and b < self.count
        if distinct:
            d &= ~1
        if self.literal:
            x, y, distances = 0, 0, 0
            for i in values(u):
                for k in values(v):
                    half = min((i - k) % self.prime, (k - i) % self.prime)
                    bit = 1 << half
                    if d & bit:
                        x |= 1 << i
                        y |= 1 << k
                        distances |= bit
            return x, y, distances
        if u == v == self.full:
            return u, v, d
        x, y, distances = 0, 0, 0
        for i in values(d):
            supports = u & (self.rotate(v, i) | self.rotate(v, self.prime - i))
            if supports:
                x |= supports
                y |= v & (self.rotate(u, i) | self.rotate(u, self.prime - i))
                distances |= 1 << i
        return x, y, distances

    def propagate(self, state, changed=None):
        all_different = len(self.edges)
        ready = {all_different, *range(all_different)} if changed is None else set(self.incidence[changed])
        if changed is not None and changed < self.count:
            ready.add(all_different)
        queue = deque(sorted(ready))
        pending = set(ready)

        def schedule(constraint):
            if constraint not in pending:
                pending.add(constraint)
                queue.append(constraint)

        def restrict(variable, allowed):
            old = state[variable]
            new = old & allowed
            if not new:
                return False
            if new != old:
                state[variable] = new
                for constraint in self.incidence[variable]:
                    schedule(constraint)
                if variable < self.count:
                    schedule(all_different)
            return True

        while queue:
            item = queue.popleft()
            pending.remove(item)
            if item != all_different:
                variables = self.edges[item]
                allowed = self.support(state, *variables)
                if not all(restrict(k, mask) for k, mask in zip(variables, allowed)):
                    return False
                continue
            occupied = 0
            for mask in state[:self.count]:
                if one(mask):
                    if mask & occupied:
                        return False
                    occupied |= mask
            for i in range(self.count):
                if not one(state[i]) and not restrict(i, ~occupied):
                    return False
            if self.count == self.prime:
                present = repeated = 0
                for mask in state[:self.count]:
                    repeated |= present & mask
                    present |= mask
                if present != self.full:
                    return False
                unique = present & ~repeated
                if unique:
                    for i in range(self.count):
                        required = state[i] & unique
                        if required and (not one(required) or not restrict(i, required)):
                            return False
            pairs = defaultdict(list)
            for i in range(self.count):
                mask = state[i]
                if not one(mask) and population(mask) == 2:
                    pairs[mask].append(i)
            for mask, people in pairs.items():
                if len(people) > 2:
                    return False
                if len(people) == 2:
                    for i in range(self.count):
                        if i not in people and not restrict(i, ~mask):
                            return False
        return True

    def menu(self, state):
        return min(((population(x), -self.cnt[i], i) for i, x in enumerate(state) if not one(x)), default=None)


def solve_domains(model, deadline=float('inf')):
    domains = Domains(model)
    stats = {'domain_edges': len(domains.edges), 'distance_variables': len(domains.initial) - len(domains.coords),
             'nodes': 0, 'greatest_depth': 0}

    def visit(state, changed=None, depth=0):
        stats['nodes'] += 1
        stats['greatest_depth'] = max(stats['greatest_depth'], depth)
        checkpoint(deadline)
        if not domains.propagate(state, changed):
            return None, None
        best = domains.menu(state)
        if best is None:
            return {card: next(values(state[i])) for i, card in enumerate(domains.coords)}, None
        var = best[2]
        children = []
        for value in values(state[var]):
            next_state = state[:]
            next_state[var] = 1 << value
            chart, proof = visit(next_state, var, depth + 1)
            if chart is not None:
                return chart, None
            children.append((value, proof))
        return None, [var, children]

    try:
        chart, proof = visit(domains.initial[:])
    except BudgetReached:
        return {'status': 'UNKNOWN', 'stats': stats}
    if chart is not None:
        return {'status': 'FEASIBLE', 'witness': model.witness(chart), 'stats': stats}
    return {'status': 'UNSAT', 'proof': proof, 'stats': stats}


def verify_domains(model, result, deadline=float('inf')):
    if result['status'] == 'FEASIBLE':
        return check_witness(model.words, model.rows, model.prime, result['witness'], False)
    if result['status'] == 'UNKNOWN':
        return None
    engine = Domains(model, True)
    nodes = leaves = 0

    def visit(state, proof, changed=None):
        nonlocal nodes, leaves
        checkpoint(deadline)
        nodes += 1
        if not engine.propagate(state, changed):
            assert proof is None
            leaves += 1
            return
        assert proof is not None
        var, children = proof
        assert 0 <= var < len(state) and not one(state[var])
        assert [x for x, _ in children] == list(values(state[var]))
        for value, child in children:
            candidate = state[:]
            candidate[var] = 1 << value
            visit(candidate, child, var)

    visit(engine.initial[:], result['proof'])
    return {'independent_nodes': nodes, 'empty_domain_leaves': leaves}


def complete_fixed(model, witness, independent):
    chart = {**witness['coordinates'], model.start: witness['start']}
    system = {}
    for clause, (i, j) in enumerate(model.clauses):
        a, b = model.steps[i], model.steps[j]
        first = (chart[a.current] - chart[a.previous]) % model.prime
        second = (chart[b.current] - chart[b.previous]) % model.prime
        if not first:
            assert not second
            continue
        assert second in (first, -first % model.prime)
        row, value = parity_residual(a.prefix ^ b.prefix, int(first != second), system)
        if row:
            system = parity_add(row, value, system)
        elif value:
            return {'status': 'incompatible_fixed_chart', 'first_conflict': clause, 'parity_rank': len(system)}
    complete = model.witness(chart, parity_value(system))
    checked = check_witness(independent.words, independent.rows, independent.prime, complete, True)
    return {'status': 'FEASIBLE', 'witness': complete, 'physical_replay': checked}


def controls():
    started = process_time()
    count = Counter()
    for prime in (3, 5):
        menu, possible, _ = literal_oracle(prime)
        for i, j in sorted(possible)[::7]:
            words = (menu[i], menu[j])
            for rows in sorted(possible[i, j])[::3]:
                model = Model(words, rows, prime)
                other = rebuild(words, rows, prime)
                answer = solve_domains(model)
                verify_domains(other, answer)
                assert (answer['status'] == 'FEASIBLE') == chart_oracle(words, rows, prime)
                count[f'{prime}_{answer["status"]}'] += 1
    rng = Random(SEED)
    masks = Random(SEED + 9)
    supported = pinned = 0
    for case in range(4):
        words = tuple(tuple(rng.randrange(5) for _ in range(114)) for _ in range(9))
        deck, top = rng.sample(range(83), 83), rng.randrange(83)
        moves = {a: [(-1) ** ((a + case) % 2), rng.randrange(1, 83)] for a in range(5)}
        pullbacks = {a: [(sign * x + offset) % 83 for x in range(83)] for a, (sign, offset) in moves.items()}
        for _ in range(5):
            rng.sample(range(83), 83)  # Keep the frozen matched-control stream.
        rows = physical_rows(words, deck, pullbacks, top)
        model, other = Model(words, rows, 83), rebuild(words, rows, 83)
        a, b = Domains(model), Domains(other, True)
        assert a.edges == b.edges
        planted = normalized_witness(deck, top, moves, rows, 83)
        known = {**planted['coordinates'], 83: planted['start']}
        check_witness(words, rows, 83, planted, True)
        assert complete_fixed(model, planted, other)['status'] == 'FEASIBLE'
        state = a.initial[:]
        for i, card in enumerate(a.coords):
            state[i] = (1 << known[card]) | sum(1 << x for x in masks.sample(range(83), 12))
        for edge in a.edges:
            assert a.support(state, *edge) == b.support(state, *edge)
            supported += 1
        exact = [1 << known[card] for card in a.coords] + a.initial[len(a.coords):]
        equivalent = exact[:]
        assert a.propagate(exact) and b.propagate(equivalent) and equivalent == exact
        pinned += 1
    return {'tiny': count, 'F83_literal_supports': supported, 'F83_pinned_plants': pinned,
            'cpu_seconds': process_time() - started}


def run(name):
    start = process_time()
    prior_names = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_cubic', '_torsion', '_minimum')
    prior = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                for suffix in prior_names if (RESULTS / f'{name}{suffix}.json').exists())
    budget = min(43 if name == 'january_50_5' else 230, CATALOGUE_CPU - prior - 8)
    assert budget > 9
    primary, independent, graph, catalogue, _ = eye_models(name)
    dropped = []
    if name != 'january_50_5':
        base = json.loads((RESULTS / f'{name}_sensitivity.json').read_text())
        pattern_names = tuple(base['pattern_index'])
        dropped, = [tuple(dropped) for dropped, anchor, status, *_ in base['states']
                    if status == 'UNKNOWN' and len(dropped) == (1 if name == 'september_100_3' else 2)]
        _, csv = eye_inputs()
        incidence = replay_incidence(csv, catalogue, 'all', TARGET, False)

        def variant(mask):
            kept = set(pattern_names) - {pattern_names[i] for i in mask}
            rows = independent.rows
            words, links = incidence_words(rows, incidence, kept, False)
            original = {pair for pair, sources in graph.edges.items() if any(s in kept for s, _ in sources)}
            primary_words = union_words(primary.rows, original)
            assert links.keys() == original and words == primary_words
            return Model(primary_words, primary.rows, primary.prime), rebuild(words, rows, primary.prime)

        candidate, other = variant(dropped)
    else:
        candidate, other = primary, independent
    result = solve_domains(candidate, start + budget - 8)
    try:
        result['replay'] = verify_domains(other, result, start + budget - 1)
    except BudgetReached:
        result = {'status': 'UNKNOWN', 'unreplayed_status': result['status'], 'stats': result['stats']}
    transfer, full = [], None
    if result['status'] == 'FEASIBLE':
        full = complete_fixed(candidate, result['witness'], other)
        if name == 'september_100_3':
            for mask, anchor, status, *_ in base['states']:
                if status != 'UNKNOWN' or len(mask) != 2 or not (set(dropped) <= set(mask)):
                    continue
                _, reduced = variant(mask)
                check = check_witness(reduced.words, reduced.rows, reduced.prime, result['witness'], False)
                transfer.append({'scope': mask, 'verified_unsigned': check})
    elapsed = process_time() - start
    assert elapsed < budget
    if 'proof' in result:
        result['encoded_proof'] = encode(result.pop('proof'))
    save(f'{name}_domains', {'catalogue': name, 'dropped': dropped, 'result': result,
                             'full_fixed_chart': full, 'smaller_scopes': transfer, 'cpu_seconds': elapsed})
    print(name, result['status'], result['stats'], elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    if name == 'controls':
        save('domain_controls', controls())
    else:
        run(name)


if __name__ == '__main__':
    main()
