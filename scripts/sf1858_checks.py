"""Exact toy comparisons and the fixed full-size oracle panel."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
from random import Random
from time import process_time

import pysat

from ft1578_runtime import ROOT, awake, pin, read, utc, write
from sf1858_reader import EAGER_HOPS, TOUCH_HOPS, full_menus, open_reader, solve_layout
from sf1858_run import (BRIDGE, CASES, FAULT_SEED, OUT, SHUFFLE_SEED, TOY_SEED, VERSION,
                       WORK, archive, begin, checkpoint, layout, one_site_faults, separated)
from sw1853_checks import direct_reads, direct_rows, shuffle, toy_input
from sw1853_reader import certify, complete, discrepancies
from wr1784_rule import bans, row_legal

TRUE_CPU = 900
FAULT_CPU = 120
BEST_CPU = 900
SHUFFLE_CPU = 120


def fixed_reader_keys(packet, sites):
    """Exhaust the pinned 5abe84da8 row law using independent literal deck replay."""
    n = packet['n']
    names = dict(packet['names'])
    vacant = [i for i in range(n) if i not in names]
    glyphs = sorted(set(range(n)) - set(names.values()))
    resets = []
    for rest in permutations(glyphs):
        filled = names | dict(zip(vacant, rest, strict=True))
        resets.append(tuple(filled[i] for i in range(n)))
    forbidden = bans(packet['crib'], packet['ciphertext'], packet['a'])
    return {(tuple(sites), reset, row) for row in direct_rows(n)
            if row_legal(row, 1, sites, n, forbidden[1])
            for reset in resets if direct_reads(packet, sites, reset, row)}


def enumerated_keys(packet, sites, end):
    seen, refinements, core = set(), 0, None
    cpu_end = process_time() + 45
    with open_reader(packet, full_menus(packet, None), end, cpu_end, BRIDGE) as reader:
        while True:
            result = reader.run(sites, cpu_end)
            if result['status'] == 'UNSAT_PENDING_REPLAY':
                # Only a zero-key search can report a core before enumeration blocks.
                if not seen:
                    assert reader.check_core(result, cpu_end)
                    core = result['core']
                break
            assert result['status'] == 'LEGAL_KEY', result
            key = result['key']
            semantic = tuple(key['sites']), tuple(key['q']), tuple(key['T'][1])
            assert semantic not in seen
            seen.add(semantic)
            refinements += result.get('refinements', 0)
            reader.formula.add(*(-lit for lit in reader.paths.witness_pins(key)))
    return seen, refinements, core


def toys():
    end = begin('STAGE1')
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    rng = Random(TOY_SEED)
    cases, digest = [], sha256()
    for n in (7, 9, 11, 13):
        layouts = [(a, b) for a in range(n) for b in range(n) if separated([a, b], n)]
        for trial, sites in enumerate(rng.sample(layouts, 12)):
            assert awake() < end
            packet = toy_input(n, rng, trial, sites)
            if trial % 4 == 3:
                sites = rng.choice([bank for bank in layouts if bank[0] == sites[0] and bank != sites])
            expected = fixed_reader_keys(packet, sites)
            actual, refinements, core = enumerated_keys(packet, sites, end)
            assert actual == expected, (n, trial, len(actual), len(expected))
            digest.update(repr(sorted(actual)).encode())
            cases.append(dict(n=n, trial=trial, keys=len(actual), refinements=refinements, core=core))
    counts = Counter(bool(case['keys']) for case in cases)
    assert len(cases) >= 30 and counts[True] and counts[False]
    checkpoint('STAGE1_TOYS', status='PASS', cases=cases, feasible=counts[True], keyless=counts[False],
               keys=sum(case['keys'] for case in cases), cores_replayed=counts[False],
               oracle='5abe84da8 row_legal and adjacent bans, with direct exhaustive physical replay',
               sha256=digest.hexdigest())
    write(OUT / 'STAGE1_SETTINGS.json', dict(
        version=VERSION, pysat=pysat.__version__, toy_seed=TOY_SEED, fault_seed=FAULT_SEED,
        shuffle_seed=SHUFFLE_SEED, eager_hops=EAGER_HOPS, touch_hops=TOUCH_HOPS,
        try_layouts='Independent stock CaDiCaL instances. All non-anchor sites pinned by assumptions.',
        fault_draw='Sample 10 distinct used non-anchor letters without replacement per deck. '
                   'Uniformly choose one cyclic-spacing-legal non-planted site per letter.',
        budgets=dict(true=TRUE_CPU, fault=FAULT_CPU, best=BEST_CPU, shuffle=SHUFFLE_CPU),
        gate=dict(true='2/2 legal within budget', fault='16/20 within budget, rechecked core size at most 8 '
                  'and contains the wrong letter', shuffle='proved keyless'),
        code=[pin(ROOT / 'scripts' / name) for name in ('sf1858_run.py', 'sf1858_reader.py', 'sf1858_checks.py',
               'sw1853_reader.py', 'fs1808_paths.py', 'fs1811_repair.py', 'cw1656_worker.py',
               'sp1788_paths.py', 'sc1409_replay_sat.py', 'sc1409_sat.py', 'wt1694_solver.py')]))


def stage1(label):
    assert label in CASES
    assert read(OUT / 'STAGE1_TOYS.json')['status'] == 'PASS'
    end = begin(f'STAGE1_{label}')
    packet, key, guesses, anchor = archive(label)
    truth = layout(key['sites'], anchor, packet['n'])
    faults = one_site_faults(packet, truth, anchor, label)
    receipt = OUT / f'STAGE1_{label}.json'
    result = read(receipt) or dict(case=label, probes={})
    probes = [('true', truth, TRUE_CPU, {}), *
              [(f'wrong-{i + 1:02}', x['layout'], FAULT_CPU, dict(letter=x['letter'], wrong_site=x['site']))
               for i, x in enumerate(faults)],
              ('best', guesses[0]['sites'], BEST_CPU, dict(proposal_rank=1))]
    if label == 'pilot-en':
        probes.append(('shuffle', truth, SHUFFLE_CPU, dict(shuffle_seed=SHUFFLE_SEED)))
    for tag, bank, budget, marks in probes:
        if tag in result['probes']:
            continue
        assert awake() < end
        print(f'{utc()} {label} {tag} started', flush=True)
        supplied = shuffle(packet, SHUFFLE_SEED) if tag == 'shuffle' else packet
        verdict = solve_layout(supplied, bank, anchor, end, budget, BRIDGE)
        if 'key' in verdict:
            found = verdict.pop('key')
            witness_path = WORK / f'sf1858_{label}_{tag}_key.json'
            write(witness_path, found)
            verdict['witness'] = pin(witness_path)
            verdict['replay'] = certify(supplied, found)
        if 'core' in verdict:
            core = verdict['core']
            verdict['core_size'] = len(core)
            if 'letter' in marks:
                verdict['core_has_wrong_letter'] = [marks['letter'], marks['wrong_site']] in core
                assert verdict['core_has_wrong_letter'], (label, marks, core)
        result['probes'][tag] = dict(**marks, **verdict, budget_cpu_seconds=budget)
        result['status'] = 'CHECKPOINT'
        result['utc'] = utc()
        write(receipt, result)
        print(f"{utc()} {label} {tag} {verdict['status']} {verdict['cpu_seconds']:.3f} CPU seconds",
              flush=True)
    checkpoint(f'STAGE1_{label}', **(result | dict(status='COMPLETE')))


def grade1():
    cases = {label: read(OUT / f'STAGE1_{label}.json') for label in CASES}
    assert all(case['status'] == 'COMPLETE' for case in cases.values())
    true = {label: row['probes']['true'] for label, row in cases.items()}
    best = {label: row['probes']['best'] for label, row in cases.items()}
    faults = [probe for row in cases.values() for tag, probe in row['probes'].items() if tag.startswith('wrong-')]
    found = sum(probe['status'] == 'LEGAL_KEY' and probe['cpu_seconds'] <= TRUE_CPU for probe in true.values())
    refuted = [probe for probe in faults if probe['status'] == 'UNSAT' and probe['cpu_seconds'] <= FAULT_CPU]
    small = [probe for probe in refuted if probe['core_has_wrong_letter'] and probe['core_size'] <= 8]
    null = cases['pilot-en']['probes']['shuffle']
    shuffle_ok = null['status'] in ('PROVED_KEYLESS_AT_RESET', 'UNSAT') and not null.get('core')
    passed = found == 2 and len(small) >= 16 and shuffle_ok
    checkpoint('STAGE1', status='PASS' if passed else 'POWER_STOP', true_keys=found, faults=len(faults),
               refuted_in_budget=len(refuted), qualified_refutations=len(small),
               fault_core_sizes=sorted(probe['core_size'] for probe in faults if probe['status'] == 'UNSAT'),
               fault_statuses=dict(Counter(probe['status'] for probe in faults)), true=true, best=best,
               shuffle=null, shuffle_proved_keyless=shuffle_ok)
    if not passed:
        for stage in ('STAGE2', 'STAGE3'):
            checkpoint(stage, status='GATED', reader_cpu_seconds=0, decks_run=0,
                       reason='Stage 1 power bar did not pass.')
