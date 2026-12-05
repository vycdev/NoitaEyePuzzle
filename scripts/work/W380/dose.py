"""Choose wider disjoint donor menus and certify the exact raw-cover budget."""

import argparse
from collections import Counter, defaultdict
from itertools import product
from math import comb, fsum
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, BULK, FRAME, GENRE, NOTE, RESULTS, ROOT, WIDTH, WINDOWS, Cap, check, cpu,
    encode_source, load, physical, pin, rng, training_text, undertake,
)
from audit import literal_scores
from common import TOL
from packets import dump
from rank import CONDITIONS, MENUS, held_cells, winner_forecast
from replay import Literal, naming_menu
from score import Tetragrams, tables_for
from scoring import full_scores

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, write_manifest
from W380.landscape import make_controls, new_sampler

DOSES = (2, 4, 8)


def disjoint(a, b):
    return a + WIDTH <= b or b + WIDTH <= a


def donor_design(vectors, original, deadline, independent=False):
    selected = list(original)
    rows = []
    for _ in range(max(DOSES) - len(original)):
        classes = defaultdict(list)
        for vector in vectors:
            classes[tuple(vector[s:s + WIDTH] for s in selected)].append(vector)
        ambiguous = [members for members in classes.values() if len(members) > 1]
        baseline = sum(comb(len(members), 2) for members in ambiguous)
        best = None
        for body, offset, start in WINDOWS:
            if offset == 0:
                check(deadline)
            if any(not disjoint(start, previous) for previous in selected):
                continue
            if independent:
                residual = 0
                for members in ambiguous:
                    counts = {}
                    for v in members:
                        crop = v[start:start + WIDTH]
                        count = counts.get(crop, 0)
                        residual += count
                        counts[crop] = count + 1
            else:
                residual = sum(comb(size, 2) for members in ambiguous
                               for size in Counter(v[start:start + WIDTH] for v in members).values())
            rank = (residual, body, offset, start)
            if best is None or rank < best:
                best = rank
        remaining, body, offset, start = best
        rows.append(dict(start=start, body=body, offset=offset, split_pairs=baseline - remaining,
                         remaining_pairs=remaining))
        selected.append(start)
    return selected, rows


def sampler_for_dose(independent):
    sampler = new_sampler(independent)
    previous = load(manifest('landscape_sealed'))
    disclosed = load(manifest('disclosures'))['inputs']
    for number, path in sorted(previous['scores'].items(), key=lambda row: int(row[0])):
        saved = checked(path)
        item = checked(disclosed[number])
        seen = set()
        for label in ('unmatched_split', 'singleton'):
            location = saved['starts'][label]
            if location not in seen:
                seen.add(location)
                other, places = make_controls(item, location, int(number), sampler)
                assert other == saved['alternatives'][label]['input'] and places == saved['alternatives'][label]['positions']
    return sampler


def extend_nulls(item, starts, packet, sampler):
    vectors = list(map(bytes.fromhex, item['vectors']))
    hidden = [s for s in item['sites'] if item['mapping'][s] < 0]
    names = item['hidden_names'][:]
    rng('unrelated-chart', GENRE, packet).shuffle(names)
    inverse = {n: s for s, n in enumerate(item['mapping']) if n >= 0}
    inverse.update(zip(names, hidden))
    other = list(item['unrelated'])
    shuffles = list(item['shuffles'])
    positions = []
    for start in starts[len(item['starts']):]:
        raw = sorted({v[start:start + WIDTH] for v in vectors})
        places, text = sampler.draw([WIDTH] * len(raw), rng(f'dose-unrelated-{start}', GENRE, packet))
        positions.extend(places)
        if text is None:
            return None, positions
        other.append({key.hex(): encode_source([line], ALPHABET, inverse).hex() for key, line in zip(raw, text)})
        shuffle = list(range(WIDTH))
        rng(f'dose-shuffled-{start}', GENRE, packet).shuffle(shuffle)
        shuffles.append(shuffle)
    return dict(item, starts=starts, unrelated=other, shuffles=shuffles), positions


