"""Freeze a synthetic calibration, then permit a single pinned Noita body count."""

from collections import Counter
from hashlib import sha1, sha256
import json
from math import comb, factorial, log2
from pathlib import Path
from shutil import disk_usage
from statistics import median
from sys import argv, version_info
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from mk1961_checker import LIMIT, VARIANT, partition, reference, witnesses
from nc1957_run import EYE, FRAME, ROOT, WINDOWS, digest, file_hash, frame, git, on_origin
from nc1957_run import parse, read, utc, write

OUT = ROOT / 'results/markedcards_1961_20261128'
FILES = tuple(f'scripts/mk1961_{name}.py' for name in ('run', 'practice', 'checker'))
TR1960 = 'results/trailer_1960_20261128/'
PACKET_PIN = TR1960 + 'EYE_FREEZE.json'
PINNED = (*FILES, FRAME, WINDOWS, PACKET_PIN, TR1960 + 'SHORTLIST.md',
          *(f'scripts/{name}.py' for name in ('nc1957_run', 'nc1957_model', 'nc1957_decks',
            'nc1957_geometry', 'cz1759_model', 'ra1941_model', 'el1774_model',
            'nj1775_model', 'fm1577_common')))
START = read(OUT / 'START.json')
STUDY = ('STAGE0_START', 'RULE', 'PILOT_START', 'STAGE0', 'STAGE1_START', 'STAGE1',
         'STAGE2_START', 'EYE_ACCESS', 'STAGE2', 'STAGE3_START', 'STAGE3')
ARMS = ('marked16', 'Separator16', 'W4', 'sites16')
PILOT_N = 50
GATE_N = 20
MIN_PLANTS = 19
MIN_CONTROL = 18
EXTRA_N = 200


def rel(name):
    return str((OUT / name).relative_to(ROOT))


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - START['start_awake']


def prior_cpu():
    groups = (('STAGE0_START', 'RULE'), ('PILOT_START', 'STAGE0'), ('STAGE1_START', 'STAGE1'),
              ('STAGE2_START', 'EYE_ACCESS', 'STAGE2'), ('STAGE3_START', 'STAGE3'))
    return sum(max((read(OUT / (name + '.json'))['cpu_seconds'] for name in group
                    if (OUT / (name + '.json')).exists()), default=0.0) for group in groups)


CPU_BEFORE = prior_cpu()


def tick():
    if elapsed() >= START['hard_awake_seconds']:
        raise TimeoutError('7,200 awake second cap')
    if CPU_BEFORE + process_time() >= START['study_cpu_cap_seconds']:
        raise TimeoutError('1,500 aggregate research CPU second cap')


def checkpoint(name, **items):
    receipt = dict(utc=utc(), awake_seconds=round(elapsed(), 3), cpu_seconds=round(process_time(), 6),
                   **items)
    write(OUT / (name + '.json'), receipt)
    print(name, receipt.get('status'), receipt['awake_seconds'], receipt['cpu_seconds'], flush=True)
    return receipt


def begin(name, **items):
    tick()
    free = disk_usage(ROOT).free
    assert free >= 6 * 2**30
    checkpoint(name, status='START', free_bytes=free, **items)


def seed(label):
    return int.from_bytes(sha256(f'MK1961-v1/{label}'.encode()).digest()[:8], 'big')


