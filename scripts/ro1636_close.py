"""Verify compact same-card return practice receipts and clear transient files."""
from fm1577_common import decrypt, read
from hr1604_runtime import checked
from ro1636_run import digest, frozen, physical
from ro1636_runtime import DISK, MEMORY, RECOVERY_LIMIT, OUT, ROOT, WORK, before, checkpoint, pin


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

    manifest = frozen() if (OUT / 'FREEZE.json').exists() else read(OUT / 'INPUTS.json')
    pinned_inputs = [case[role] for case in manifest['cases'].values()
                     for role in ('full', 'prefix', 'answer')]
    pinned_inputs.extend(manifest['control'][role] for role in ('packet', 'crop'))
    for spec in pinned_inputs:
        checked(ROOT / spec['path'], spec)

    runs = [read(path) for path in OUT.glob('RUN_*.json')]
    assert all(run['reaped'] and run['free_disk_bytes'] >= DISK for run in runs)
    assert all(run['peak_rss_bytes'] < MEMORY or run['status'] == 'MEMORY_CAP' for run in runs)
    chronological = sorted(runs, key=lambda row: row['started_utc'])
    assert all(left['ended_utc'] <= right['started_utc'] for left, right in zip(chronological, chronological[1:]))
    recovery = [run for run in runs if run['recovery']]

    removed = [path for leaf in ('logs', 'runs', 'tmp', 'cache')
               for path in (WORK / leaf).rglob('*') if path.is_file()]
    # The published timing receipts already pin outputs and logs. The compact
    # physical certificates suffice to reconstruct any retained replay.
    removed_size = sum(path.stat().st_size for path in removed)
    removed_pins = [pin(path) for path in sorted(removed)]
    assert sum(run['cap_seconds'] for run in recovery) <= RECOVERY_LIMIT
    for path in removed:
        path.unlink()
    checkpoint('CLOSEOUT', status='PASS', reaped_workers=len(runs), recovery_workers=len(recovery),
               all_worker_awake_seconds=round(sum(run['awake_seconds'] for run in runs), 3),
               all_worker_cpu_seconds=round(sum(run['cpu_seconds'] for run in runs), 3),
               recovery_awake_seconds=round(sum(run['awake_seconds'] for run in recovery), 3),
               recovery_cpu_seconds=round(sum(run['cpu_seconds'] for run in recovery), 3),
               recovery_dispatch_budget_seconds=sum(run['cap_seconds'] for run in recovery),
               peak_rss_bytes=max((run['peak_rss_bytes'] for run in runs), default=0), serialized_workers=True,
               compact_keys=len(archive['keys']), replay_roles=len(archive['replays']), reencrypted_messages=messages,
               new_ignored_inputs_retained=[], previous_step_inputs_preserved=pinned_inputs,
               previous_step_input_bytes=sum(spec['bytes'] for spec in pinned_inputs),
               ignored_removed_files=len(removed), ignored_removed_bytes=removed_size,
               ignored_cleanup_manifest=removed_pins,
               local_ignore_file=pin(WORK / '.gitignore'))


if __name__ == '__main__':
    close()
