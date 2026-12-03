"""Certify plaintext-profile lower bounds without completing any glyph chart."""

import random
import time
from collections import Counter
from itertools import combinations, permutations, product

import profile
import replay
import trial

N = 83
STEPS = (1, -1)
PHASES = tuple(product(('zero', 'frame'), range(30), STEPS))
SEED = 20261803170


def hall_shortage(residual):
    n = len(residual)
    domains = [sum(1 << j for j, value in enumerate(row) if value == 0) for row in residual]
    assert all(domains)
    few = Counter(mask for mask in domains if bin(mask).count('1') <= 3)
    singletons = sorted((1 << j for j in range(n)), key=lambda mask: (-few[mask], mask))
    singleton_best = [sum(singletons[:k]) for k in range(1, min(n, 3) + 1)]
    observed_pairs = [mask for mask in few if bin(mask).count('1') == 2]
    candidates = set(few).union(singleton_best)
    for mask in observed_pairs:
        candidates.update(mask | (1 << rank) for rank in range(n))
    best = None
    deficit = 0
    for mask in sorted(candidates):
        submask, need = mask, 0
        while submask:
            need += few[submask]
            submask = (submask - 1) & mask
        shortage = need - bin(mask).count('1')
        if shortage > deficit:
            best, deficit = mask, shortage
    if best is None:
        return None
    columns = [j for j in range(n) if (best >> j) & 1]
    rows = [i for i, mask in enumerate(domains) if not mask & ~best]
    assert len(rows) - len(columns) == deficit
    assert all(value > 0 for i in rows for j, value in enumerate(residual[i]) if j not in columns)
    return {'rows': rows, 'columns': columns, 'deficit': deficit}


def dual_certificate(costs):
    u = [min(row) for row in costs]
    reduced = [[value - u[i] for value in row] for i, row in enumerate(costs)]
    v = [min(column) for column in zip(*reduced)]
    residual = [[value - v[j] for j, value in enumerate(row)] for row in reduced]
    assert all(u[i] + v[j] <= value for i, row in enumerate(costs) for j, value in enumerate(row))
    hall_row = hall_shortage(residual)
    hall_col = hall_shortage(tuple(zip(*residual)))
    baseline = sum(u) + sum(v)
    extra = max((witness['deficit'] for witness in (hall_row, hall_col) if witness), default=0)
    return {'baseline': baseline, 'bound': baseline + extra, 'row_hall': hall_row, 'column_hall': hall_col}


def tiny_controls(rng):
    tightened = 0
    for n in (3, 4, 5):
        for i in range(32):
            matrix = [[rng.randrange(6) for _ in range(n)] for _ in range(n)]
            if i % 2 == 0:
                for better in (0, 1):
                    matrix[better] = [int(j != 0) for j in range(n)]
            cert = dual_certificate(matrix)
            actual = min(sum(matrix[i][j] for i, j in enumerate(assignment))
                         for assignment in permutations(range(n)))
            assert cert['baseline'] <= cert['bound'] <= actual
            tightened += cert['bound'] > cert['baseline']
            for field in ('row_hall', 'column_hall'):
                # Independently validate the maxima against every small domain
                # set on the corresponding reduced matrix orientation.
                u = [min(row) for row in matrix]
                v = [min(matrix[i][j] - u[i] for i in range(n)) for j in range(n)]
                residual = [[matrix[i][j] - u[i] - v[j] for j in range(n)] for i in range(n)]
                if field == 'column_hall':
                    residual = list(zip(*residual))
                possible = 0
                for k in range(1, min(3, n) + 1):
                    for ranks in combinations(range(n), k):
                        used = set(ranks)
                        covered = sum(all(c > 0 or j in used for j, c in enumerate(row)) for row in residual)
                        possible = max(possible, covered - k)
                observed = cert[field]['deficit'] if cert[field] else 0
                assert observed == possible
    return {'instances': 96, 'hall_increased_bound': tightened}


def prepare_profiles():
    membership = [frozenset(i for i, char in enumerate(trial.ALPHABET) if char in allowed)
                  for allowed in profile.PALETTES]
    inverse = [tuple(sum(1 << ((rank + shift) % N) for rank in allowed) for shift in range(N))
               for allowed in membership]
    # Forward tally moves one allowed plaintext token at a time onto a chart slot.
    forward = []
    for allowed in membership:
        outside = []
        for shift in range(N):
            row = [1] * N
            slot = shift
            for rank in range(N):
                if rank in allowed:
                    row[slot] = 0
                slot = (slot + 1) % N
            outside.append(row)
        forward.append(outside)
    return membership, inverse, forward


