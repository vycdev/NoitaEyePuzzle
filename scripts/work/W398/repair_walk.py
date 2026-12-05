"""Compare the native oracle with explicit elimination and replay upper masks."""

import argparse
import json
from random import Random
import resource
import subprocess
from time import monotonic, process_time

from column_transport import GENERATED, RESULTS, bitmap, bits, independent_inventory, save
from mask_audit import independent_census, independent_signs, powerset, tiny_cases


SEED = 39820261205


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def encode(prime, maps, masks):
    domain = max(edge.id for span in maps for edge in span) + 1
    header = [prime, domain, len(maps)]
    for run in maps:
        header.append(len(run))
        for column in run:
            header.extend((column.id, column.source, column.target))
    header.append(len(masks))
    for mask in masks:
        removed = list(bits(mask))
        header.extend((len(removed), *removed))
    return ' '.join(map(str, header)) + '\n'


def invoke(binary, args, data):
    return subprocess.run([binary, *args], input=data, text=True, capture_output=True, check=True).stdout.splitlines()


def certify_score(binary, prime, maps, masks):
    values = map(int, invoke(binary, ['audit'], encode(prime, maps, masks)))
    count = 0
    for mask, reported in zip(masks, values):
        _, checks = independent_census(maps, prime, mask)
        expected = bitmap(i for i, collision in enumerate(checks) if collision)
        assert reported == expected
        count += 1
    assert count == len(masks) and next(values, None) is None
    return count


def run_walk(binary):
    began, wall = cpu(), monotonic()
    tiny_replays = 0
    for prime, _, maps in tiny_cases():
        if not all(independent_signs(span, prime)[0] for span in maps):
            continue
        domain = bitmap(edge.id for span in maps for edge in span)
        tiny_replays += certify_score(binary, prime, maps, list(powerset(domain)))
    _, shape, maps = independent_inventory()
    reflection = json.loads((RESULTS / 'reflection_cut.json').read_text())
    starts = [bitmap(entry['mask']) for entry in reflection['winners']]
    rng = Random(SEED)
    sampled = [bitmap(rng.sample(range(len(shape[1])), rng.randrange(1, 49))) for _ in range(32)]
    eye_replays = certify_score(binary, 83, maps, [0, *starts, *sampled])
    budget = min(54.0, 58.0 - (cpu() - began))
    assert budget > 0
    lines = iter(invoke(binary, ['walk', str(SEED % (2 ** 32)), str(budget)], encode(83, maps, starts)))
    rounds, selected = [], starts[0]
    for line in lines:
        word, budget, trials, score, successes = line.split()
        assert word == 'budget'
        budget, trials, score, successes = map(int, (budget, trials, score, successes))
        witnesses = []
        for _ in range(successes):
            count, *deleted = map(int, next(lines).split())
            mask = bitmap(deleted)
            assert count == budget == len(set(deleted)) and all(0 <= c < len(shape[1]) for c in deleted)
            signs, independent = independent_census(maps, 83, mask)
            assert not any(independent)
            witnesses.append({'columns': deleted, 'signs': signs})
            selected = mask
        rounds.append({'budget': budget, 'proposals': trials, 'closest': score, 'upper_witnesses': witnesses})
    elapsed = cpu() - began
    result = {'seed': SEED, 'tiny_replays': tiny_replays, 'eye_replays': eye_replays,
              'rounds': rounds, 'best_mask': tuple(bits(selected)), 'cpu_seconds': elapsed,
              'wall_seconds': monotonic() - wall}
    save(RESULTS / 'repair_walk.json', result)
    print('independently checked upper', len(result['best_mask']),
          'from', len(rounds), 'rounds in', elapsed, 'CPU seconds', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', default=str(GENERATED / 'repair_walk'))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (59, 59))
    run_walk(args.binary)
