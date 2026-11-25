"""Export the comparison table and verify exact score regeneration."""
import csv
from itertools import product
from math import isclose
import os
from pathlib import Path
from statistics import median, quantiles
import sys
from unittest.mock import patch

import el1774_run as run
from ft1578_runtime import awake, pin, read, verify

RECEIPT = {'pilot': 'STAGE1', 'main': 'STAGE2'}


def export_scores():
    main = read(run.OUT / 'STAGE2.json')
    assert main['status'] == 'COMPLETE'
    verify(main['scores'])
    rows = run.read_rows(run.ROOT / main['scores']['path'])
    scalars = main['eye']
    fields = ('law', 'layout', 'language', 'mode', 'feature', 'trials', 'median',
              'central98_low', 'central98_high', 'eye_value', 'eye_percentile',
              'below_eye', 'equal_eye', 'compatible')
    output = run.OUT / 'CELL_SCORES.csv'
    with output.open('x', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(fields)
        for law, layout, lang in product(run.LAWS, run.LAYOUTS, run.LANGUAGES):
            cell = main['cells'][f'{law}/{layout}/{lang}']
            trials = [row for row in rows if
                      (row['law'], row['layout'], row['language']) == (law, layout, lang)]
            assert len(trials) == cell['n'] == 60
            for form, name in product(run.FORMS, run.FEATURES):
                result = cell[form][name]
                values = [row[form][name] for row in trials]
                cuts = quantiles(values, n=100, method='inclusive')
                lo, hi = result['central98']
                value = scalars[name]
                less = sum(x < value for x in values)
                equal = sum(x == value for x in values)
                assert result['eye'] == value and result['median'] == median(values)
                assert isclose(lo, cuts[0], abs_tol=1e-14) and isclose(hi, cuts[-1], abs_tol=1e-14)
                assert result['below_eye'] == less and result['equal_eye'] == equal
                assert isclose(result['eye_percentile'], 50*(2*less + equal)/len(values))
                assert result['compatible'] == (
                    equal / len(values) >= 0.02 if name == 'doubles' else lo <= value <= hi)
                writer.writerow((law, layout, lang, form, name, len(trials), result['median'],
                                 lo, hi, value, result['eye_percentile'], less, equal,
                                 result['compatible']))
    print(pin(output))


def regenerate(folds):
    # A new verifier can check the receipts even after the 1774 clock expires.
    launched = awake()

    def deadline():
        if awake() - launched >= 9000:
            raise TimeoutError('EYELIKE score regeneration exceeded its awake limit')

    protocol, _ = run.pushed_protocol()
    for folder in ('sources', 'tmp', 'cache'):
        (run.WORK / folder).mkdir(parents=True, exist_ok=True)
    ignore = run.WORK / '.gitignore'
    if not ignore.exists():
        ignore.write_text('*\n')
    with patch.object(run, 'tick', deadline):
        for fold in folds:
            expected = read(run.OUT / f'{RECEIPT[fold]}.json')['scores']
            retained = run.ROOT / expected['path']
            temporary = run.WORK / 'tmp' / f'regenerate-{fold}.jsonl'
            run.generate(fold, protocol, temporary)
            verify(expected, temporary)
            if retained.exists():
                verify(expected)
                temporary.unlink()
            else:
                temporary.replace(retained)
            print(f'{fold}: exact SHA-256 replay', flush=True)


if __name__ == '__main__':
    os.chdir(run.ROOT)
    action, *args = sys.argv[1:]
    if action == 'export' and not args:
        run.tick()
        export_scores()
    elif action == 'regenerate' and set(args) <= RECEIPT.keys():
        regenerate(args or RECEIPT)
    else:
        raise SystemExit(f'Usage: {Path(__file__).name} export | regenerate [pilot] [main]')
