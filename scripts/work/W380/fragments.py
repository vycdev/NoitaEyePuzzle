"""Compare contiguous and dispersed evidence at the same 64-cell budget."""

import argparse
from collections import Counter, defaultdict
from itertools import product
from math import comb, fsum
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, FRAME, GENRE, LENGTHS, OFFSETS, RESULTS, ROOT, WIDTH, check, load, physical, pin,
    rng, training_text, undertake,
)
from audit import literal_scores
from common import TOL
from packets import dump
from rank import MENUS, winner_forecast
from replay import Literal, naming_menu
from score import Tetragrams, tables_for
from scoring import full_scores

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, write_manifest
from W380.diagnose import freeze, open_known

SIZE = 4
N = WIDTH // SIZE
ARMS = ('contiguous', 'random', 'dispersed')
CONDITIONS = ('main', 'shuffled')
STARTS = [origin + off for origin, width in zip(OFFSETS, LENGTHS) for off in range(width - SIZE + 1)]


def disjoint(a, b):
    return abs(a - b) >= SIZE


def geometry(item, packet, deadline, independent=False):
    first, second = item['starts']
    vectors = list(map(bytes.fromhex, item['vectors']))
    eligible = [start for start in STARTS if start + SIZE <= first or start >= first + WIDTH]
    contiguous = list(range(second, second + WIDTH, SIZE))
    assert all(start in eligible for start in contiguous)
    randomizer = rng('fragment-random', GENRE, packet)
    scatter = []
    for _ in range(N):
        options = [start for start in eligible if all(disjoint(start, prev) for prev in scatter)]
        scatter.append(options[randomizer.randrange(len(options))])
    # Assigning each candidate to its raw observation equivalence class makes
    # the greedy objective independent of the hidden chart and ground truth.
    spread = []
    for _ in range(N):
        partitions = defaultdict(list)
        starts = [(first, WIDTH), *((p, SIZE) for p in spread)]
        for vector in vectors:
            partitions[tuple(vector[s:s + w] for s, w in starts)].append(vector)
        collisions = [values for values in partitions.values() if len(values) > 1]
        best = None
        for i, start in enumerate(eligible):
            if i % 64 == 0:
                check(deadline)
            if not all(disjoint(start, prev) for prev in spread):
                continue
            if independent:
                n = 0
                for values in collisions:
                    counts = Counter()
                    for v in values:
                        observation = v[start:start + SIZE]
                        n += counts[observation]
                        counts[observation] += 1
            else:
                n = sum(comb(count, 2) for values in collisions
                        for count in Counter(v[start:start + SIZE] for v in values).values())
            result = (n, start)
            if best is None or result < best:
                best = result
        spread.append(best[1])
    return dict(contiguous=contiguous, random=scatter, dispersed=spread)


def score(item, placements, number, model, deadline, independent=False):
    vectors = list(map(bytes.fromhex, item['vectors']))
    charts = naming_menu(item)[1] if independent else tables_for(item)[1]
    initial = item['starts'][0]
    seen = set(range(initial, initial + WIDTH))
    for group in placements.values():
        seen.update(p for s in group for p in range(s, s + SIZE))
    held = tuple(i for i in range(sum(LENGTHS)) if i not in seen)
    columns = {menu: indices for menu, indices in [('intact', range(len(vectors))),
                                                   ('representative', item['representatives'])]}
    cache = {}
    result = {}
    for arm, tag in product(ARMS, CONDITIONS):
        order = []
        for start in placements[arm]:
            permutation = list(range(SIZE))
            rng(f'fragment-shuffle-{start}', GENRE, number).shuffle(permutation)
            order.append(permutation)
        grid = []
        for i, vector in enumerate(vectors):
            if i % 32 == 0:
                check(deadline)
            first = vector[initial:initial + WIDTH]
            fragments = [vector[s:s + SIZE] for s in placements[arm]]
            if tag == 'shuffled':
                first = bytes(first[j] for j in item['shuffles'][0])
                fragments = [bytes(crop[j] for j in perm) for crop, perm in zip(fragments, order)]
            pieces = (first, *fragments)
            for crop in pieces:
                if crop not in cache:
                    cache[crop] = literal_scores(crop, charts, model) if independent else full_scores(crop, charts, model)
            width = WIDTH - 3
            block = [(width * scores[0], *scores[1:]) for scores in zip(*(cache[crop] for crop in pieces))]
            grid.append([fsum(values) / (width + N) for values in block])
        report = {name: winner_forecast(grid, indices, vectors, charts, held, independent)
                  for name, indices in columns.items()}
        result.setdefault(arm, {})[tag] = dict(grid=grid, selections=report)
    return dict(cases=result, held=held)