def prepare():
    from ortools import __version__ as ortools_version

    begin('STAGE0_START', raw_eye_reads=0)
    prior = read(ROOT / PACKET_PIN)['input']
    assert prior['path'] == EYE
    assert git('rev-parse', f"{prior['prior_commit']}:{EYE}") == prior['frozen_blob']
    f = frame()
    checkpoint('RULE', status='FROZEN_BEFORE_SYNTHETIC_PILOT', variant=VARIANT,
               raw_eye_reads=0, sources={path: file_hash(path) for path in PINNED}, eye=prior,
               geometry=dict(lengths=f.lengths, forks=f.forks, windows=f.windows),
               framing='Strip CSV index zero in each body; clock zero is CSV index one. Keep every '
                       'subsequent cell, including the terminal glyph. One common clock, no restart.',
               count='For all ordered different bodies and all feasible t, count each glyph identity '
                     'once if it appears in the first at t and the second at t+1. Retain all witnesses.',
               decision='At most 16 is exploratory consistency. Above 16 exactly excludes the fixed '
                        '16-identity law and bounds any fixed marked set from below. No Eye key fit.',
               bins='Both endpoints in window union; one endpoint in window union; otherwise at either '
                    'endpoint of the pair-specific first differing clock; otherwise elsewhere. '
                    'Also retain window count and fork boolean per witness.',
               law='Read, shift slots by -1, omit emitted glyph from the marked identities ordered in '
                   'post-advance slot order from zero. Rotate the even and odd sublists right by 1 and 3.',
               control_laws={
                   'Separator16':'persistent 16-slot derangement on space; ordinary advance',
                   'W4':'one persistent ordinary two-swap row and a distinct space derangement of width four',
                   'sites16':'persistent 16-slot space row with ordered even/odd rotations by 1/3'},
               control_omission='Omit the fixed post-advance position of the emitted space card.',
               matching='Replay the 1957 synthetic profile seeds 19570025/19570045, with the published '
                        'window starts and widths. Freeze the same synthetic local equality signatures '
                        'across every arm and draw. Preserve exact forks and no doubles. One common '
                        'space at clock one and independent 20% spaces only after each body’s last '
                        'protected clock. W4 ordinary orbit is conjugate to advance to preserve patterns. '
                        'Control samples are geometry-conditioned, with a shared logical reader bank.',
               pilot_n_per_control=PILOT_N, pilot_pass='Every control median strictly above 16',
               gate_n_per_arm=GATE_N, gate_min_plants=MIN_PLANTS, gate_min_each_control=MIN_CONTROL,
               extra_marked_roundtrips=EXTRA_N, count_limit=LIMIT,
               tail='Per control arm, inclusive lower and upper tails in fresh Stage 1 draws, '
                    'add one to numerator and denominator. Pilot distributions are separate.',
               seeds=dict(pilot={arm: [seed(f'pilot/{arm}/{i}') for i in range(PILOT_N)] for arm in ARMS[1:]},
                          gate={arm: [seed(f'gate/{arm}/{i}') for i in range(GATE_N)] for arm in ARMS},
                          extra=seed('extra'), checker=seed('checker')),
               runtime=dict(python=list(version_info[:3]), ortools=ortools_version, workers=1))


def verified(*names):
    tick()
    frozen = read(OUT / 'RULE.json')
    assert all(file_hash(path) == pin for path, pin in frozen['sources'].items())
    origin = on_origin(rel('START.json'), rel('RULE.json'), *FILES, *(rel(name) for name in names))
    return frozen, origin


def summary(rows):
    counts = [r['distinct'] for r in rows]
    return dict(n=len(counts), range=[min(counts), max(counts)], median=median(counts),
                consistent=sum(n <= LIMIT for n in counts), excluded=sum(n > LIMIT for n in counts),
                histogram=dict(Counter(counts)))


def synthetic(which, frozen, f, template):
    from mk1961_practice import panel

    result = {}
    for arm, seeds in frozen['seeds'][which].items():
        result[arm] = []
        for i, case_seed in enumerate(seeds):
            tick()
            bodies, key, meta = panel(arm, f, template, case_seed, replay=(which == 'gate'))
            matches = witnesses(bodies)
            assert matches == reference(bodies)
            glyphs = {m[0] for m in matches}
            if key.marked:
                assert glyphs <= key.marked
            result[arm].append(dict(case=i + 1, distinct=len(glyphs), witness_pairs=len(matches),
                                    sheet_sha256=digest(bodies), **meta))
        print(which, arm, summary(result[arm]), flush=True)
    return result


def template_for(f):
    path = OUT / 'generated/template.json'
    if path.exists():
        text, readers, signatures = read(path)
        return text, readers, list(map(tuple, signatures))
    from mk1961_practice import build_template

    result = build_template(f, tick)
    write(path, result)
    return result


def pilot():
    frozen, origin = verified()
    begin('PILOT_START', origin=origin, raw_eye_reads=0)
    f = frame()
    template = template_for(f)
    rows = synthetic('pilot', frozen, f, template)
    summaries = {arm: summary(draws) for arm, draws in rows.items()}
    checkpoint('STAGE0', status='PASS' if all(x['median'] > LIMIT for x in summaries.values()) else 'FAIL',
               raw_eye_reads=0, n_per_control=PILOT_N, summaries=summaries, cases=rows,
               synthetic_template_sha256=digest(template), local_equality_signatures=template[2])


