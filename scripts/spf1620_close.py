"""Preserve replayable certificates and reap receipts; remove only step 1620 scratch."""
from collections import Counter
import shutil

from fm1577_common import read, write
from spf1620_run import compact_digest, physical
from spf1620_runtime import OUT, ROOT, WORK, before, checkpoint, pin


def certificates(frozen, rows):
    keys, records = {}, []
    for row in rows:
        case = frozen['cases'][row['case']]
        full = frozen['controls']['shuffle'] if row['shuffle'] else case['full']
        stages = [('prefix', case['prefix'], ('certificate',), row['prefix_replay']),
                  ('ending', full, ('witness', 'certificate'), row['ending_replays'])]
        for stage, spec, roles, replayed in stages:
            if not replayed:
                continue
            saved = row[stage]['output']
            assert pin(ROOT / saved['path']) == saved
            packet = read(ROOT / spec['path'])
            raw = read(ROOT / saved['path'])
            for role in roles:
                witness = raw.get(role)
                if witness is None:
                    continue
                proof = physical(packet, witness)
                key = dict(q=witness['q'], T=witness['T'], sites=packet['sites'])
                digest = compact_digest(key)
                keys[digest] = key
                records.append(dict(case=row['case'], shuffle=row['shuffle'], phase=stage, role=role,
                                    key_sha256=digest, packet=spec, physical=proof,
                                    plaintext_sha256=compact_digest(witness['plaintext'])))
    return dict(keys=keys, replays=records)


def run():
    before('CLOSEOUT')
    pilot, english, shuffle = [read(OUT / f'{name}.json') for name in ('PILOT', 'ENGLISH', 'SHUFFLE')]
    rows = [row for row in (pilot.get('finnish'), english.get('english'), shuffle.get('control')) if row]
    frozen = read(OUT / 'FREEZE.json')
    bundle = OUT / 'CERTIFICATES.json'
    write(bundle, certificates(frozen, rows))
    children = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    assert all(run['reaped'] for run in children)
    recovery = [run for run in children if not run['tag'].startswith('verify')]
    allocation = sum(run['cap_seconds'] for run in recovery)
    assert allocation <= frozen['max_recovery_allocation_seconds'] < 1800
    removed = []
    for folder in ('tmp', 'cache', 'runs', 'logs', 'inputs'):
        path = WORK / folder
        files = [file for file in path.rglob('*') if file.is_file()]
        removed.append(dict(path=str(path.relative_to(ROOT)), files=len(files),
                            bytes=sum(file.stat().st_size for file in files)))
        shutil.rmtree(path)
    (WORK / '.gitignore').unlink(missing_ok=True)
    WORK.rmdir()
    checkpoint('CLOSEOUT', status='COMPLETE', pilot=pilot['status'], english=english['status'],
               shuffle=shuffle['status'], children_reaped=len(children),
               allocated_recovery_seconds=allocation,
               recovery_awake_seconds=round(sum(run['awake_seconds'] for run in recovery), 3),
               recovery_cpu_seconds=round(sum(run['cpu_seconds'] for run in recovery), 3),
               child_awake_seconds=round(sum(run['awake_seconds'] for run in children), 3),
               child_cpu_seconds=round(sum(run['cpu_seconds'] for run in children), 3),
               peak_child_rss_bytes=max(run['peak_rss_bytes'] for run in children),
               child_statuses=dict(Counter(run['status'] for run in children)),
               compact_certificates=pin(bundle), removed_owned_scratch=removed,
               new_ignored_files_retained=0, historical_archives='Read only, including step 1610 exports')


if __name__ == '__main__':
    run()
