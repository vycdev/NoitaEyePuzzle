"""Run the independent W357 weighted-path extension within each old budget."""

import argparse
import json
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, eye_models, save
from commute_linear import BudgetReached
from path_closure import check_closure, close_paths, controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    start = process_time()
    if name == 'controls':
        save('path_controls', controls())
        return
    previous = json.loads((RESULTS / f'{name}.json').read_text())['cpu_seconds']
    allowance = min(12, CATALOGUE_CPU - previous - 8)
    assert allowance > 0
    primary, independent, _, _, _ = eye_models(name)
    try:
        closure = close_paths(primary, start + allowance - 2)
        verification = check_closure(independent, closure)
    except BudgetReached:
        closure, verification = {'status': 'UNKNOWN'}, None
    spent = process_time() - start
    assert spent < allowance
    value = {'catalogue': name, 'closure': closure, 'replay': verification, 'cpu_seconds': spent}
    save(f'{name}_paths', value)
    print(name, closure['status'], closure.get('rounds'), len(closure.get('chords', ())), spent)


if __name__ == '__main__':
    main()
