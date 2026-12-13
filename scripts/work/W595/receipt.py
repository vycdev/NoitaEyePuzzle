"""Bind the temporary catalogs and the second full-catalog decision to the audit."""
from common import *
from verify import load, check_padding, native_cuts


def record():
    clocks = [read_json(BULK/name) for name in ('rechecked.json', 'additional.json')]
    receipt = {'checks': clocks, 'catalogs': {}}
    expected = {
        'arm0': load('arm0')['sha'],
        'arm1': load('arm1')['sha'],
        'ranks1': load('ranks')[0]['sha'],
        'ranks2': load('ranks')[1]['sha'],
        'shared.bin': load('shared_replay')['sha'],
    }
    for name, digest in expected.items():
        path = BULK/name
        with path.open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digest
        receipt['catalogs'][name] = dict(bytes=path.stat().st_size, sha256=digest)
    zero, free = load('catalog_cover')
    assert zero['status'] == 0 and free['status'] == 1
    for i, decision in enumerate((zero, free)):
        assert decision['columns']*8 == receipt['catalogs'][f'arm{i}']['bytes']
    assert len(free['cover']) == 27
    check_padding(csv_bodies(), free['cover'], free['padded'])
    assert all(all(row) for row in native_cuts(physical_bodies(), free['cover']))
    save('receipt', receipt)
    print('All five temporary catalog hashes and the second padded witness passed.')


if __name__ == '__main__':
    record()
