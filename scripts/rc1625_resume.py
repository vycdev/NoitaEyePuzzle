"""Resume after the receipt lookup error without repeating the saved prefix."""
from pathlib import Path
from unittest.mock import patch

import rc1625_run as run
from hr1604_runtime import checked
from rc1625_runtime import OUT, ROOT, before, checkpoint, pin, timed

SAVED = f'{run.FI}-stock-prefix'
read = run.read


def read_with_case_labels(path):
    receipt = read(path)
    if path == OUT / 'KNOWN_KEY.json':
        expected = {run.FI + '.prefix', run.EN + '.prefix'}
        assert set(receipt['packets']) == expected
        return receipt | dict(packets={stem.removesuffix('.prefix'): data
                                       for stem, data in receipt['packets'].items()})
    return receipt


def resume_checks(manifest):
    assert read(OUT / 'TOYS.json')['status'] == read(OUT / 'KNOWN_KEY.json')['status'] == 'PASS'
    assert manifest['ordered'][0] == [run.FI, 'stock', [240, 30]]


def before_preserving(stage, required=0):
    suffix = '_RESUME' if (OUT / (stage + '_START.json')).exists() else ''
    before(stage + suffix, required)


def checkpoint_preserving(stage, **fields):
    suffix = '_RESUME' if (OUT / (stage + '.json')).exists() else ''
    checkpoint(stage + suffix, **fields)


def use_saved_prefix(tag, cap, script, *args, **kwargs):
    if tag != SAVED:
        return timed(tag, cap, script, *args, **kwargs)
    receipt = read(OUT / f'RUN_{tag}.json')
    manifest = read(OUT / 'FREEZE.json')
    assert (receipt['status'], receipt['cap_seconds'], receipt['script'], receipt['reaped']) == ('SAT', cap, script, True)
    assert args == ('stock', ROOT / manifest['cases'][run.FI]['prefix']['path'])
    output = receipt['output']
    raw = read(ROOT / checked(ROOT / output['path'], output)['path'])
    assert raw['status'] == 'SAT' and raw['certificate']
    return receipt, raw


if __name__ == '__main__':
    before('RESUME')
    stop = read(OUT / 'STOP.json')
    assert stop['reason'] == f'KeyError({run.FI!r})' and stop['stage_name'] == 'PILOT'
    run.frozen()
    checkpoint('RESUME', status='FROZEN', adapter=pin(Path(__file__)), original_freeze=pin(OUT / 'FREEZE.json'),
               saved=pin(OUT / f'RUN_{SAVED}.json'), stop=pin(OUT / 'STOP.json'),
               correction='Index known-key receipt by basename without .prefix. Reuse saved stock FI1 prefix.')
    with patch.multiple(run, freeze=lambda: None, correctness=resume_checks, read=read_with_case_labels,
                        before=before_preserving, checkpoint=checkpoint_preserving, timed=use_saved_prefix):
        run.main()
