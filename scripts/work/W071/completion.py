"""Find verified large-outdegree extensions of fixed minimum-state witnesses."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
import time

from screen import RESULT
from verify import csv_bodies, graph_from_prefixes, literal_machine

OUTPUT = Path(RESULT).with_name('completion.json')


def role_menu(groups, outgoing, incoming):
    options = []
    for group in groups:
        all_masks = range(1 << len(group))
        must_depart = sum(1 << i for i, u in enumerate(group) if u in outgoing)
        must_arrive = sum(1 << i for i, u in enumerate(group) if u in incoming)
        assert (must_depart & must_arrive) == 0
        options.append([mask for mask in all_masks if (mask & must_depart) == must_depart and not mask & must_arrive])
    return options


def best_roles(groups, options, shift, weights):
    """Maximize weighted available departures for one glyph on a prime residue cycle."""
    modulus = len(groups)
    plane = [(1 << len(group)) - 1 for group in groups]
    loads = [{mask: sum(weights[u] for i, u in enumerate(group) if mask & (1 << i))
              for mask in options[r]} for r, group in enumerate(groups)]
    if shift == 0:
        result = [max(option, key=lambda mask: loads[r][mask] if mask != plane[r] else 0)
                  for r, option in enumerate(options)]
        return result, sum(loads[r][mask] for r, mask in enumerate(result) if mask != plane[r])

    order = [(i * shift) % modulus for i in range(modulus)]
    best_score, best_path = -1, None
    for init in options[0]:
        score = {init: 0}
        traceback = []
        for r, next_r in zip(order, order[1:]):
            previous = score
            score = {}
            parent = {}
            for b in options[next_r]:
                good_target = b != plane[next_r]
                choice = max(previous, key=lambda a: previous[a] + (loads[r][a] if good_target else 0))
                score[b] = previous[choice] + (loads[r][choice] if good_target else 0)
                parent[b] = choice
            traceback.append(parent)
        last = order[-1]
        final = max(score, key=lambda b: score[b] + (loads[last][b] if init != plane[0] else 0))
        value = score[final] + (loads[last][final] if init != plane[0] else 0)
        if value > best_score:
            path = [final]
            for links in reversed(traceback):
                path.append(links[path[-1]])
            best_score, best_path = value, path[::-1]
    result = [0] * modulus
    for r, mask in zip(order, best_path):
        result[r] = mask
    return result, best_score


def make_edges(groups, roles, shift, mandatory):
    edges = dict(mandatory)
    for r, group in enumerate(groups):
        n = (r + shift) % len(groups)
        receivers = [u for i, u in enumerate(groups[n]) if not roles[n] & (1 << i)]
        if receivers:
            for i, u in enumerate(group):
                if roles[r] & (1 << i):
                    edges.setdefault(u, receivers[0])
    return edges


def setup(states, observed, bias, modulus, label_count):
    by_residue = [[] for _ in range(modulus)]
    for u, (residue, _) in enumerate(states):
        by_residue[residue].append(u)
    required = [dict() for _ in range(label_count)]
    for (state, glyph), target in observed.items():
        required[glyph][states.index(state)] = states.index(target)
    menus = [role_menu(by_residue, set(edges), set(edges.values())) for edges in required]
    offsets = [(c - bias) % modulus for c in range(label_count)]
    return by_residue, required, menus, offsets


def complete(states, prepared, goal, deadline):
    groups, required, menus, offsets = prepared
    best = None
    for base in (718300, 718400):
        order = list(range(len(menus)))
        rng = random.Random(base + goal)
        edges = [dict(rows) for rows in required]
        degree = [0] * len(states)
        for rows in edges:
            for u in rows:
                degree[u] += 1
        for sweep in range(1, 9):
            rng.shuffle(order)
            for glyph in order:
                if time.monotonic() >= deadline:
                    return {'status': 'UNKNOWN', 'best_degree': best, 'reason': 'time_cap'}
                for u in edges[glyph]:
                    degree[u] -= 1
                weights = [max(0, 2 * (goal - count) - 1) for count in degree]
                role, preference = best_roles(groups, menus[glyph], offsets[glyph], weights)
                rows = make_edges(groups, role, offsets[glyph], required[glyph])
                assert summation(rows, weights) == preference
                edges[glyph] = rows
                for u in rows:
                    degree[u] += 1
            lowest = min(degree)
            best = lowest if best is None else max(best, lowest)
            if lowest >= goal:
                # Preserve observed labels, and keep only enough added edges for the declared degree.
                selected = [set() for _ in states]
                for c, rows in enumerate(required):
                    for u in rows:
                        selected[u].add(c)
                for c, rows in enumerate(edges):
                    for u in rows:
                        if len(selected[u]) < goal:
                            selected[u].add(c)
                table = [[*states[u], c, *states[edges[c][u]]] for u, choices in enumerate(selected) for c in sorted(choices)]
                return {'status': 'SAT', 'degree_before_trim': lowest, 'sweep': sweep, 'seed': base + goal,
                        'rows': table}
    return {'status': 'UNKNOWN', 'best_degree': best, 'reason': 'sweep_cap'}


def summation(rows, weights):
    return sum(weights[u] for u in rows)


def verify_completion(outcome, states, original, bias, modulus, goal, words=(), bits=()):
    transitions = {}
    inc, out = defaultdict(set), defaultdict(set)
    allowed_states = set(states)
    for r, k, c, dest, new in outcome['rows']:
        source, target = (r, k), (dest, new)
        assert source in allowed_states and target in allowed_states
        assert (dest - r + bias) % modulus == c
        assert (source, c) not in transitions
        transitions[source, c] = target
        inc[target].add(c)
        out[source].add(c)
    assert all(not inc[state] & out[state] and len(out[state]) >= goal for state in states)
    assert all(transitions[key] == dest for key, dest in original.items())
    lengths = Counter(len(out[state]) for state in states)
    visited = 0
    if words:
        prefixes, residues, _ = graph_from_prefixes(words, bias, modulus)
        for word in words:
            prefix = ()
            state = (0, bits[0])
            for glyph in word:
                state = transitions[state, glyph]
                prefix += (glyph,)
                node = prefixes[prefix]
                assert state == (residues[node], bits[node])
                visited += 1
    return {'states': len(states), 'degrees': dict(lengths), 'path_steps': visited}


def controls(deadline):
    rng = random.Random(718055)
    assignments = 0
    for case in range(256):
        groups = [[] for _ in range(5)]
        state_count = 0
        for group in groups:
            for _ in range(rng.randrange(3)):
                group.append(state_count)
                state_count += 1
        shift = case % 5
        roles = [rng.randrange(1 << len(group)) for group in groups]
        edges = make_edges(groups, roles, shift, {})
        known = {u: v for u, v in edges.items() if rng.randrange(2)}
        options = role_menu(groups, set(known), set(known.values()))
        weights = [rng.randrange(9) for _ in range(state_count)]
        actual, score = best_roles(groups, options, shift, weights)
        assert summation(make_edges(groups, actual, shift, known), weights) == score
        expected = 0
        for role in product((False, True), repeat=state_count):
            assignments += 1
            if any(not role[u] or role[v] for u, v in known.items()):
                continue
            mass = sum(weights[u] for r, group in enumerate(groups) for u in group
                       if role[u] and any(not role[v] for v in groups[(r + shift) % 5]))
            expected = max(expected, mass)
        assert expected == score
    states = [(r, bit) for r in range(5) for bit in (0, 1)]
    # The supplied machine flips a bit and alternates the parity of the glyph.
    positive = {((r, bit), c): ((r + c) % 5, bit ^ 1)
                for r, bit in states for c in range(5) if c % 2 == bit}
    subset = {key: value for key, value in positive.items() if key[1] in (0, 1)}
    prepared = setup(states, subset, 0, 5, 5)
    found = complete(states, prepared, 2, deadline)
    assert found['status'] == 'SAT'
    replay = verify_completion(found, states, subset, 0, 5, 2)
    return {'tiny_cases': 256, 'role_assignments': assignments, 'positive': replay}


def main():
    started = time.monotonic()
    deadline = started + 300
    checked = controls(deadline)
    primary = json.loads(RESULT.read_text())
    bias = 83
    chosen = json.loads(OUTPUT.with_name('census.json').read_text())['rows'][0]
    assert chosen['bias'] == bias == primary['biases'][bias]['bias']
    witnesses = {'primary': primary['biases'][bias]['bits'], 'min_ones': chosen['min_ones_witness'],
                 'max_ones': chosen['max_ones_witness']}
    words = csv_bodies()
    graph = graph_from_prefixes(words, bias, 101)
    _, residues, _ = graph
    receipts = []
    for tag, colors in witnesses.items():
        bits = tuple(map(int, colors))
        states = sorted(set(zip(residues, bits)))
        assert len(states) == 141
        legal, observed = literal_machine(graph, bits)
        assert legal
        domains = setup(states, observed, bias, 101, 83)
        groups, _, menus, offsets = domains
        maximum = sum(best_roles(groups, menu, shift, [1] * len(states))[1]
                      for menu, shift in zip(menus, offsets))
        upper_degree = maximum // len(states)
        settings = []
        for goal in (30, 27):
            if upper_degree < goal:
                settings.append({'goal': goal, 'status': 'UNSAT_FOR_FIXED_PARTITION'})
                continue
            result = complete(states, domains, goal, deadline)
            if result['status'] == 'SAT':
                result['replay'] = verify_completion(result, states, observed, bias, 101, goal, words, bits)
            settings.append(dict(result, goal=goal))
        receipts.append({'partial_witness': tag, 'max_total_edges': maximum,
                         'upper_degree_bound': upper_degree, 'settings': settings})
    result = {'seconds': time.monotonic() - started, 'controls': checked, 'bias': bias, 'witnesses': receipts}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(result, separators=(',', ':')) + '\n')
    print({'seconds': result['seconds'], 'controls': checked,
           'witnesses': [(row['partial_witness'], row['upper_degree_bound'], [
               {k: v for k, v in found.items() if k != 'rows'} for found in row['settings']]) for row in receipts]})


if __name__ == '__main__':
    main()
