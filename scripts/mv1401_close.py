"""Verify the MOVE83 evidence and pin its ignored outputs."""
import hashlib
import json

from mv1401_check import NAMES, SPARSE, input_copy, input_from_seal, pin, verify
from mv1401_launch import HARD, OUT, START, WORK, awake, checkpoint
from nm1399_run import load


def handoff(stage2, build):
    if stage2['qualified_for_partial']:
        return
    # The English frontier grew deeper between caps without discarding
    # queued branches. Use the measured late rate only to size a replay.
    rows = stage2['outcomes']['en']
    if len(rows) != 2:
        return
    short, long = rows
    if (short['status'] != 'CAPPED' or long['status'] != 'CAPPED' or long['beam_pruned']
            or long['maximum_depth'] <= short['maximum_depth']):
        return
    cap = 48 * 3600
    late_rate = (long['nodes']-short['nodes']) / (long['seconds']-short['seconds'])
    assert late_rate > 0
    seal = load(OUT / ('SEAL_' + long['tag'] + '.json'))
    source = WORK / 'inputs' / (long['tag'] + '.txt')
    verify(source, seal['files'][0])
    long_input = input_copy(source, 'en100_9moves_48h', cap)
    packet = pin(long_input)
    binary = build['binary']
    expected = round(late_rate*cap)
    checkpoint('HANDOFF', case=long['tag'], input=packet, source=seal['files'][0], binary=binary,
               seconds=cap, workers=1, late_nodes_per_second=late_rate, expected_nodes=expected,
               observed_depths=[short['maximum_depth'], long['maximum_depth']],
               observed_pruned=long['beam_pruned'], launched=False)
    (OUT/'HANDOFF.md').write_text(
        '# Frozen 48-hour English practice replay\n\n'
        f'The English rung reached depth {long["maximum_depth"]} after reaching '
        f'{short["maximum_depth"]} at 600 seconds. The longer run discarded zero queued branches. '
        f'Its last 1,200 seconds averaged {late_rate:.2f} nodes/s, which budgets about '
        f'{expected:,} nodes in 48 hours at the observed rate. This estimates search capacity.\n\n'
        'Use the 83-card L1249 English DECK83 full-text packet with all 83 names, all supplied '
        'readers and the nine highest-frequency planted moves. Start at the root with the same '
        'frequency order, tables, seed, frontier cap and stopping rules. The header cap is the '
        'only change from the sealed 1,800-second packet.\n\n'
        f'- Input `{packet["path"]}` (SHA-256 `{packet["sha256"]}`).\n'
        f'- Binary `{binary["path"]}` (SHA-256 `{binary["sha256"]}`).\n'
        '- Score-table and synthetic-answer hashes are in [FREEZE.json](FREEZE.json). Use '
        'one timed and reaped child, keep outputs in the owning clone, and independently '
        'check the move law, exact all-nine re-encryption and character grade for any certificate.\n\n'
        'The handoff has not been launched.\n'
    )


def close():
    stages = {f'STAGE{i}': load(OUT/f'STAGE{i}.json') for i in range(4)}
    assert stages['STAGE0']['status'] == 'PASS'
    assert stages['STAGE1']['status'] in ('PASS', 'EXACT_BELOW_10X')
    assert stages['STAGE2']['control']['independent_certificates'] == 0
    retry_checks = {}
    for lang, rows in stages['STAGE2']['outcomes'].items():
        if not rows or rows[-1]['cap_seconds'] != 1800:
            continue
        short, long = rows[-2:]
        assert short['names'] == long['names'] and short['moves'] == long['moves']
        tag = lambda row: WORK / 'outputs' / (row['tag'] + '.json.expansions.jsonl')
        digest = hashlib.sha256()
        count = 0
        with tag(short).open('rb') as earlier, tag(long).open('rb') as later:
            for count, first in enumerate(earlier, 1):
                assert first == later.readline(), (lang, count)
                digest.update(first)
        retry_checks[lang] = dict(records=count, prefix_sha256=digest.hexdigest(),
                                  added_nodes=long['nodes']-short['nodes'],
                                  added_maximum_depth=long['maximum_depth']-short['maximum_depth'])
    checkpoint('RETRY_REPLAY', status='PASS', languages=retry_checks)
    build = load(OUT/'BUILD.json')
    frozen = load(OUT/'FREEZE.json')
    sealed = [load(path) for path in sorted(OUT.glob('SEAL_*.json'))]
    archives = (NAMES/'SEAL_en_all_600.json', SPARSE/'SEAL_replay29.json')
    archived = [pin(input_from_seal(receipt, '.expansions.jsonl')) for receipt in archives]
    inputs = [*build['source'], build['binary'], *frozen['tables'].values(),
              *frozen['packets'].values(), frozen['control'], frozen['selection_rule'], *archived]
    for seal in sealed:
        inputs.extend(seal['files'])
    # Some sealed stage-1 inputs recur in later stages. Verify each pin once.
    unique = {(item['path'], item['sha256']): item for item in inputs}
    for item in unique.values():
        verify(item['path'], item)

    handoff(stages['STAGE2'], build)
    bulk_paths = [path for path in WORK.iterdir() if path.is_file() and path.name != '.gitignore']
    for directory in ('inputs', 'outputs', 'v1_archive'):
        folder = WORK / directory
        if folder.exists():
            bulk_paths.extend(path for path in folder.rglob('*') if path.is_file())
    bulk = [pin(path) for path in sorted(bulk_paths)]
    checkpoint('BULK_MANIFEST', files=bulk, total_bytes=sum(item['bytes'] for item in bulk),
               replay='See REPRODUCE.md. Root counts and branch prefixes are exact, rates vary by load.')

    clock = [json.loads(line) for line in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    starts = {row['pid']: row for row in clock if row['event'] == 'child_start'}
    ends = {row['pid']: row for row in clock if row['event'] == 'child_reaped'}
    assert starts.keys() == ends.keys()
    stage_elapsed = {
        'STAGE0': stages['STAGE0']['awake_seconds'],
        'STAGE1': stages['STAGE1']['awake_seconds'] -
                  next(row['awake_seconds'] for row in clock if row['event'] == 'stage1_start'),
        'STAGE2': stages['STAGE2']['awake_seconds'] - load(OUT/'STAGE2_START.json')['awake_seconds'],
    }
    assert all(stage_elapsed[f'STAGE{i}'] <= cap for i, cap in enumerate((1200,4500,5400)))
    assert awake()-START < HARD
    checkpoint('CLOSE', status='PASS', measured_awake_limit=HARD,
               children_reaped=len(ends), verified_pins=len(unique),
               child_disk_min_bytes=min(row['disk_free_bytes'] for row in starts.values()),
               stage_elapsed=stage_elapsed,
               stage_checkpoints={stage: record['awake_seconds'] for stage, record in stages.items()},
               eye_access=False, owner_gate_credit=False)
    print(f'{len(unique)} pins verified; {len(ends)} native children reaped.')


if __name__ == '__main__':
    close()
