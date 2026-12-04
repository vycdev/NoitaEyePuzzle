"""Test whether same-row opposite-side copy arrows can belong to a square."""

import json
import random
import signal
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations

from copies import TRIMS, VIEWS, atlas_windows, geometry, trim_scopes
from profiles import relabel_packet
from trial import N_NULLS, RESULTS, SEED, SIZE, read_eyes, shuffle_packet


def components(size, arrows):
    outgoing = dict(arrows)
    incoming = set(outgoing.values())
    assert len(arrows) == len(outgoing) == len(incoming)
    paths, closed, seen = [], [], set()
    for i in range(size):
        if i not in incoming:
            length, current = 0, i
            while current is not None:
                assert current not in seen
                seen.add(current)
                length += 1
                current = outgoing.get(current)
            paths.append(length)
    for i in range(size):
        if i not in seen:
            length, current = 0, i
            while current not in seen:
                seen.add(current)
                length += 1
                current = outgoing[current]
            assert current == i
            closed.append(length)
    assert sum(closed) + sum(paths) == size
    return tuple(sorted(closed)), tuple(sorted(paths))


def union_components(size, arrows):
    parent = list(range(size))

    def root(i):
        while i != parent[i]:
            i = parent[i]
        return i

    outgoing = dict(arrows)
    for a, b in arrows:
        parent[root(b)] = root(a)
    sets = defaultdict(list)
    for i in range(size):
        sets[root(i)].append(i)
    cycles, paths = [], []
    for vertices in sets.values():
        (cycles if all(i in outgoing for i in vertices) else paths).append(len(vertices))
    return tuple(sorted(cycles)), tuple(sorted(paths))


def residual_possible(paths):
    if not paths or any(weight % 2 for weight in paths):
        return True
    half, odd = divmod(sum(paths), 2)
    if odd:
        return False
    sums = 1
    for weight in paths:
        sums |= sums << weight
    return bool(sums & (1 << half))


