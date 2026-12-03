"""Cover independent pin origins by replayable blocks of chart contradictions."""

import random
import time
from itertools import product

import chart_proofs as proof
import free_pins
import replay
import trial

PLANT_SEED = 20261703170
CPU_CAP = 1800


def phase_digits(index, base, size):
    out = [0] * size
    for col in range(size - 1, -1, -1):
        index, out[col] = divmod(index, base)
    return tuple(out)


def phase_index(digits, base):
    result = 0
    for digit in digits:
        result = result * base + digit
    return result


def pin_tables(raw, pairs, base):
    cells = {cell for pair in pairs for cell in pair}
    return {cell: tuple((trial.PINS[(cell[1] + p) % 30], raw[cell[0]][cell[1] + 1])
                       for p in range(base)) for cell in cells}


def evaluated_edges(pairs, pins, phases):
    return {j: proof.Edge(a, b, pins[a][phases[a[0]]], pins[b][phases[b[0]]])
            for j, (a, b) in enumerate(pairs)}


def reference_edges(pairs, physical, phases, indices=None):
    indexed = enumerate(pairs) if indices is None else ((j, pairs[j]) for j in indices)
    return {
        j: proof.Edge(a, b, (replay.pin(a[1], 0, 'zero', phases[a[0]]), physical[a[0]][a[1] + 1]),
                      (replay.pin(b[1], 0, 'zero', phases[b[0]]), physical[b[0]][b[1] + 1]))
        for j, (a, b) in indexed
    }


def cover_block(remaining, allowed, base):
    newly_covered = 0
    last_mask = sum(1 << phase for phase in allowed[-1])
    for prefix in product(*allowed[:-1]):
        j = phase_index(prefix, base)
        newly_covered += bin(remaining[j] & last_mask).count('1')
        remaining[j] &= ~last_mask
    return newly_covered


def block_domains(pairs, pins, names, digits, certificate, base):
    support = {cell for k, _ in certificate['terms'] for cell in pairs[k]}
    return [tuple(p for p in range(base)
                  if all(pins[cell][p] == pins[cell][phase] for cell in support if cell[0] == name))
            for name, phase in zip(names, digits)]


def census(pairs, raw, names, base, deadline, *, remaining=None, active=None, first_survivor=False):
    # The final tuple coordinate is stored as a bit mask for each prefix.
    if remaining is None:
        remaining = [(1 << base) - 1] * base ** (len(names) - 1)
    pins = pin_tables(raw, pairs, base)
    blocks, survivors = [], []
    capped = False
    for j in range(len(remaining)):
        prefix = phase_digits(j, base, len(names) - 1)
        while remaining[j]:
            if time.process_time() >= deadline:
                capped = True
                break
            next_bit = remaining[j] & -remaining[j]
            digits = prefix + (next_bit.bit_length() - 1,)
            phases = dict(zip(names, digits))
            edges = evaluated_edges(pairs, pins, phases)
            if active is not None:
                edges = {k: edge for k, edge in edges.items() if k in active}
            conflict = proof.certify(edges, free_offsets=True)
            if conflict:
                allowed = block_domains(pairs, pins, names, digits, conflict, base)
                size = cover_block(remaining, allowed, base)
                assert size > 0 and not (remaining[j] & next_bit)
                blocks.append({'phase_vector': digits, 'certificate': conflict, 'newly_covered': size})
            else:
                remaining[j] ^= next_bit
                survivors.append(j * base + digits[-1])
                if first_survivor:
                    break
        if capped or (first_survivor and survivors):
            break
    return {'blocks': blocks, 'survivors': survivors,
            'unprocessed': sum(bin(row).count('1') for row in remaining), 'capped': capped}