def cell_buckets(packet, frames, phase_law):
    origin, phase, step = phase_law
    groups = [[[] for _ in range(N)] for _ in range(2)]
    for name, row in packet.items():
        for t, glyph in enumerate(row):
            bit = replay.pin(t, frames[name], origin, phase)
            groups[bit][glyph].append((step * t) % N)
    return groups


def tally_costs(times, translations):
    if not times:
        return [0] * N
    planes = []
    for shift in times:
        carry = translations[shift]
        for i, plane in enumerate(planes):
            if not carry:
                break
            planes[i] = carry ^ plane
            carry &= plane
        if carry:
            planes.append(carry)
    return [len(times) - sum(((plane >> r) & 1) << j for j, plane in enumerate(planes)) for r in range(N)]


def independent_costs(packet, frames, phase_law, forward):
    origin, phase, step = phase_law
    result = [[[0] * N for _ in range(N)] for _ in range(2)]
    for name, body in packet.items():
        wheel = 0
        bit_clock = ((frames[name] if origin == 'frame' else 0) + phase) % 30
        for glyph in body:
            target = result[trial.PINS[bit_clock]][glyph]
            costs = forward[wheel]
            for r, value in enumerate(costs):
                target[r] += value
            wheel = (wheel + step) % N
            bit_clock = (bit_clock + 1) % 30
    return result


def setting_bound(packet, frames, phase_law, translations, forward, verify):
    groups = cell_buckets(packet, frames, phase_law)
    decisions = []
    for table, forward_table in zip(translations, forward):
        matrices = [[tally_costs(times, table) for times in pin] for pin in groups]
        if verify:
            assert matrices == independent_costs(packet, frames, phase_law, forward_table)
        decisions.append([dual_certificate(matrix) for matrix in matrices])
    return decisions


def control_packets(lengths, frames, membership, translations, forward, rng):
    checked = []
    for p, palette in enumerate(membership):
        for i, (origin, step) in enumerate(product(('zero', 'frame'), STEPS)):
            phase_law = (origin, (7 * i + p) % 30, step)
            charts = [rng.sample(range(N), N) for _ in range(2)]
            ordered = sorted(palette)
            packet = {}
            for name, length in lengths.items():
                ranks = ordered + [rng.choice(ordered) for _ in range(length - len(ordered))]
                packet[name] = [
                    charts[replay.pin(t, frames[name], origin, phase_law[1])][(rank + step * t) % N]
                    for t, rank in enumerate(ranks)
                ]
            decisions = setting_bound(packet, frames, phase_law, translations, forward, verify=True)
            assert all(chart['bound'] == 0 for chart in decisions[p])
            checked.append({'profile': len(palette), 'phase_law': phase_law, 'bound': 0})
    return checked


def packet_menu(packet, frames, translations, forward, verify):
    return [setting_bound(packet, frames, setting, translations, forward, verify) for setting in PHASES]


def summary(menu):
    per_setting = [[sum(item['bound'] for item in chart_pair) for chart_pair in row] for row in menu]
    return {'minima': [min(values) for values in zip(*per_setting)],
            'positive_settings': [sum(v > 0 for v in values) for values in zip(*per_setting)],
            'maxima': [max(values) for values in zip(*per_setting)]}


def main():
    started = time.perf_counter()
    rng = random.Random(SEED)
    membership, translations, forward = prepare_profiles()
    tiny = tiny_controls(rng)
    raw = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    assert raw == trial.read_csv()
    frames = {name: row[0] for name, row in raw.items()}
    lengths = {name: len(row) - 1 for name, row in raw.items()}
    controls = control_packets(lengths, frames, membership, translations, forward, rng)
    bodies = {name: row[1:] for name, row in raw.items()}
    eyes = packet_menu(bodies, frames, translations, forward, verify=True)
    nulls = []
    rng_null = random.Random(trial.SEED)
    for _ in range(8):
        packet, metadata = trial.matched_null(bodies, rng_null)
        menu = packet_menu(packet, frames, translations, forward, verify=False)
        nulls.append({**metadata, **summary(menu)})
    receipt = {'command': 'python3 -B scripts/work/W170/unnamed_profiles.py',
               'control_seed': SEED, 'tiny': tiny, 'controls': controls, 'phase_laws': PHASES,
               'eye_summary': summary(eyes), 'eye_certificates': eyes, 'null_summary': nulls,
               'elapsed_seconds': time.perf_counter() - started}
    trial.write(trial.RESULT / 'unnamed_profiles.json', receipt)
    print({'eye_summary': receipt['eye_summary'], 'null_minima': [row['minima'] for row in nulls],
           'elapsed_seconds': receipt['elapsed_seconds']})


if __name__ == '__main__':
    main()