def allocate(paths, need):
    """Yield the sorted path multisets left by one cycle of the needed size."""
    sizes = tuple(sorted(Counter(paths).items(), reverse=True))

    def subtract(index, remaining, leftovers):
        if not remaining:
            yield tuple(sorted(leftovers + [size for size, copies in sizes[index:] for _ in range(copies)]))
        elif index < len(sizes):
            size, copies = sizes[index]
            for selected in range(min(copies, remaining // size) + 1):
                yield from subtract(index + 1, remaining - selected * size, leftovers + [size] * (copies - selected))

    yield from subtract(0, need, [])


@lru_cache(maxsize=16384)
def can_fill(deficits, paths):
    if not deficits:
        return residual_possible(paths)
    if sum(deficits) > sum(paths):
        return False
    return any(can_fill(deficits[1:], rest) for rest in allocate(paths, deficits[0]))


@lru_cache(maxsize=16384)
def square_sizes(closed, paths):
    deficits = tuple(sorted((k for k, count in Counter(closed).items() if k % 2 == 0 and count % 2), reverse=True))
    if len(paths) - sum(k != 1 for k in paths) > sum(deficits):
        return True
    return can_fill(deficits, paths)


def check_arrows(size, arrows):
    a = components(size, arrows)
    b = union_components(size, arrows)
    assert a == b
    verdict = square_sizes(*a)
    if 2 * len(arrows) < size:
        assert verdict
    return verdict, a


def candidate_pairs(bodies, edges, recorded, rows):
    seen = defaultdict(dict)
    for a, b in edges:
        if bodies[a[0]].name[0] == bodies[b[0]].name[0]:
            continue
        ordinal = rows[a][0]
        if ordinal != rows[b][0]:
            continue
        if bodies[a[0]].name.startswith('W'):
            a, b = b, a
        pair = recorded[a[0]][a[1]], recorded[b[0]][b[1]]
        seen[ordinal].setdefault(pair, (a, b))
    return seen


def scan_scope(bodies, edges, recorded, rows, audit_rows):
    stage_pairs = candidate_pairs(bodies, edges, recorded, rows)
    audit = defaultdict(set)
    for a, b in edges:
        index_a, index_b = a[0], b[0]
        ordinal = audit_rows[a][0]
        if ordinal != audit_rows[b][0]:
            continue
        if (index_a % 2) != (index_b % 2):
            left, right = (b, a) if index_a % 2 else (a, b)
            audit[ordinal].add((recorded[left[0]][left[1]], recorded[right[0]][right[1]]))
    assert {ordinal: set(arrows) for ordinal, arrows in stage_pairs.items()} == audit
    result = []
    for ordinal, witnesses in sorted(stage_pairs.items()):
        count = len(witnesses)
        east = {}
        west = {}
        record = {'ordinal': ordinal, 'distinct_arrows': count}
        conflict = None
        for a, b in witnesses:
            if a in east and east[a] != b:
                conflict = ((a, east[a]), (a, b))
                break
            if b in west and west[b] != a:
                conflict = ((west[b], b), (a, b))
                break
            east[a], west[b] = b, a
        assert (conflict is None) == (count == len({a for a, _ in witnesses}) == len({b for _, b in witnesses}))
        if conflict:
            record['decision'] = 'map_conflict'
            record['conflicting_arrows'] = [(arrow, witnesses[arrow]) for arrow in conflict]
        else:
            possible, (closed, paths) = check_arrows(SIZE, tuple(witnesses))
            record['decision'] = 'square_completion_possible' if possible else 'square_impossible'
            record['closed_cycles'] = dict(sorted(Counter(closed).items()))
            record['paths'] = dict(sorted(Counter(paths).items()))
        result.append(record)
    return result


def scan_packet(bodies, packet, rows, physical_rows, scopes):
    return {view: {label: scan_scope(bodies, edges, packet, rows, physical_rows)
                   for label, edges in scope.items()} for view, scope in scopes.items()}


def exhaustive():
    total = feasible = 0
    for n in range(1, 7):
        expected = set()
        vertices = tuple(range(n))
        subsets = [s for count in range(n + 1) for s in combinations(vertices, count)]
        for table in permutations(vertices):
            square = [table[table[i]] for i in vertices]
            for subset in subsets:
                expected.add(tuple((i, square[i]) for i in subset))
        for domain in subsets:
            for images in permutations(vertices, len(domain)):
                arrows = tuple(zip(domain, images))
                verdict, _ = check_arrows(n, arrows)
                assert verdict == (arrows in expected)
                feasible += verdict
                total += 1
    return {'size_max': 6, 'injective_partial_maps': total, 'possible': feasible, 'impossible': total - feasible}


def from_sizes(closed, paths):
    arcs = []
    start = 0
    for length in closed:
        arcs.extend((start + index, start + (index + 1) % length) for index in range(length))
        start += length
    for length in paths:
        arcs.extend((start + index, start + index + 1) for index in range(length - 1))
        start += length
    assert start == SIZE
    return tuple(arcs)


def full_size():
    sharp = from_sizes((1,), (2,) * 41)
    missing = from_sizes((2,), (3,) * 27)
    competing = from_sizes((2, 4), (2, 2, 73))
    named = [('sharp_counterexample', sharp, False), ('one_edge_removed', sharp[:-1], True),
             ('missing_partner', missing, False), ('partner_repair', missing[:-1], True),
             ('competing_deficits', competing, False),
             ('competing_deficits_repair', from_sizes((2, 4), (2, 2, 2, 71)), True)]
    assert len(sharp) == 42
    assert can_fill((2,), (2, 2, 73)) and can_fill((4,), (2, 2, 73))
    controls = []
    for label, edges, expected in named:
        decision, (closed, paths) = check_arrows(SIZE, edges)
        assert decision == expected
        controls.append({'control': label, 'edges': len(edges), 'square_completion': decision,
                         'closed': closed, 'paths': paths})
    rng = random.Random(20261203328)
    for i in range(32):
        table = rng.sample(range(SIZE), SIZE)
        domain = sorted(rng.sample(range(SIZE), (7 * i) % (SIZE + 1)))
        arrows = tuple((rank, table[table[rank]]) for rank in domain)
        assert check_arrows(SIZE, arrows)[0]
    return {'explicit': controls, 'supplied_square_restrictions': 32}


def summarize(packet):
    return {view: {label: dict(Counter(record['decision'] for record in rows))
                   for label, rows in scopes.items()} for view, scopes in packet.items()}


def main():
    signal.alarm(600)
    started = time.perf_counter()
    tiny = exhaustive()
    plants = full_size()
    bodies = read_eyes()
    rows = geometry(bodies)
    physical_rows = geometry(bodies, independent=True)
    assert rows == physical_rows and all((body.name[0] == 'W') == bool(i % 2) for i, body in enumerate(bodies))
    scopes = {view: trim_scopes(atlas_windows(bodies), trim) for view, trim in zip(VIEWS, TRIMS)}
    reference = json.loads((RESULTS / 'trial.json').read_text(encoding='utf-8'))
    relabel_reference = json.loads((RESULTS / 'profiles.json').read_text(encoding='utf-8'))
    original = [body.glyphs for body in bodies]
    assert reference['inventory'] == list(range(SIZE))
    original_audit = [[slot.value for slot in body.stencil[1:]] for body in bodies]
    assert original == original_audit
    eyes = scan_packet(bodies, original, rows, physical_rows, scopes)
    rng_histogram = random.Random(SEED)
    rng_relabel = random.Random(20261203321)
    nulls = []
    for draw in range(N_NULLS):
        shuffled, metadata = shuffle_packet(bodies, rng_histogram)
        assert all(reference['nulls'][draw][key] == value for key, value in metadata.items())
        relabeled = relabel_packet(bodies, rng_relabel)
        changed = sum(a != b for ref, row in zip(original, relabeled) for a, b in zip(ref, row))
        assert relabel_reference['nulls'][draw]['relabel_changed'] == changed
        control_pair = [('histogram', shuffled), ('relabel', relabeled)]
        nulls.append({'draw': draw + 1, **{name: summarize(scan_packet(bodies, packet, rows, physical_rows, scopes))
                                          for name, packet in control_pair}})
    result = {'command': 'python3 -B scripts/work/W319/square.py', 'tiny': tiny, 'controls': plants,
              'eye': eyes, 'nulls': nulls, 'elapsed_seconds': time.perf_counter() - started}
    path = RESULTS / 'square.json'
    path.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    for view, windows in summarize(eyes).items():
        print(view, windows, flush=True)
    print(tiny)


if __name__ == '__main__':
    main()
