"""Reproduce the dev branch prefix or reconstruct an evicted cutoff witness."""
import argparse
import hashlib
import json
import subprocess

from lb1394_common import (
    ASSETS, BULK, RECEIPTS, ROOT, awake, free_disk, load, parse_packet, pin,
    render_runtime, rows, setup_environment, verify_pin, write,
)
from lb1394_job import JOB, PLAN, artifact, cutoff_metadata, grade_cutoff


def decoder(packet, output, limit):
    free_disk()
    with output.with_suffix('.log').open('w') as log:
        subprocess.run([ASSETS / 'refill', packet, output], cwd=ROOT, stdout=log,
                       stderr=subprocess.STDOUT, timeout=limit + 25, check=True)


def replay_prefix():
    fair = ROOT / 'results/fairgate_1386_20261117'
    lane1 = ROOT.parent / 'NoitaEyePuzzle'
    checks = load(RECEIPTS / 'STAGE0_PINS.json')['pins']
    for name in ('refill', 'lm_en.bin', 'S_en.bin'):
        item = next(row for row in checks if row['path'].endswith('/' + name))
        verify_pin(item, ASSETS / name)
    pins = load(fair / 'SEAL_OFF_REPLAY_en0.json')['files']
    original, old_log = [
        lane1 / next(row['path'] for row in pins if row['path'].endswith(suffix))
        for suffix in ('OFF_REPLAY_en0.txt', 'OFF_REPLAY_en0.json.expansions.jsonl')]
    for path in (original, old_log):
        verify_pin(next(row for row in pins if lane1 / row['path'] == path), path)
    run = BULK / 'stage0_reproduction'
    run.mkdir()
    packet = run / 'input.txt'
    render_runtime(original, packet, 300, 'en')
    lines = packet.read_text().splitlines()
    lines[-1] = '- 0 frequent'
    packet.write_text('\n'.join(lines)+'\n')
    native = artifact(run, '')
    decoder(packet, native, 300)
    digest = hashlib.sha256()
    count = 0
    with old_log.open('rb') as old, artifact(run, '.expansions.jsonl').open('rb') as new:
        for count, line in enumerate(new, 1):
            if line != old.readline():
                raise ValueError(f'Branch record {count} differs')
            digest.update(line)
    result = load(native)
    if not count or result['status'] != 'CAPPED':
        raise ValueError('Incomplete 300-second branch replay')
    details = dict(branch_records=count, branch_prefix_sha256=digest.hexdigest(),
                   native_seconds=result['elapsed_seconds'])
    write(run / 'MATCH.json', details)
    print(json.dumps(details, indent=2))


def replace_missing(case, cutoff):
    """This later grading aid has its own budget and preserves the original time cutoff."""
    plan = load(PLAN)
    for entry in plan['assets']:
        verify_pin(entry)
    config = next(row for row in plan['cases'] if row['case'] == case)
    result = load(JOB / 'RESULT.json')
    original = next(row for row in result['finished'] if row['case'] == case)
    evaluation = next(row for row in original['evaluations'] if row['seconds'] == cutoff)
    if evaluation['r2'] != 'needs_witness_replay':
        raise ValueError('The original attempt already sealed this R2 cutoff')
    for suffix in ('.certificates.jsonl', ''):
        path = artifact(ROOT / original['attempt'], suffix)
        verify_pin(next(entry for entry in original['files'] if ROOT / entry['path'] == path), path)
    original_certificates = artifact(ROOT / original['attempt'], '.certificates.jsonl')
    _, metadata = cutoff_metadata(original_certificates, [cutoff])
    summary = metadata[cutoff]
    count, _, top = summary
    if count != evaluation['certificates']:
        raise ValueError('Original cutoff count differs')
    run = BULK / f'cutoff_replay_{case}_{cutoff}'
    run.mkdir()
    source = ROOT / config['input']['path']
    verify_pin(config['input'])
    packet = run / 'input.txt'
    # Stop after the original number of distinct certificates, then compare
    # every encountered rank, ciphertext-equivalent text digest and score.
    replay_cap = 2 * plan['budget_seconds']
    render_runtime(source, packet, replay_cap, config['language'], enum_limit=count)
    before = awake()
    decoder(packet, artifact(run, ''), replay_cap)
    native = load(artifact(run, ''))
    if (native['status'], native['distinct_texts']) != ('SAT', count):
        raise ValueError('Ordinal replay did not reach the sealed cutoff')
    original_rows = rows(original_certificates)
    rank_fields = ('rank', 'S', 'old4', 'text_sha256')
    replayed = 0
    for replayed, new in enumerate(rows(artifact(run, '.certificates.jsonl')), 1):
        old = next(original_rows)
        if any(old[field] != new[field] for field in rank_fields):
            raise ValueError(f'Ordinal replay diverged at certificate {replayed}')
    if replayed != count:
        raise ValueError('Replay certificate count differs')
    needed = {item['rank']: item['seconds'] for item in top}
    reconstructed = run / 'witnesses.jsonl'
    with reconstructed.open('w') as stream:
        for row in rows(artifact(run, '.texts.jsonl')):
            if row['rank'] in needed:
                row['seconds'] = needed[row['rank']]
                stream.write(json.dumps(row)+'\n')
    detail = grade_cutoff(cutoff, summary, [reconstructed], parse_packet(source), run / 'R2.json')
    if detail['missing_ranks']:
        raise ValueError('Ordinal replay lacks witnesses from its retained top 20')
    audit = dict(original_evaluation=evaluation, evaluated=detail, certificates_matched=replayed,
                 awake_seconds=awake()-before, reconstructed=pin(reconstructed))
    write(run / 'REPLAY.json', audit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix', action='store_true')
    parser.add_argument('--case')
    parser.add_argument('--cutoff', type=int)
    args = parser.parse_args()
    setup_environment()
    if args.prefix:
        if args.case is not None or args.cutoff is not None:
            parser.error('--prefix is separate from --case and --cutoff')
        replay_prefix()
    elif args.case is not None and args.cutoff is not None:
        replace_missing(args.case, args.cutoff)
    else:
        parser.error('supply --prefix, or --case and --cutoff')
