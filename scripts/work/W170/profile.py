"""Count characters forced outside named profiles for either literal chart."""

import random
import time
from itertools import groupby

import replay
import trial

N = 83
STEPS = range(1, N)
OFFSETS = range(N)
MASK = (1 << N) - 1
PUNCTUATION = '\"\'(),-.:;!?'
PALETTES = tuple(map(frozenset, (
    trial.HEAD,
    trial.HEAD + PUNCTUATION,
    trial.HEAD + PUNCTUATION + '0123456789',
    trial.HEAD + PUNCTUATION + '0123456789abcdefghijklmno',
)))
WIDTHS = (30, 41, 51, 66)


def inverse_masks(charts, membership):
    tables = trial.inverse(charts)
    masks = []
    for allowed in membership:
        profile = {}
        for glyph in charts[0]:
            translations = {(table[glyph] - rank) % N for table in tables for rank in allowed}
            profile[glyph] = sum(1 << shift for shift in translations)
        masks.append(profile)
    return masks


def forward_lookup(charts, membership):
    return [
        [{chart[(rank + shift) % N] for chart in charts for rank in allowed} for shift in OFFSETS]
        for allowed in membership
    ]


def bit_parallel_costs(body, profile, step):
    """Sum the 83 independent offset counters in bit planes."""
    planes = []
    for tick, glyph in enumerate(body):
        wheel = (tick * step) % N
        mask = profile[glyph]
        carry = ((mask >> wheel) | (mask << (N - wheel))) & MASK
        for i, plane in enumerate(planes):
            if not carry:
                break
            planes[i] = carry ^ plane
            carry &= plane
        if carry:
            planes.append(carry)
    return [len(body) - sum(((plane >> offset) & 1) << i for i, plane in enumerate(planes))
            for offset in OFFSETS]


def forward_costs(body, emissions, step):
    outside = []
    for offset in OFFSETS:
        wheel, count = offset, 0
        for glyph in body:
            count += glyph not in emissions[wheel]
            wheel += step
            if wheel >= N:
                wheel -= N
        outside.append(count)
    return outside


def all_costs(body, masks, forward):
    costs_by_profile = []
    for profile, emissions in zip(masks, forward):
        costs = []
        for step in STEPS:
            counts = bit_parallel_costs(body, profile, step)
            assert counts == forward_costs(body, emissions, step)
            costs.append(counts)
        costs_by_profile.append(costs)
    return costs_by_profile


def longest_legal_run(body, profile, emissions, step):
    mask_flags = [bool(profile[glyph] & (1 << ((step * t) % N))) for t, glyph in enumerate(body)]
    forward_flags = [glyph in emissions[(step * t) % N] for t, glyph in enumerate(body)]
    assert mask_flags == forward_flags
    return max((sum(1 for _ in run) for ok, run in groupby(mask_flags) if ok), default=0)


def qualify(charts, masks, forward):
    rng = random.Random(20261503170)
    result = []
    for step in (1, -1):
        for profile_index, palette in enumerate(PALETTES):
            ordered = [i for i, letter in enumerate(trial.ALPHABET) if letter in palette]
            text = (ordered * 8)[:127]
            pins = [rng.randrange(2) for _ in text]
            positions = tuple(range(6)) + tuple(range(len(text) - 6, len(text)))
            outsider = [i for i, letter in enumerate(trial.ALPHABET) if letter not in palette]
            mutated = text.copy()
            for pos, value in zip(positions, outsider):
                mutated[pos] = value
            assert sum(rank in outsider for rank in mutated) == 12
            observations = []
            for message in (text, mutated):
                body = [charts[pin][(rank + step * t) % N] for t, (pin, rank) in enumerate(zip(pins, message))]
                counts = bit_parallel_costs(body, masks[profile_index], step % N)
                assert counts == forward_costs(body, forward[profile_index], step % N)
                observations.append(counts[0])
            assert observations[0] == 0 and 0 <= observations[1] <= 12
            result.append({'step': step, 'profile_width': len(palette), 'length': len(text),
                           'outside_on_clean_and_12_edit_plants': observations})
    return result


def main():
    started = time.perf_counter()
    membership = [{i for i, letter in enumerate(trial.ALPHABET) if letter in p} for p in PALETTES]
    assert tuple(map(len, membership)) == WIDTHS
    glyphs = tuple(range(N))
    charts = trial.chart_pair(glyphs)
    assert charts == replay.chart_pair(glyphs)
    masks, forward = inverse_masks(charts, membership), forward_lookup(charts, membership)
    controls = qualify(charts, masks, forward)

    raw = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    assert raw == trial.read_csv()
    assert tuple(sorted({g for body in raw.values() for g in body[1:]})) == glyphs
    fixed_costs = [[0] * len(PALETTES) for _ in range(2)]
    relaxed_costs = [[0] * len(STEPS) for _ in PALETTES]
    by_body = {}
    for name, stream in raw.items():
        body = stream[1:]
        costs = all_costs(body, masks, forward)
        fixed = [[profile[j][0] for profile in costs] for j in (0, len(STEPS) - 1)]
        longest = [[longest_legal_run(body, mask, emissions, step) for mask, emissions in zip(masks, forward)]
                   for step in (1, -1)]
        for i, counts in enumerate(fixed):
            for p, count in enumerate(counts):
                fixed_costs[i][p] += count
        for p, profile in enumerate(costs):
            for j, phase_counts in enumerate(profile):
                relaxed_costs[p][j] += min(phase_counts)
        by_body[name] = {'fixed_counts_by_step': fixed, 'longest_by_step': longest}
    minima = list(map(min, relaxed_costs))
    receipt = {
        'command': 'python3 -B scripts/work/W170/profile.py',
        'profiles': [''.join(c for c in trial.ALPHABET if c in p) for p in PALETTES],
        'plant_seed': 20261503170, 'plants': controls, 'fixed_steps': [1, -1],
        'forced_outside_fixed_steps': fixed_costs, 'by_body': by_body,
        'all_nonzero_steps': list(STEPS), 'all_offsets': list(OFFSETS),
        'sum_of_body_minima_by_profile_and_step': relaxed_costs,
        'minima_over_steps_and_independent_offsets': minima,
        'shared_chart_slots': sum(a == b for a, b in zip(*charts)),
        'elapsed_seconds': time.perf_counter() - started,
    }
    trial.write(trial.RESULT / 'profile.json', receipt)
    print({key: receipt[key] for key in ('forced_outside_fixed_steps', 'minima_over_steps_and_independent_offsets',
                                        'shared_chart_slots', 'elapsed_seconds')})


if __name__ == '__main__':
    main()
