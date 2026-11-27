"""Verify the archived 600-letter Noita practice packets and replay controls."""

from collections import Counter
from pathlib import Path
from shutil import copy2

from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from jr1880_joint import native_root, toy
from jr1880_stages import positive
from rc1879_moves import key_grade
from rc1879_run import choose
from se1731_panel import confirm_pushed

OUT = ROOT / 'results/jointlong_1889_20261127'
WORK = OUT / 'generated'
INPUTS = WORK / 'inputs'
ASSETS = INPUTS / 'assets'
ARCHIVE = ROOT / 'results/menul_1870_20261126'
PRIOR = ROOT / 'results/jointrel_1880_20261126'
LANE1 = ROOT.with_name('NoitaEyePuzzle')
DECKS = ('en0', 'en1', 'shuffle')
READER = '5abe84da8baecad047673c88c349cb37cb382535'


def stage_inputs(check):
    previous = read(PRIOR / 'jr1880_stage0.json')
    release = read(PRIOR / 'jr1880_freeze2.json')
    assert previous['status'] == 'PASS' and release['pilot_decision'] == 'COST_STOP'
    assert confirm_pushed(ROOT / previous['reader_freeze']['path']) == READER == release['reader']
    for spec in [*previous['intake_pins'], previous['reader_freeze'], *release['dependencies']]:
        verify(spec, LANE1 / spec['path'] if '/generated/' in spec['path'] else None)

    def copy(spec):
        check()
        source = LANE1 / spec['path']
        assert source.is_relative_to(LANE1 / ARCHIVE.relative_to(ROOT) / 'generated')
        dest = INPUTS / source.parent.name / source.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        verify(spec, source)
        copy2(source, dest)
        return verify(spec, dest)

    input_pin = next(spec for spec in previous['intake_pins']
                     if spec['path'].endswith('/ml1870-pilot_600-starts.json'))
    starts_pin = copy(input_pin)
    archive_starts = read(ROOT / starts_pin['path'])
    source = read(ARCHIVE / 'PILOT_INPUTS_600.json')
    prepared = read(ARCHIVE / 'PILOT_600_PREPARED.json')['inputs']
    freeze = read(ARCHIVE / 'FREEZE.json')
    assert freeze['reader'] == READER and source['supplied'] == 600
    starts = {}
    for tag in ('en0', 'en1'):
        initial = archive_starts[f'l1249-pilot-600-{tag}']
        chosen = choose(initial.values())
        ordered = [initial[str(i)] for i in freeze['starting_schedule']]
        assert [item['proposal'] for item in ordered] == release['cases'][tag]['lists']
        assert chosen['proposal'] == release['cases'][tag]['winner']
        lists = [dict(index=item['index'], proposal=copy(item['proposal']), soft=copy(item['soft']))
                 for item in ordered]
        starts[tag] = dict(lists=lists, winner=next(item for item in lists if item['index'] == chosen['index']))
    assert release['cases']['shuffle']['lists'] == release['cases']['en0']['lists']
    assert release['cases']['shuffle']['winner'] == release['cases']['en0']['winner']
    cases = {}
    for tag in DECKS:
        original = source['cases'][tag]
        archived = release['cases'][tag]
        assert original['packet'] == prepared[tag]['packet'] == archived['packet']
        assert prepared[tag]['domains'] == archived['root']
        cases[tag] = dict(packet=copy(archived['packet']), root=copy(archived['root']),
                          prefix=copy(prepared[tag]['prefix']),
                          **starts['en0' if tag == 'shuffle' else tag])
        if original['answer']:
            cases[tag]['answer'] = copy(original['answer'])
    assets = [copy(spec) for spec in freeze['assets']]
    manifest = dict(cases=cases, assets=assets, starts=starts_pin,
                    archives=[pin(PRIOR / f'jr1880_{name}.json') for name in ('stage0', 'freeze2', 'controls', 'pilot')],
                    source_commitments=previous['intake_pins'], reader_freeze=previous['reader_freeze'])
    write(OUT / 'jl1889_inputs.json', manifest)
    return manifest


def load_case(manifest, tag, grade=False):
    spec = manifest['cases'][tag]
    return dict(packet=read(ROOT / spec['packet']['path']), root=read(ROOT / spec['root']['path']),
                selection=spec['winner'], paths=[ROOT / row['proposal']['path'] for row in spec['lists']],
                key=read(ROOT / spec['answer']['path']) if grade and 'answer' in spec else None,
                item={'packet': spec['packet'], 'domains': spec['root']})


def control_fields(row):
    """The same proof and search counts should replay regardless of timing."""
    if isinstance(row, dict):
        return {str(k): control_fields(v) for k, v in row.items()
                if k not in ('cpu_seconds', 'awake_seconds')}
    if isinstance(row, (list, tuple)):
        return [control_fields(x) for x in row]
    return row


def run_checks(manifest, check):
    free_disk()
    previous = read(PRIOR / 'jr1880_stage0.json')
    en0, en1, shuffle = (load_case(manifest, tag, grade=(tag == 'en0')) for tag in DECKS)
    key = en0['key']
    replay = key_grade(en0['packet'], key, key)
    assert replay['status'] == 'exact key' and replay['replay'] == previous['round_trip']
    assert en0['root'] == shuffle['root']
    parent, control = en0['packet'], shuffle['packet']
    assert parent['crib'] == control['crib'] and parent['sites'] == control['sites']
    for case in (en0, en1, shuffle):
        packet = case['packet']
        assert packet['n'] == 83 and len(set(packet['sites'])) == 27
        assert len(packet['ciphertext']) == 9 and sum(map(len, packet['ciphertext'])) == 1027
        assert sum(x is not None for line in packet['crib'] for x in line) == 600
    for before, after, crib in zip(parent['ciphertext'], control['ciphertext'], parent['crib'], strict=True):
        count = sum(x is not None for x in crib)
        assert before[:count] == after[:count] and Counter(before) == Counter(after)

    native = native_root(ASSETS / 'sound-root.dylib', WORK / 'jl1889_controls_native')
    archived = read(PRIOR / 'jr1880_controls.json')
    toys, restored = [], []
    for i, expected in enumerate(archived['toys']):
        check()
        actual = toy(18800101 + i, 9 + i % 5, 2 + i % 2, native)
        assert control_fields(actual) == control_fields(expected), i
        toys.append(actual)
    for i, expected in enumerate(archived['positives'][:3]):
        check()
        actual = positive('en0', en0, i, native, check)
        assert actual['restored'] and control_fields(actual) == control_fields(expected), i
        restored.append({k: v for k, v in actual.items() if k != 'visited'} |
                        {'groups_checked': len(actual['visited'])})
    assert len(toys) == 20 and len(restored) == 3
    return dict(replay=replay['replay'], toys=toys, damaged_key_restores=restored,
                matched_shuffle_prefixes=True, proposals=38, score_files=38)
