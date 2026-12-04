"""Check necessary reciprocal-traversal constraints on nominated exact copies."""

import json
import random
import re
import signal
import time
from collections import Counter, defaultdict, deque
from itertools import permutations

from profiles import DECLARATIONS, relabel_packet
from trial import N_NULLS, RESULTS, ROOT, SEED, SIZE, manifest, ranks, read_eyes, shuffle_packet

ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
ROUTES = ('side', 'parity')
TRIMS = (0, 4)
VIEWS = ('full', 'trim4')
POOLS = ('P01–P05', 'P06–P18', 'pooled')


def atlas_windows(bodies):
    positions = {body.name: i for i, body in enumerate(bodies)}
    pattern = re.compile(r'^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)')
    windows = {}
    for match in map(pattern.match, ATLAS.read_text(encoding='utf-8').splitlines()):
        if match is None:
            continue
        label, a, start, end, b, other, stop = match.groups()
        left = [(positions[a], t) for t in range(int(start), int(end))]
        right = [(positions[b], t) for t in range(int(other), int(stop))]
        assert len(left) == len(right) >= 25
        for i, j in left + right:
            assert j < len(bodies[i].glyphs)
        glyph_pairs = [(bodies[i].glyphs[j], bodies[k].glyphs[l]) for (i, j), (k, l) in zip(left, right)]
        assert len({a for a, _ in glyph_pairs}) == len(set(glyph_pairs)) == len({b for _, b in glyph_pairs})
        windows[label] = tuple(zip(left, right))
    assert tuple(windows) == tuple(f'P{i:02}' for i in range(1, 19))
    return windows


def trim_scopes(windows, trim):
    scopes = {k: v[trim:len(v) - trim] for k, v in windows.items()}
    values = tuple(scopes.values())
    for label, group in zip(POOLS, (values[:5], values[5:], values)):
        scopes[label] = tuple(dict.fromkeys(edge for sequence in group for edge in sequence))
    return scopes


def traversal(body, ordinal, routing):
    return body.name[0] == 'W' if routing == 'side' else ordinal % 2 == 1


def geometry(bodies, independent=False):
    rows = {}
    for index, info in enumerate(bodies):
        if independent:
            offset = 0
            widths = Counter(slot.row_pair for slot in info.stencil)
            widths[0] -= 1
            for ordinal in range(len(widths)):
                for t in range(offset, offset + widths[ordinal]):
                    rows[index, t] = (ordinal, offset)
                offset += widths[ordinal]
            assert offset == len(info.glyphs)
        else:
            first = {}
            for t, ordinal in enumerate(info.row_ids):
                rows[index, t] = (ordinal, first.setdefault(ordinal, t))
    return rows


def ciphertext(bodies, observed, inventory):
    ranking = ranks(inventory)
    return {(i, t): ranking[value] for i, body in enumerate(observed) for t, value in enumerate(body)}


def observations(bodies, rows, values, clock, routing):
    locations = {}
    for cell, (ordinal, start) in rows.items():
        shift = ordinal if clock == 'ordinal' else start
        locations[cell] = (shift, traversal(bodies[cell[0]], ordinal, routing), values[cell])
    return locations


def equation(left, right, n):
    shift_a, reverse_a, a = left
    shift_b, reverse_b, b = right
    return (reverse_a, (a - shift_a) % n), (reverse_b, (b - shift_b) % n), (shift_a - shift_b) % n


def terms(*trails):
    weights = Counter()
    for sequence, sign in trails:
        for step in sequence:
            weights[abs(step) - 1] += sign if step > 0 else -sign
    return [(edge, weight) for edge, weight in sorted(weights.items()) if weight]


def graph_proof(equations, n):
    graph = defaultdict(list)
    for i, (a, b, delta) in enumerate(equations, 1):
        graph[a].append((b, delta, i))
        graph[b].append((a, -delta, -i))
    seen = {}
    for origin in graph:
        if origin in seen:
            continue
        seen[origin] = 0, ()
        queue = deque([origin])
        slots = {(origin[0], 0): origin}
        while queue:
            a = queue.popleft()
            offset, path = seen[a]
            for b, weight, edge in graph[a]:
                there = (offset + weight) % n
                trail = (*path, edge)
                if b in seen:
                    if seen[b][0] != there:
                        return {'kind': 'cycle', 'terms': terms((trail, 1), (seen[b][1], -1))}
                    continue
                slot = b[0], there
                if slot in slots:
                    other = slots[slot]
                    return {'kind': 'tie', 'terms': terms((trail, 1), (seen[other][1], -1)),
                            'from': other, 'to': b}
                seen[b] = there, trail
                slots[slot] = b
                queue.append(b)
    return None


