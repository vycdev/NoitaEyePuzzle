"""Verify case receipts and record retained step-owned replay files."""
from fs1817_run import OUT, WORK, checkpoint
from ft1578_runtime import ROOT, pin, read, verify


def verify_trace(trace, max_changes, max_candidates):
    opens = [candidate for candidate in trace.get('candidates', []) if 'prefix_query' in candidate]
    expected_cores = iter(trace.get('conflicts', []))
    queries = trace.get('queries', [])
    seen = []
    for i, row in enumerate(opens):
        assert len(row['units']) <= max_changes
        assert row['released'] == sorted({group for unit in row['units'] for group in unit})
        assert all(set(row['released']).intersection(core) for core in seen)
        query = queries[row['prefix_query']]
        assert query['active'] == row['active'] and query['verdict'] is row['verdict']
        if query['verdict'] is not False:
            continue
        core = query['core']
        end = opens[i + 1]['prefix_query'] if i + 1 < len(opens) else len(queries)
        for deletion in queries[row['prefix_query'] + 1:end]:
            assert deletion['phase'] == 'deletion'
            assert set(deletion['active']) < set(core)
            if deletion['verdict'] is False:
                assert set(deletion['core']) <= set(deletion['active'])
                core = deletion['core']
            else:
                assert deletion['core'] is None
        certified = next(expected_cores, None)
        if certified is not None:
            assert certified['groups'] == core and certified['initial'] == query['core']
            seen.append(core)
    assert next(expected_cores, None) is None
    assert len(opens) <= max_candidates
    return len(opens), len(seen)


def check_receipts():
    rule = read(OUT / 'RULE.json')
    frozen = read(OUT / 'PANEL_FREEZE.json')
    if frozen:
        from fs1817_panels import verify_freeze

        verify_freeze(frozen)
    for name in ('OPENED_INPUTS', 'SEALED_INPUTS'):
        intake = read(OUT / f'{name}.json')
        if intake:
            for spec in [intake['freeze'], intake['sources'], *intake['packets'].values()]:
                verify(spec)
    opened, cores, timeouts = 0, 0, 0
    decisions = set()
    for stage in (2, 3, 4):
        row = read(OUT / f'STAGE{stage}_SEALED.json')
        if not row:
            continue
        for decision in row['decisions'].values():
            if not decision.get('output'):
                continue
            for name in ('input', 'output', 'witness'):
                if decision.get(name):
                    verify(decision[name])
            trace = read(ROOT / decision['output']['path'])
            a, b = verify_trace(trace, rule['max_changes'], rule['max_candidates'])
            opened += a
            cores += b
            timeouts += sum(q['phase'] == 'deletion' and q['verdict'] is None for q in trace.get('queries', []))
            decisions.add(decision['output']['path'])
    peaks, cpu, children = [], 0, 0
    for file in sorted((WORK / 'workers').glob('*.timing.json')):
        timing = read(file)
        assert timing['footprint_confirmed'] and timing['reaped']
        assert timing['peak_sampled_threads'] == 1 and timing['free_bytes_before'] >= 6 << 30
        verify(timing['log'])
        peaks.append(timing['peak_sampled_lifetime_footprint_bytes'])
        cpu += timing['cpu_seconds']
        children += 1
    checkpoint('POSTCHECK', status='PASS', sealed_worker_traces=len(decisions), prefix_queries=opened,
               certified_conflicts=cores, deletion_timeouts=timeouts, children=children,
               peak_sampled_footprint_bytes=max(peaks, default=0), all_child_cpu_seconds=round(cpu, 6))


def retention():
    vault = {}
    for name in ('OPENED_INPUTS', 'SEALED_INPUTS'):
        row = read(OUT / f'{name}.json')
        if row:
            vault.update({spec['path']: spec for spec in [row['seed_commitment'], *row['answers'].values()]})
    files = []
    for path in sorted(WORK.rglob('*')):
        if not path.is_file():
            continue
        relative = str(path.relative_to(ROOT))
        if relative in vault:
            assert path.stat().st_mode & 0o777 == 0 and path.stat().st_size == vault[relative]['bytes']
            files.append(vault[relative] | dict(locked=True))
        else:
            files.append(pin(path))
    size = sum(row['bytes'] for row in files)
    if size > 1 << 30:
        raise ValueError('Retained scratch exceeds 1 GiB. Remove regenerable proposal intermediates after checkpointing.')
    checkpoint('RETENTION', status='KEPT', files=files, bytes=size, removed_bytes=0,
               retained='Frozen reader and native assets, input and decision packets, certificates, '
                        'worker receipts, public-source bytes, and any locked follow-up material.')


if __name__ == '__main__':
    check_receipts()
    retention()