def replay_coverage(result, pairs, physical, names, base, *, active=None, deadline=float('inf')):
    blocked = bytearray(base ** len(names))
    place_values = tuple(base ** exp for exp in range(len(names) - 1, -1, -1))
    for block in result['blocks']:
        if time.process_time() >= deadline:
            raise TimeoutError('Proof replay reached its CPU deadline')
        phases = dict(zip(names, block['phase_vector']))
        assert len(phases) == len(names) and all(0 <= p < base for p in phases.values())
        certificate = block['certificate']
        indices = [j for j, _ in certificate['terms']]
        assert active is None or all(j in active for j in indices)
        edges = reference_edges(pairs, physical, phases, indices)
        proof.verify(certificate, edges, free_offsets=True)
        support = {cell for j, _ in certificate['terms'] for cell in pairs[j]}
        allowed = []
        for name in names:
            ticks = sorted(t for label, t in support if label == name)
            signature = [replay.pin(t, 0, 'zero', phases[name]) for t in ticks]
            allowed.append(tuple(p for p in range(base)
                                 if [replay.pin(t, 0, 'zero', p) for t in ticks] == signature))
        newly_covered = 0
        for candidate in product(*allowed):
            index = sum(value * digit for value, digit in zip(place_values, candidate))
            if not blocked[index]:
                blocked[index] = 1
                newly_covered += 1
        assert newly_covered == block['newly_covered']
    for index in result['survivors']:
        if time.process_time() >= deadline:
            raise TimeoutError('Proof replay reached its CPU deadline')
        assert not blocked[index]
        phases = dict(zip(names, phase_digits(index, base, len(names))))
        edges = reference_edges(pairs, physical, phases)
        if active is not None:
            edges = {k: edge for k, edge in edges.items() if k in active}
        assert proof.reference_kind(edges, free_offsets=True) is None
    failed = sum(blocked)
    assert failed + len(result['survivors']) + result['unprocessed'] == len(blocked)
    return failed


def qualified_controls(groups, lengths, rng):
    base = 5
    checked = []
    for names, pairs in groups:
        components = free_pins.components(pairs)
        for _ in range(3):
            charts = [rng.sample(range(83), 83) for _ in range(2)]
            phases = {name: rng.randrange(base) for name in names}
            shifts = {name: rng.randrange(83) for name in names}
            plaintext = {name: [rng.randrange(83) for _ in range(lengths[name])] for name in names}
            for component in components:
                rank = rng.randrange(83)
                for name, t in component:
                    plaintext[name][t] = rank
            physical = {name: [0] + [
                charts[replay.pin(t, 0, 'zero', phases[name])][(rank + t + shifts[name]) % 83]
                for t, rank in enumerate(row)
            ] for name, row in plaintext.items()}
            result = census(pairs, physical, names, base, deadline=float('inf'))
            covered = replay_coverage(result, pairs, physical, names, base)
            direct_survivors = []
            for digits in product(range(base), repeat=len(names)):
                edges = reference_edges(pairs, physical, dict(zip(names, digits)))
                if proof.reference_kind(edges, free_offsets=True) is None:
                    direct_survivors.append(phase_index(digits, base))
            assert result['survivors'] == direct_survivors
            planted_index = phase_index([phases[name] for name in names], base)
            assert planted_index in direct_survivors
            checked.append({'bodies': names, 'base': base, 'blocked': covered,
                            'phases': base ** len(names), 'planted_phase_survived': True})
    return checked


def main():
    started = time.perf_counter()
    layout = free_pins.physical_edges(trial.read_atlas())
    groups = []
    for group in range(2):
        pairs = tuple(edge for edge, g in layout.items() if group == g)
        body_set = {name for pair in pairs for name, _ in pair}
        names = tuple(name for name in trial.NAMES if name in body_set)
        groups.append((names, pairs))
    physical = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    raw_csv = trial.read_csv()
    assert raw_csv == physical
    lengths = {name: len(row) - 1 for name, row in raw_csv.items()}
    controls = qualified_controls(groups, lengths, random.Random(PLANT_SEED))
    summaries, detail = [], []
    budget = CPU_CAP
    for names, pairs in groups:
        target_time = time.process_time()
        result = census(pairs, raw_csv, names, base=30, deadline=target_time + budget)
        enumeration_cpu = time.process_time() - target_time
        budget -= enumeration_cpu
        replay_start = time.process_time()
        blocked = replay_coverage(result, pairs, physical, names, base=30)
        replay_cpu = time.process_time() - replay_start
        summaries.append({'bodies': names, 'edges': len(pairs), 'attempted_proofs': len(result['blocks']),
                          'blocked': blocked, 'surviving': len(result['survivors']),
                          'unprocessed': result['unprocessed'], 'capped': result['capped'],
                          'target_enumeration_cpu_seconds': enumeration_cpu, 'replay_cpu_seconds': replay_cpu})
        detail.append({'names': names, 'edges': pairs, **result})
    manifest = trial.write(trial.GENERATED / 'independent_origins_proofs.json', detail)
    receipt = {'command': 'python3 -B scripts/work/W170/independent_origins.py',
               'plant_seed': PLANT_SEED, 'controls': controls, 'enumeration_cpu_cap': CPU_CAP,
               'groups': summaries, 'proofs': manifest, 'elapsed_seconds': time.perf_counter() - started}
    trial.write(trial.RESULT / 'independent_origins.json', receipt)
    print({'groups': summaries, 'elapsed_seconds': receipt['elapsed_seconds']})


if __name__ == '__main__':
    main()