def union_audit(equations, n):
    """Independent consistency and injectivity check using relative offsets."""
    parent = {}
    delta_to_parent = {}

    def root(node):
        offset = 0
        while node in parent:
            offset += delta_to_parent[node]
            node = parent[node]
        return node, offset % n

    nodes = set()
    for a, b, diff in equations:
        nodes.update((a, b))
        left, offset_a = root(a)
        right, offset_b = root(b)
        component_diff = (diff + offset_a - offset_b) % n
        if left == right:
            if component_diff:
                return False
        else:
            parent[right] = left
            delta_to_parent[right] = component_diff
    return len({(root(node), node[0]) for node in nodes}) == len(nodes)


def replay_graph(proof, observations, edges, n):
    residual = 0
    coefficients = Counter()
    for index, factor in proof['terms']:
        left, right = edges[index]
        a, b = observations[left], observations[right]
        left_node = a[1], (a[2] - a[0]) % n
        right_node = b[1], (b[2] - b[0]) % n
        coefficients[right_node] += factor
        coefficients[left_node] -= factor
        residual += factor * (a[0] - b[0])
    coefficients = {node: value % n for node, value in coefficients.items() if value % n}
    if proof['kind'] == 'cycle':
        assert coefficients == {} and residual % n != 0
    else:
        a, b = proof['from'], proof['to']
        assert a != b and a[0] == b[0]
        assert coefficients == {a: n - 1, b: 1} and residual % n == 0
    return {'kind': proof['kind'], 'terms': [[i, factor, edges[i]] for i, factor in proof['terms']],
            'left': proof.get('from'), 'right': proof.get('to'), 'residual': residual % n}


def fixed_result(edges, primary, independent, n=SIZE):
    equations = [equation(primary[a], primary[b], n) for a, b in edges]
    proof = graph_proof(equations, n)
    reference = [equation(independent[a], independent[b], n) for a, b in edges]
    assert (proof is None) == union_audit(reference, n)
    return replay_graph(proof, independent, edges, n) if proof else None


def within_row_proof(edges, rows, facts):
    outbound_to_inbound = {}
    inbound_to_outbound = {}
    for i, (a, b) in enumerate(edges):
        r = rows[a][0]
        if r != rows[b][0]:
            continue
        _, reverse_a, c = facts[a]
        _, reverse_b, d = facts[b]
        if reverse_a == reverse_b:
            if c != d:
                return {'kind': 'same_direction', 'indices': [i]}
            continue
        east, west = (d, c) if reverse_a else (c, d)
        prior_west, j = outbound_to_inbound.setdefault((r, east), (west, i))
        if prior_west != west:
            return {'kind': 'conflicting_west', 'indices': [j, i]}
        prior_east, j = inbound_to_outbound.setdefault((r, west), (east, i))
        if prior_east != east:
            return {'kind': 'conflicting_east', 'indices': [j, i]}
    return None


def check_within_rows(edges, rows, facts, proof):
    pair_sets = defaultdict(set)
    for left, right in edges:
        a, b = rows[left][0], rows[right][0]
        if a != b:
            continue
        _, reverse_a, c = facts[left]
        _, reverse_b, d = facts[right]
        if reverse_a == reverse_b:
            if c != d:
                pair_sets['direct'].add((c, d))
        else:
            pair_sets[a].add((d, c) if reverse_a else (c, d))
    groups = [pairs for ordinal, pairs in pair_sets.items() if ordinal != 'direct']
    ref_conflict = bool(pair_sets['direct']) or any(
        len(pairs) != min(len({c for c, _ in pairs}), len({d for _, d in pairs})) for pairs in groups)
    assert ref_conflict == (proof is not None)
    if not proof:
        return None
    cited = [edges[i] for i in proof['indices']]
    pairs = []
    ordinals = set()
    for left, right in cited:
        assert rows[left][0] == rows[right][0]
        ordinals.add(rows[left][0])
        _, reverse_a, c = facts[left]
        _, reverse_b, d = facts[right]
        if proof['kind'] == 'same_direction':
            assert reverse_a == reverse_b and c != d
            pairs.append((c, d))
        else:
            assert reverse_a != reverse_b
            pairs.append((d, c) if reverse_a else (c, d))
    assert len(ordinals) == 1
    if proof['kind'] == 'conflicting_west':
        assert pairs[0][0] == pairs[1][0] and pairs[0][1] != pairs[1][1]
    if proof['kind'] == 'conflicting_east':
        assert pairs[0][1] == pairs[1][1] and pairs[0][0] != pairs[1][0]
    return {'kind': proof['kind'], 'edges': cited, 'glyph_pairs_in_chart_ranks': pairs,
            'ordinal': next(iter(ordinals))}