def score_doses(item, model, deadline, independent=False):
    vectors = list(map(bytes.fromhex, item['vectors']))
    charts = naming_menu(item)[1] if independent else tables_for(item)[1]
    candidates = {'intact': range(len(vectors)), 'representative': item['representatives']}
    held = held_cells(item['starts'])
    packets = [tuple(v[s:s + WIDTH] for s in item['starts']) for v in vectors]
    result = {}
    for condition in CONDITIONS:
        cache, tables = {}, {}
        grids = {n: [] for n in DOSES}
        for index, packet in enumerate(packets):
            if index % 16 == 0:
                check(deadline)
            evidence = []
            for i, crop in enumerate(packet):
                if condition == 'unrelated':
                    crop = bytes.fromhex(item['unrelated'][i][crop.hex()])
                elif condition == 'shuffled':
                    crop = bytes(crop[j] for j in item['shuffles'][i])
                if crop not in cache:
                    cache[crop] = literal_scores(crop, charts, model) if independent else full_scores(crop, charts, model)
                evidence.append(crop)
            for n in DOSES:
                key = tuple(evidence[:n])
                if key not in tables:
                    tables[key] = [fsum(values) / n for values in zip(*(cache[crop] for crop in key))]
                grids[n].append(tables[key])
        result[condition] = {str(n): dict(grid=grids[n], picks={name: winner_forecast(
            grids[n], indices, vectors, charts, held, independent) for name, indices in candidates.items()}) for n in DOSES}
    return result


