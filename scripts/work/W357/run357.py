"""Run W357 qualification or one checked structural catalogue decision."""

import argparse
import json
from pathlib import Path
import resource
import sys
from time import monotonic, process_time

from w357_controls import controls
from model import Model
from replay import rebuild, replay
from solve import BudgetReached, search

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W286'))
from reset_graph import RECIPES, TARGET, catalogue_inputs, eye_inputs

RESULTS = ROOT / 'results/work/W357'
GENERATED = ROOT / 'generated/work_W357'
CATALOGUE_CPU = 700


def save(name, value):
    encoded = json.dumps(value, separators=(',', ':'), allow_nan=False) + '\n'
    assert len(encoded.encode()) < 2 ** 20
    (RESULTS / f'{name}.json').write_text(encoded, encoding='utf-8')


def eye_models(name):
    framed, csv = eye_inputs()
    words, independent_words, origins, catalogue, stats = catalogue_inputs(framed, csv, name)
    primary = Model(words, tuple(row[1:] for row in framed), 83)
    independent = rebuild(independent_words, tuple(row[1:] for row in csv), 83)
    assert primary.steps == independent.steps and primary.clauses == independent.clauses
    assert sum(map(len, framed)) == 1036 and len(primary.steps) == 1027
    assert len(primary.cards) == 83 and primary.cards == independent.cards
    assert len(catalogue) == stats['patterns'] and origins.components[TARGET] == (TARGET,)
    return primary, independent, origins, catalogue, stats


def run_catalogue(name):
    started, wall = process_time(), monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (CATALOGUE_CPU, CATALOGUE_CPU))
    primary, independent, graph, _, stats = eye_models(name)
    outcome = {'catalogue': name, 'cap_cpu_seconds': CATALOGUE_CPU, 'framed_values': 1036,
               'observations': len(primary.steps), 'actions': len(primary.actions),
               'raw_displacement_clauses': len(primary.clauses), 'patterns': stats['patterns'],
               'instances': stats['instances'], 'original_cell_links': len(graph.edges), 'unlinked_cell': TARGET}
    for full in (False, True):
        phase = 'full' if full else 'relaxation'
        check_started = process_time()
        result = search(primary, full, started + 630)
        outcome[phase] = result
        try:
            result['replay'] = replay(independent, result, full, started + 680)
        except BudgetReached:
            result['unreplayed_status'] = result['status']
            result['status'] = 'UNKNOWN'
            result['replay'] = None
        result['cpu_seconds_including_replay'] = process_time() - check_started
        if result['status'] != 'FEASIBLE':
            break
    outcome.update(cpu_seconds=process_time() - started, wall_seconds=monotonic() - wall)
    assert outcome['cpu_seconds'] < CATALOGUE_CPU
    save(name, outcome)
    print(name, {phase: outcome[phase]['status'] for phase in ('relaxation', 'full') if phase in outcome},
          outcome['cpu_seconds'])


def run_once(name):
    # Concurrent launches share one budget and one retained decision per catalogue.
    lock = GENERATED / f'{name}.lock'
    try:
        lock.mkdir()
    except FileExistsError:
        print(f'{name} already running')
        return
    try:
        if (RESULTS / f'{name}.json').exists():
            print(f'{name} already recorded')
            return
        run_catalogue(name)
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    if name == 'controls':
        receipt = controls()
        save('controls', receipt)
        print('controls', {p: {k: v for k, v in counts.items() if isinstance(v, int)}
                           for p, counts in receipt['tiny'].items()}, receipt['cpu_seconds'])
    else:
        run_once(name)


if __name__ == '__main__':
    main()