def gate():
    from random import Random
    from mk1961_practice import extra_roundtrips

    frozen, origin = verified('STAGE0.json')
    calibration = read(OUT / 'STAGE0.json')
    assert calibration['status'] == 'PASS'
    begin('STAGE1_START', origin=origin, raw_eye_reads=0)
    f = frame()
    template = template_for(f)
    assert digest(template) == calibration['synthetic_template_sha256']
    rng = Random(frozen['seeds']['checker'])
    for _ in range(200):
        sample = [[rng.randrange(4) for _ in range(rng.randrange(2, 8))] for _ in range(rng.randrange(2, 6))]
        assert witnesses(sample) == reference(sample)
    assert witnesses([[1, 1]]) == []
    assert witnesses([[1, 2], [2, 1]]) == [(1, 0, 0, 1, 1), (2, 1, 0, 0, 1)]
    extra = extra_roundtrips(f, frozen['seeds']['extra'], EXTRA_N, tick)
    rows = synthetic('gate', frozen, f, template)
    summaries = {arm: summary(draws) for arm, draws in rows.items()}
    passed = summaries[ARMS[0]]['consistent'] >= MIN_PLANTS and all(
        summaries[arm]['excluded'] >= MIN_CONTROL for arm in ARMS[1:])
    checkpoint('STAGE1', status='PASS' if passed else 'FAIL', raw_eye_reads=0, n_per_arm=GATE_N,
               summaries=summaries, cases=rows, extra_roundtrips=extra, counter_toy_cases=202,
               panel_roundtrips={arm: GATE_N * len(f.lengths) for arm in ARMS},
               rule_sha256=file_hash(rel('RULE.json')), pilot_sha256=file_hash(rel('STAGE0.json')))


def eye():
    frozen, origin = verified('STAGE0.json', 'STAGE1.json')
    passed = read(OUT / 'STAGE1.json')
    assert passed['status'] == 'PASS'
    assert passed['rule_sha256'] == file_hash(rel('RULE.json'))
    assert passed['pilot_sha256'] == file_hash(rel('STAGE0.json'))
    assert not (OUT / 'EYE_ACCESS.json').exists()
    begin('STAGE2_START', origin=origin, raw_eye_reads=0)
    f = frame()
    checkpoint('EYE_ACCESS', status='SINGLE_FROZEN_READ', origin=origin, input=frozen['eye'])
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == frozen['eye']['frozen_blob']
    bodies = parse(payload, f)
    matches = witnesses(bodies)
    rows, groups = partition(matches, f.windows, f.forks)
    labels = sorted({match[0] for match in matches})
    count = len(labels)
    tails = {}
    for arm in ARMS[1:]:
        values = [row['distinct'] for row in passed['cases'][arm]]
        lower, upper = sum(n <= count for n in values), sum(n >= count for n in values)
        tails[arm] = dict(n=len(values), inclusive_lower_draws=lower, inclusive_upper_draws=upper,
                          add_one_lower=(lower + 1) / (len(values) + 1),
                          add_one_upper=(upper + 1) / (len(values) + 1))
    checkpoint('STAGE2', status='EXACT_EXCLUSION' if count > LIMIT else 'CONSISTENT',
               variant=VARIANT, raw_eye_reads=1, frozen_origin=origin, strings_decoded=0, tier='EXPLORATORY',
               distinct=count, glyph_labels=labels, witness_pairs=len(matches), regions=groups,
               witnesses_at_pair_fork=sum(r['at_pair_fork'] for r in rows), witnesses=rows, stage1_tails=tails)


def handoff():
    begin('STAGE3_START')
    path = OUT / 'STAGE2.json'
    if path.exists():
        observed = read(path)
        count = observed['distinct']
        if count > LIMIT:
            details = dict(status='EXCLUDED', marked_lower_bound=count,
                           also_excluded=[width for width in (24, 32) if width < count],
                           solver=f'Disable fixed-identity space widths below {count} under these readers.')
        else:
            reader_choices = 83 * comb(55, 26) // 27 * factorial(27)
            bits = log2(factorial(83) * reader_choices * comb(83 - count, 16 - count))
            details = dict(status='CONSISTENT', observed_required_marked_set=observed['glyph_labels'],
                           unobserved_marks=16-count, remaining_key_bits=bits,
                           saved_vs_652=652-bits,
                           solver='Require every witnessed glyph to be marked; allow unwitnessed marks '
                                  'to fill the remainder up to 16, if any.')
    else:
        details = dict(status='GATED', solver='No new constraint; the frozen gate kept the Eye packet closed.')
    checkpoint('STAGE3', study_cpu_seconds=round(CPU_BEFORE + process_time(), 4), **details)


if __name__ == '__main__':
    {'prepare': prepare, 'pilot': pilot, 'gate': gate, 'eye': eye, 'handoff': handoff}[argv[1]]()