def within_result(edges, primary, independent, rows, physical_rows):
    proof = within_row_proof(edges, rows, primary)
    return check_within_rows(edges, physical_rows, independent, proof)


def disjoint_proofs(edges, checker):
    proofs = []
    while edges:
        proof = checker(edges)
        if proof is None:
            break
        proofs.append(proof)
        cited = proof.get('edges', ()) if 'edges' in proof else [edge for _, _, edge in proof['terms']]
        cells = {cell for edge in cited for cell in edge}
        assert cells
        edges = [edge for edge in edges if cells.isdisjoint(edge)]
    return proofs


def components(cells, edges):
    neighbours = {cell: [] for cell in cells}
    for a, b in edges:
        neighbours[a].append(b)
        neighbours[b].append(a)
    visited = set()
    for root in cells:
        if root in visited:
            continue
        visited.add(root)
        members, queue = [], [root]
        while queue:
            cell = queue.pop()
            members.append(cell)
            for other in neighbours[cell]:
                if other not in visited:
                    visited.add(other)
                    queue.append(other)
        yield members


def supplied_packet(bodies, rows, edges, rng, clock, routing, by_row, anchor):
    tables = {}
    decks = {}
    for cell, (ordinal, first) in rows.items():
        deck_index = ordinal if by_row else 0
        if deck_index not in decks:
            there = rng.sample(range(SIZE), SIZE)
            decks[deck_index] = there, [there.index(rank) for rank in range(SIZE)]
        shift = ordinal if clock == 'ordinal' else first
        mapping = decks[deck_index][int(traversal(bodies[cell[0]], ordinal, routing))]
        tables[cell] = tuple((mapping[(rank - shift) % SIZE] + shift) % SIZE for rank in range(SIZE))
    plain = {}
    output = {}
    for group in components(rows, edges):
        for pick in rng.sample(range(SIZE), SIZE):
            block = {cell: tables[cell][pick] for cell in group}
            if any(not t and value != anchor for (_, t), value in block.items()):
                continue
            if any(value == block.get(neighbour, output.get(neighbour))
                   for (i, t), value in block.items() for neighbour in ((i, t - 1), (i, t + 1))):
                continue
            output.update(block)
            plain.update(dict.fromkeys(group, pick))
            break
        else:
            raise AssertionError('No valid component rank for the supplied copy packet')
    assert all(plain[a] == plain[b] for a, b in edges)
    assert all(output[i, t - 1] != output[i, t] for i, t in rows if t)
    assert all(output[cell] == tables[cell][plain[cell]] for cell in rows)
    return output


def qualify_tiny():
    rng = random.Random(20261203326)
    size = 5
    tables = [(table, tuple(table.index(i) for i in range(size))) for table in permutations(range(size))]
    rejected = genuinely_impossible = 0
    for draw in range(96):
        edges = [(i, i + 4) for i in range(4)]
        shifts = [rng.randrange(7) for _ in range(8)]
        directions = [rng.choice((False, True)) for _ in shifts]
        if draw % 2:
            glyphs = [rng.randrange(size) for _ in shifts]
            edges += [(rng.randrange(8), rng.randrange(8)) for _ in range(4)]
        else:
            plain = [rng.randrange(size) for _ in range(4)] * 2
            table = rng.choice(tables)
            glyphs = [(table[reverse][(p - s) % size] + s) % size
                      for p, s, reverse in zip(plain, shifts, directions)]
        probe = dict(enumerate(zip(shifts, directions, glyphs)))
        bad = fixed_result(edges, probe, probe, size) is not None
        possible = False
        for forward, inverse in tables:
            decoded = [((forward if reverse else inverse)[(c - s) % size] + s) % size
                       for s, reverse, c in probe.values()]
            if all(decoded[a] == decoded[b] for a, b in edges):
                possible = True
                break
        assert not bad or not possible
        if draw % 2 == 0:
            assert possible and not bad
        rejected += bad
        genuinely_impossible += not possible
    return {'cases': 96, 'certified': rejected, 'exactly_infeasible': genuinely_impossible}


