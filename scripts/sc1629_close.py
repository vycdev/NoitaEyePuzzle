"""Replay the compact practice witnesses and clear step-owned transient files."""
from sc1629_run import EN, FI, digest, frozen, physical
from fm1577_common import decrypt, read
from hr1604_runtime import checked
from sc1629_runtime import DISK, MEMORY, OUT, ROOT, WORK, before, checkpoint, pin


def close():
    before('CLOSEOUT', reserve=0)
    archive_path = OUT / 'CERTIFICATES.json'
    archive = read(archive_path) if archive_path.exists() else dict(keys={}, replays=[])
    messages = 0
    for item in archive['replays']:
        spec = item['packet']
        packet = read(ROOT / checked(ROOT / spec['path'], spec)['path'])
        key = archive['keys'][item['key_sha256']]
        assert digest(key) == item['key_sha256'] and key['sites'] == packet['sites']
        text = decrypt(packet['ciphertext'], key['q'], key['T'], key['sites'])
        assert digest(text) == item['plaintext_sha256']
        assert physical(packet, key | dict(plaintext=text)) == item['exact_messages'] == 9
        messages += item['exact_messages']

    selected_inputs = set()
    freeze_path = OUT / 'FREEZE.json'
    if freeze_path.exists():
        manifest = frozen()
        for role in ('packet', 'crop'):
            selected_inputs.add(ROOT / manifest['control'][role]['path'])
        for name, case in (('PILOT', FI), ('ENGLISH', EN)):
            if (OUT / f'{name}.json').exists():
                for row in read(OUT / f'{name}.json').get('rows', []):
                    assert row['case'] == case
                    if row['prefix_keys']:
                        spec = row['prefix_output']
                        path = ROOT / spec['path']
                        checked(path, spec)
                        selected_inputs.add(path)
    assert all(path.is_relative_to(WORK) for path in selected_inputs)

    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    assert all(run['reaped'] and run['free_disk_bytes'] >= DISK for run in runs)
    assert all(run['peak_rss_bytes'] < MEMORY or run['status'] == 'MEMORY_CAP' for run in runs)
    chronological = sorted(runs, key=lambda row: row['started_utc'])
    assert all(left['ended_utc'] <= right['started_utc'] for left, right in zip(chronological, chronological[1:]))
    recovery = [run for run in runs if run['recovery']]

    owned = ('logs', 'runs', 'cache', 'tmp', 'inputs')
    scratch = [path for leaf in owned for path in (WORK / leaf).rglob('*') if path.is_file()]
    removal = [pin(path) for path in scratch if path not in selected_inputs]
    for item in removal:
        (ROOT / item['path']).unlink()
    kept = [pin(path) for path in sorted(selected_inputs)]
    checkpoint('CLOSEOUT', status='PASS', reaped_workers=len(runs), recovery_workers=len(recovery),
               all_worker_awake_seconds=round(sum(run['awake_seconds'] for run in runs), 3),
               all_worker_cpu_seconds=round(sum(run['cpu_seconds'] for run in runs), 3),
               recovery_awake_seconds=round(sum(run['awake_seconds'] for run in recovery), 3),
               recovery_cpu_seconds=round(sum(run['cpu_seconds'] for run in recovery), 3),
               recovery_dispatch_budget_seconds=sum(run['cap_seconds'] for run in recovery),
               peak_rss_bytes=max(run['peak_rss_bytes'] for run in runs), serialized_workers=True,
               compact_keys=len(archive['keys']), replay_roles=len(archive['replays']), reencrypted_messages=messages,
               ignored_retained=kept, ignored_retained_bytes=sum(p['bytes'] for p in kept),
               ignored_removed_files=len(removal), ignored_removed_bytes=sum(p['bytes'] for p in removal))


if __name__ == '__main__':
    close()