def bit_indices(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def cover_sets(vectors, truth, first, independent=False):
    aliases = [v for v in vectors if v != truth and v[first:first + WIDTH] == truth[first:first + WIDTH]]
    options = [start for _, _, start in WINDOWS if disjoint(start, first)]
    if independent:
        changes = [tuple(p for p, (a, b) in enumerate(zip(v, truth)) if a != b) for v in aliases]
        targets = [sum(1 << i for i, s in enumerate(options) if any(s <= p < s + WIDTH for p in diff))
                   for diff in changes]
    else:
        targets = [sum(1 << i for i, s in enumerate(options) if v[s:s + WIDTH] != truth[s:s + WIDTH])
                   for v in aliases]
    return options, targets


def popcount(value):
    return bin(value).count('1')


def lower_certificate(targets):
    taken = 0
    witness = []
    for i, target in sorted(enumerate(targets), key=lambda row: (popcount(row[1]), row[0])):
        if not taken & target:
            taken |= target
            witness.append(i)
    assert all(not targets[a] & targets[b] for i, a in enumerate(witness) for b in witness[:i])
    return witness


def cover_search(options, targets, lower, deadline):
    compatible = [sum(1 << j for j, b in enumerate(options) if disjoint(a, b)) for a in options]
    covers = [0] * len(options)
    for i, target in enumerate(targets):
        for j in bit_indices(target):
            covers[j] |= 1 << i
    all_targets = (1 << len(targets)) - 1
    all_options = (1 << len(options)) - 1
    tried = 0
    for n in range(lower, 8):
        dead = set()

        def visit(remaining, allowed, slots):
            nonlocal tried
            tried += 1
            if tried % 128 == 0:
                check(deadline)
            if not remaining:
                return ()
            if not slots or (remaining, allowed, slots) in dead:
                return None
            live = [targets[i] & allowed for i in bit_indices(remaining)]
            fewest = min(live, key=popcount)
            if not fewest:
                return None
            # Distinct unfulfilled targets with no common usable crop require
            # distinct slots, even before testing overlap between crops.
            if len(lower_certificate(live)) > slots:
                return None
            order = sorted(bit_indices(fewest), key=lambda index: (-popcount(covers[index] & remaining), index))
            for option in order:
                continuation = visit(remaining & ~covers[option], allowed & compatible[option], slots - 1)
                if continuation is not None:
                    return (option, *continuation)
            dead.add((remaining, allowed, slots))
            return None

        try:
            found = visit(all_targets, all_options, n)
            check(deadline)
        except Cap:
            return dict(status='UNKNOWN', proven_lower=n, nodes=tried)
        if found is not None:
            assert all(any(target & (1 << i) for i in found) for target in targets)
            assert all(disjoint(options[a], options[b]) for i, a in enumerate(found) for b in found[:i])
            return dict(status='minimum', proven_lower=n, witness=[options[i] for i in found], nodes=tried)
    return dict(status='beyond-seven', proven_lower=max(lower, 8), nodes=tried)


def bound(vectors, truth, first, deadline):
    started = cpu()
    options, targets = cover_sets(vectors, truth, first)
    assert (options, targets) == cover_sets(vectors, truth, first, independent=True)
    if 0 in targets:
        return dict(status='uncoverable', aliases=len(targets), uncovered=targets.count(0))
    certificate = lower_certificate(targets)
    outcome = cover_search(options, targets, len(certificate), min(deadline, started + 60))
    if 'witness' in outcome:
        starts = [first, *outcome['witness']]
        gold = tuple(truth[s:s + WIDTH] for s in starts)
        assert sum(tuple(vector[s:s + WIDTH] for s in starts) == gold for vector in vectors) == 1
    return dict(outcome, aliases=len(targets), packing_lower=len(certificate), packing_indices=certificate,
                cpu_seconds=cpu() - started)


def score_stage():
    protocol = BULK / 'dose_protocol.md'
    protocol.write_bytes(NOTE.read_bytes())
    frozen = write_manifest('dose_freeze', source=pin(Path(__file__)), protocol=pin(protocol),
                            parent=pin(manifest('landscape_sealed')), prior=pin(RESULTS / 'landscape.json'))
    mdl = Tetragrams(training_text(), ALPHABET)
    sampler = sampler_for_dose(False)
    source = load(manifest('disclosures'))['inputs']
    previous = load(RESULTS / 'landscape.json')['rows']
    forecasts, rows = {}, []
    start = time.monotonic()
    for prior in previous:
        row = dict(packet=prior['packet'], status=prior['status'], cpu=prior['cpu'])
        rows.append(row)
        number = row['packet']
        key = str(number)
        if 'replay' not in prior:
            continue
        original = checked(source[key])

        def work(deadline):
            vectors = list(map(bytes.fromhex, original['vectors']))
            starts, trace = donor_design(vectors, original['starts'], deadline)
            item, positions = extend_nulls(original, starts, number, sampler)
            score = score_doses(item, mdl, deadline) if item else None
            return dict(item=item, starts=starts, geometry=trace, positions=positions, score=score)

        out = undertake(row, 'dose_score', work)
        if out is not None:
            forecasts[key] = save(number, 'dose', out)
        print('dose score', number, row['status'], round(row['cpu']['dose_score'], 3), flush=True)
    stage = write_manifest('dose_sealed', freeze=frozen, rows=rows, forecasts=forecasts, wall_seconds=time.monotonic()-start)
    print(stage['sha256'], flush=True)


def interpret(item, score, replay, answer, deadline):
    vectors = list(map(bytes.fromhex, item['vectors']))
    truth = bytes.fromhex(answer['truth'])
    ring, key = answer['ring'], answer['key']
    charts = naming_menu(item)[1]
    true_v = vectors.index(truth) if truth in vectors else None
    true_n, = (i for i, m in enumerate(charts) if all(m[s] == ring['lambda_'][s] for s in item['sites']))
    actual = bytes(ring['lambda_'][truth[i]] for i in held_cells(item['starts']))
    result = {}
    tol = 0.0
    verified = 0
    chosen = set()
    for tag, n in product(CONDITIONS, map(str, DOSES)):
        a, b = score[tag][n], replay[tag][n]
        assert len(a['grid']) == len(b['grid']) == len(vectors)
        tol = max(tol, max(abs(x - y) for orig, alt in zip(a['grid'], b['grid']) for x, y in zip(orig, alt)))
        verified += len(vectors) * 120
        arms = result.setdefault(tag, {}).setdefault(n, {})
        for menu in MENUS:
            x, y = a['picks'][menu], b['picks'][menu]
            assert x['winners'] == y['winners'] and x['consensus'] == y['consensus'] and abs(x['best'] - y['best']) < TOL
            winners = x['winners']
            chosen.update(map(tuple, winners))
            calls = bytes.fromhex(x['consensus'])
            assert len(calls) == len(actual)
            arms[menu] = dict(exact=winners == [[true_v, true_n]], true_in_tie=[true_v, true_n] in winners,
                              correct=sum(a == b for a, b in zip(calls, actual)), cells=len(actual),
                              winners=len(winners), names=all(n == true_n for _, n in winners))
    assert tol < TOL
    cipher = [[FRAME, *body] for body in answer['cipher']]
    for v, n in sorted(chosen):
        if v % 16 == 0:
            check(deadline)
        chart = charts[n]
        new_order = sorted(item['sites'], key=chart.__getitem__)
        old_names = [ring['lambda_'][s] for s in new_order]
        renamed = dict(key, read=[key['read'][i] for i in old_names],
                       transpositions=[key['transpositions'][i] for i in old_names])
        new_ring = dict(ring, lambda_=[chart.get(i, -1) for i in range(83)])
        assert physical(renamed, new_ring, vectors[v], answer['retained_witnesses'][v]) == cipher
    return dict(results=result, independent_max_error=tol, independent_entries=verified, named_replays=len(chosen))


def audit_stage(digest):
    start = time.monotonic()
    sealed = open_manifest('dose_sealed', digest)
    assert checked(sealed['freeze'])['source'] == pin(Path(__file__))
    prepared = load(manifest('disclosures'))
    answers = open_manifest('evaluator', prepared['evaluator_commitment'])['answers']
    old_scores = load(manifest('sealed'))['forecasts']
    sampler = sampler_for_dose(True)
    model = Literal(training_text(independent=True))
    rows = sealed['rows']
    for row in rows:
        number = row['packet']
        key = str(number)
        if key not in sealed['forecasts']:
            continue
        saved = checked(sealed['forecasts'][key])
        original = checked(prepared['inputs'][key])
        answer = checked(answers[key])

        def work(deadline):
            vectors = list(map(bytes.fromhex, original['vectors']))
            starts, trace = donor_design(vectors, original['starts'], deadline, independent=True)
            assert starts == saved['starts'] and trace == saved['geometry']
            item, positions = extend_nulls(original, starts, number, sampler)
            assert item == saved['item'] and positions == saved['positions']
            output = dict(starts=starts, trace=trace, new_control_positions=len(positions))
            if item is not None:
                original_scored = checked(old_scores[key])
                for tag, menu in product(CONDITIONS, MENUS):
                    assert original_scored['picks'][tag]['full'][menu]['winners'] == saved['score'][tag]['2']['picks'][menu]['winners']
                replay = score_doses(item, model, deadline, independent=True)
                output.update(interpret(item, saved['score'], replay, answer, deadline))
            truth = bytes.fromhex(answer['truth'])
            if truth in vectors:
                output['cover_bound'] = bound(vectors, truth, starts[0], deadline)
                for n in DOSES:
                    complement = tuple(truth[s:s + WIDTH] for s in starts[:n])
                    output.setdefault('raw_aliases', {})[str(n)] = sum(
                        tuple(v[s:s + WIDTH] for s in starts[:n]) == complement for v in vectors)
            return output

        out = undertake(row, 'dose_replay', work)
        if out is not None:
            row['replay'] = out
        print('dose replay', number, row['status'], round(row['cpu']['dose_replay'], 3), flush=True)
    dump(RESULTS / 'dose.json', dict(rows=rows, seal=pin(manifest('dose_sealed')), replay_wall_seconds=time.monotonic()-start,
                                   score_wall_seconds=sealed['wall_seconds']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['score', 'audit'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'score':
        score_stage()
    elif args.digest:
        audit_stage(args.digest)
    else:
        parser.error('the dose score seal digest is required')