def packet_results(bodies, rows, physical_rows, values, scopes, retain=False):
    detectors = {}
    for setting in DECLARATIONS:
        main = observations(bodies, rows, values, setting.clock, setting.routing)
        independent = observations(bodies, physical_rows, values, setting.clock, setting.routing)
        detectors[setting.label] = lambda edges, a=main, b=independent: fixed_result(edges, a, b)
    for routing in ROUTES:
        main = observations(bodies, rows, values, 'ordinal', routing)
        independent = observations(bodies, physical_rows, values, 'ordinal', routing)
        detectors['independent_rows/' + routing] = (
            lambda edges, a=main, b=independent: within_result(edges, a, b, rows, physical_rows))
    results = {}
    for view, windows in scopes.items():
        by_setting = {}
        for label, check in detectors.items():
            witnesses = {window: check(edges) for window, edges in windows.items()}
            if retain:
                by_setting[label] = {'witnesses': witnesses, 'greedy_disjoint': {
                    pool: disjoint_proofs(windows[pool], check) for pool in POOLS}}
            else:
                by_setting[label] = {scope: witness is not None for scope, witness in witnesses.items()}
        results[view] = by_setting
    return results


def validate_plants(bodies, rows, physical, scopes, anchor):
    rng_fixed = random.Random(20261203324)
    rng_independent = random.Random(20261203325)
    pooled = scopes['full']['pooled']
    count = 0
    for setting in DECLARATIONS:
        for _ in range(6):
            values = supplied_packet(bodies, rows, pooled, rng_fixed, setting.clock, setting.routing, False, anchor)
            main = observations(bodies, rows, values, setting.clock, setting.routing)
            audit = observations(bodies, physical, values, setting.clock, setting.routing)
            for view in scopes.values():
                assert all(fixed_result(edges, main, audit) is None for edges in view.values())
            count += 1
    for routing in ROUTES:
        for _ in range(4):
            values = supplied_packet(bodies, rows, pooled, rng_independent, 'ordinal', routing, True, anchor)
            main = observations(bodies, rows, values, 'ordinal', routing)
            audit = observations(bodies, physical, values, 'ordinal', routing)
            for view in scopes.values():
                assert all(within_result(edges, main, audit, rows, physical) is None for edges in view.values())
            count += 1
    return count


def main():
    signal.alarm(600)
    started = time.perf_counter()
    tiny = qualify_tiny()
    bodies = read_eyes()
    rows, physical = geometry(bodies), geometry(bodies, independent=True)
    assert rows == physical
    assert len({ordinal for ordinal, _ in rows.values()}) == len({s for _, s in rows.values()})
    windows = atlas_windows(bodies)
    scopes = {label: trim_scopes(windows, trim) for label, trim in zip(VIEWS, TRIMS)}
    trial = json.loads((RESULTS / 'trial.json').read_text(encoding='utf-8'))
    profiles = json.loads((RESULTS / 'profiles.json').read_text(encoding='utf-8'))
    inventory = trial['inventory']
    supplied = validate_plants(bodies, rows, physical, scopes, inventory.index(66))
    observed = [body.glyphs for body in bodies]
    eyes = packet_results(bodies, rows, physical, ciphertext(bodies, observed, inventory), scopes, retain=True)
    rng_histogram = random.Random(SEED)
    rng_relabel = random.Random(20261203321)
    nulls = []
    for draw in range(N_NULLS):
        shuffled, metadata = shuffle_packet(bodies, rng_histogram)
        assert all(trial['nulls'][draw][key] == value for key, value in metadata.items())
        relabeled = relabel_packet(bodies, rng_relabel)
        changed = sum(a != b for ref, row in zip(observed, relabeled) for a, b in zip(ref, row))
        assert profiles['nulls'][draw]['relabel_changed'] == changed
        nulls.append({'draw': draw + 1, **{label: packet_results(bodies, rows, physical,
                                                               ciphertext(bodies, packet, inventory), scopes)
                     for label, packet in (('histogram', shuffled), ('relabel', relabeled))}})
    data = {'command': 'python3 -B scripts/work/W319/copies.py', 'atlas': manifest(ATLAS),
            'comparisons': {label: {window: len(edges) for window, edges in groups.items()}
                            for label, groups in scopes.items()},
            'tiny': tiny, 'supplied_packets': supplied, 'eyes': eyes, 'nulls': nulls,
            'elapsed_seconds': time.perf_counter() - started}
    path = RESULTS / 'copies.json'
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    for view, by_setting in eyes.items():
        for setting, details in by_setting.items():
            print(view, setting, sum(bool(w) for k, w in details['witnesses'].items() if k.startswith('P') and k not in POOLS),
                  [len(details['greedy_disjoint'][pool]) for pool in POOLS])
    print(tiny)


if __name__ == '__main__':
    main()
