"""Keep replayable keys and compact receipts, then remove owned scratch."""
from collections import defaultdict
from hashlib import sha256
import json
import shutil

from cf1617_run import LABELS, inputs
from cf1617_runtime import OUT, ROOT, WORK, before, checkpoint, pin
from fm1577_common import read, replay, write


def record_replays(rows):
    keys, records = {}, []
    for row in rows:
        full, prefix = inputs(row['case'])
        if row['shuffle']:
            full = WORK / f"inputs/{row['case']}-suffix-shuffle.json"
        for stage, path, roles in [('prefix', prefix, ('certificate',)),
                                   ('ending', full, ('certificate', 'witness'))]:
            run = row[stage]
            if not run or not run['output'] or stage == 'prefix' and not row['prefix_verified']:
                continue
            spec = run['output']
            out = ROOT / spec['path']
            assert pin(out) == spec
            raw = read(out)
            packet = read(path)
            for role in roles:
                witness = raw.get(role)
                if witness is None:
                    continue
                assert witness.get('sites', packet['sites']) == packet['sites']
                key = {name: witness[name] for name in ('q', 'T')}
                compact = json.dumps(key, separators=(',', ':')).encode()
                key_hash = sha256(compact).hexdigest()
                keys[key_hash] = key
                plaintext = json.dumps(witness['plaintext'], separators=(',', ':')).encode()
                records.append(dict(case=row['case'], arm=row['arm'], shuffle=row['shuffle'], stage=stage,
                                    role=role, key_sha256=key_hash, packet=pin(path),
                                    plaintext_sha256=sha256(plaintext).hexdigest(),
                                    exact_messages=replay(packet, witness, 'W4')))
    return dict(keys=keys, replays=records)


def main():
    before('CLOSEOUT')
    pilot, paired = (read(OUT / f'{name}.json') for name in ('PILOT', 'PAIRED'))
    assert all(row['case'] in LABELS for row in pilot['rows'] + paired['rows'])
    bundle = OUT / 'CERTIFICATES.json'
    write(bundle, record_replays(pilot['rows'] + paired['rows'] + paired['shuffles']))
    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    assert all(row['reaped'] for row in runs)
    totals = defaultdict(int)
    for row in runs:
        totals[row['status']] += 1
    removed = []
    for folder in ('tmp', 'cache', 'runs', 'logs', 'inputs'):
        path = WORK / folder
        if path.is_dir():
            files = [p for p in path.rglob('*') if p.is_file()]
            removed.append(dict(path=str(path.relative_to(ROOT)), files=len(files),
                                bytes=sum(p.stat().st_size for p in files)))
            shutil.rmtree(path)
    for name in ('PILOT_PROGRESS', 'PAIRED_PROGRESS'):
        (OUT / f'{name}.json').unlink(missing_ok=True)
    checkpoint('CLOSEOUT', status='COMPLETE', pilot=pilot['status'], paired=paired['status'],
               children_reaped=len(runs), sum_child_awake_seconds=round(sum(r['awake_seconds'] for r in runs), 3),
               sum_child_cpu_seconds=round(sum(r['cpu_seconds'] for r in runs), 3),
               peak_child_rss_bytes=max(r['peak_rss_bytes'] for r in runs), child_dispositions=totals,
               compact_certificates=pin(bundle), removed_owned_scratch=removed,
               kept_generated_inputs=[], archive_exports='Retained step 1610 files left read-only')


if __name__ == '__main__':
    main()