def calculate():
    started = time.monotonic()
    parents = RESULTS / 'whole.json'
    frozen = freeze('fragment', source=parents, program=Path(__file__))
    input_paths = load(manifest('disclosures'))['inputs']
    model = Tetragrams(training_text(), ALPHABET)
    rows = load(parents)['rows']
    targets = {}
    for row in rows:
        packet = row['packet']
        item = checked(input_paths[str(packet)])

        def work(deadline):
            crops = geometry(item, packet, deadline)
            return dict(crops=crops, outputs=score(item, crops, packet, model, deadline))

        out = undertake(row, 'fragment_score', work)
        if out is not None:
            targets[str(packet)] = save(packet, 'fragments', out)
        print('fragment score', packet, row['status'], round(row['cpu']['fragment_score'], 3), flush=True)
    seal = write_manifest('fragment_sealed', freeze=frozen, rows=rows, forecasts=targets,
                          wall_seconds=time.monotonic() - started)
    print(seal['sha256'], flush=True)


def judge(item, original, alternate, placements, answer, deadline):
    assert original['held'] == list(alternate['held'])
    vectors = list(map(bytes.fromhex, item['vectors']))
    truth = bytes.fromhex(answer['truth'])
    chart = naming_menu(item)[1]
    key, ring = answer['key'], answer['ring']
    i = vectors.index(truth)
    j, = (j for j, table in enumerate(chart) if all(table[s] == ring['lambda_'][s] for s in item['sites']))
    expected = bytes(ring['lambda_'][truth[p]] for p in original['held'])
    output, chosen = {}, set()
    maximum = 0.0
    for arm, tag in product(ARMS, CONDITIONS):
        old, replay = (entry['cases'][arm][tag] for entry in (original, alternate))
        maximum = max(maximum, max(abs(x - y) for a, b in zip(old['grid'], replay['grid']) for x, y in zip(a, b)))
        graded = {}
        for menu in MENUS:
            a, b = old['selections'][menu], replay['selections'][menu]
            assert a['winners'] == b['winners'] and a['consensus'] == b['consensus']
            assert abs(a['best'] - b['best']) < TOL
            chosen.update(map(tuple, a['winners']))
            graded[menu] = dict(exact=a['winners'] == [[i, j]], true_in_tie=[i, j] in a['winners'],
                                correct=sum(c == d for c, d in zip(bytes.fromhex(a['consensus']), expected)), cells=len(expected))
        output.setdefault(arm, {})[tag] = graded
    assert maximum < TOL
    cipher = [[FRAME, *body] for body in answer['cipher']]
    for v, n in sorted(chosen):
        check(deadline)
        labels = chart[n]
        by_name = sorted(item['sites'], key=labels.__getitem__)
        original_names = [ring['lambda_'][site] for site in by_name]
        changed_key = dict(key, read=[key['read'][idx] for idx in original_names],
                           transpositions=[key['transpositions'][idx] for idx in original_names])
        renamed = dict(ring, lambda_=[labels.get(pos, -1) for pos in range(83)])
        assert physical(changed_key, renamed, vectors[v], answer['retained_witnesses'][v]) == cipher
    first = item['starts'][0]
    aliases = {arm: sum(v[first:first + WIDTH] == truth[first:first + WIDTH] and
                       all(v[p:p + SIZE] == truth[p:p + SIZE] for p in group) for v in vectors)
               for arm, group in placements.items()}
    return dict(grade=output, raw_aliases=aliases, error=maximum, named_replays=len(chosen))


def audit(digest):
    started = time.monotonic()
    seal = open_manifest('fragment_sealed', digest)
    assert checked(seal['freeze'])['program'] == pin(Path(__file__))
    inputs, answers = open_known()
    model = Literal(training_text(independent=True))
    rows = seal['rows']
    for row in rows:
        number = row['packet']
        key = str(number)
        if key not in seal['forecasts']:
            continue
        original = checked(seal['forecasts'][key])
        item, answer = checked(inputs[key]), checked(answers[key])

        def work(deadline):
            placements = geometry(item, number, deadline, independent=True)
            assert placements == original['crops']
            replay = score(item, placements, number, model, deadline, independent=True)
            return dict(crops=placements, **judge(item, original['outputs'], replay, placements, answer, deadline))

        result = undertake(row, 'fragment_replay', work)
        if result is not None:
            row['fragment'] = result
        print('fragment audit', number, row['status'], round(row['cpu']['fragment_replay'], 3), flush=True)
    dump(RESULTS / 'fragments.json', dict(rows=rows, seal=pin(manifest('fragment_sealed')),
                                        score_wall_seconds=seal['wall_seconds'], replay_wall_seconds=time.monotonic()-started))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['score', 'audit'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'score':
        calculate()
    elif args.digest:
        audit(args.digest)
    else:
        parser.error('the fragment score seal digest is required')
