"""Exhaust the fixed first menu's legal second placements and test two blind selectors."""

import argparse
from collections import Counter, defaultdict
from itertools import product
from math import fsum
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, BULK, GENRE, NOTE, RESULTS, ROOT, WIDTH, check, encode_source, load,
    controls, ordered_vectors, pin, rng, samplers, second_crop, training_text, undertake,
)
from audit import literal_scores
from check380 import named_replay
from coverage import block_fingerprint
from design import fingerprint
from packets import dump
from rank import MENUS, audit_decision, decision, grading, training
from replay import naming_menu
from score import tables_for
from scoring import full_scores
from common import TOL

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, write_manifest
from W380.capacity import grams, starts_after

VARIANTS = ('unmatched_split', 'singleton')


def first_groups(item, independent=False):
    start = item['starts'][0]
    vectors = list(map(bytes.fromhex, item['vectors']))
    groups = defaultdict(list)
    form = block_fingerprint if independent else fingerprint
    for vector in vectors:
        groups[form(vector[start:start + WIDTH])].append(vector)
    group_order = [form(vectors[i][start:start + WIDTH]) for i in item['representatives']]
    assert len(set(group_order)) == len(group_order) == len(groups) == 10
    return dict(start=start, groups=[tuple(groups[key]) for key in group_order])


def unique_score_rows(pairs, scores, entrants, independent):
    rows = [(scores[pair], members) for pair, members in pairs.items() if pair in entrants]
    accepted = entrants.get(None)
    if independent:
        maximum = -min(-peak for (peak, _), _ in rows)
        winners = sorted([v, chart] for (_, scores), members in rows for chart, score in scores
                         for v in members if maximum - score <= TOL and (accepted is None or v in accepted))
    else:
        maximum = max(peak for (peak, _), _ in rows)
        winners = [[v, chart] for (_, ranking), members in rows for chart, score in ranking
                   if maximum - score <= TOL for v in members if accepted is None or v in accepted]
        winners.sort()
    return winners


def placement_grid(item, model, deadline, independent=False):
    vectors = list(map(bytes.fromhex, item['vectors']))
    representatives = set(item['representatives'])
    hidden, tables = naming_menu(item) if independent else tables_for(item)
    assert len(tables) == 120
    first = item['starts'][0]
    initial = [vec[first:first + WIDTH] for vec in vectors]
    row_scores, pool_scores, profiles, signatures = {}, {}, {}, {}
    result = {}
    selection = None
    for body, offset, start in starts_after(first):
        if offset == 0:
            check(deadline)
        pairs = defaultdict(list)
        for i, vector in enumerate(vectors):
            pairs[initial[i], vector[start:start + WIDTH]].append(i)
        rep_pairs = {pair for pair, members in pairs.items() if any(v in representatives for v in members)}
        crop_profiles = set()
        histograms = Counter()
        for pair, members in pairs.items():
            if pair[1] not in profiles:
                if independent:
                    counts = Counter(pair[1])
                    profiles[pair[1]] = tuple(sorted(counts[s] for s in hidden))
                else:
                    profiles[pair[1]] = tuple(sorted(pair[1].count(s) for s in hidden))
            crop_profiles.add(profiles[pair[1]])
            if pair not in signatures:
                if independent:
                    signatures[pair] = tuple(sorted(Counter(grams(pair[0]) + grams(pair[1])).items()))
                else:
                    signatures[pair] = tuple(sorted(grams(pair[0]) + grams(pair[1])))
            histograms[signatures[pair]] += len(members)
            if pair in pool_scores:
                continue
            for crop in pair:
                if crop not in row_scores:
                    row_scores[crop] = (literal_scores(crop, tables, model) if independent
                                        else full_scores(crop, tables, model))
            if independent:
                values = [fsum(values) / 2 for values in zip(*(row_scores[crop] for crop in pair))]
            else:
                values = [(a + b) * .5 for a, b in zip(row_scores[pair[0]], row_scores[pair[1]])]
            peak = max(values)
            pool_scores[pair] = peak, [(j, v) for j, v in enumerate(values) if peak - v <= TOL]
        uniques = sum(n == 1 for n in histograms.values())
        rank = (-uniques, -len(histograms), body, offset, start)
        if selection is None or rank < selection:
            selection = rank
        intact = unique_score_rows(pairs, pool_scores, pairs, independent)
        options = dict.fromkeys(rep_pairs)
        options[None] = representatives
        reps = unique_score_rows(pairs, pool_scores, options, independent)
        result[str(start)] = dict(matched=len(crop_profiles) == 1, intact=intact, representative=reps,
                                  singleton=uniques, signatures=len(histograms))
    return dict(independent=independent, singleton_start=selection[-1], rows=result,
                distinct_pooled_donors=len(pool_scores))


def new_sampler(independent=False):
    prepared = load(manifest('disclosures'))
    _, sampler = samplers(independent)
    for key, entry in sorted(prepared['inputs'].items(), key=lambda row: int(row[0])):
        item = checked(entry)
        if 'unrelated' not in item:
            continue
        vectors = list(map(bytes.fromhex, item['vectors']))
        hidden = [s for s in item['sites'] if item['mapping'][s] < 0]
        _, nulls = controls(vectors, item['starts'], item['mapping'], hidden, item['hidden_names'], sampler, int(key))
        assert nulls is not None and all(item[label] == value for label, value in nulls.items())
    return sampler


def make_controls(item, start, packet_number, sampler):
    if start == item['starts'][1]:
        return item, []
    second = sorted({bytes.fromhex(v)[start:start + WIDTH] for v in item['vectors']})
    hidden = [s for s in item['sites'] if item['mapping'][s] < 0]
    names = item['hidden_names'][:]
    rng('unrelated-chart', GENRE, packet_number).shuffle(names)
    inverse = {name: s for s, name in enumerate(item['mapping']) if name >= 0}
    inverse.update(zip(names, hidden))
    positions, text = sampler.draw([WIDTH] * len(second), rng(f'landscape-unrelated-{start}', GENRE, packet_number))
    if text is None:
        return None, positions
    changed = {raw.hex(): encode_source([line], ALPHABET, inverse).hex() for raw, line in zip(second, text)}
    shuffle = list(range(WIDTH))
    rng(f'landscape-shuffled-{start}', GENRE, packet_number).shuffle(shuffle)
    return dict(item, starts=[item['starts'][0], start], unrelated=[item['unrelated'][0], changed],
                shuffles=[item['shuffles'][0], shuffle]), positions


def score_stage():
    begun = time.monotonic()
    protocol = BULK / 'landscape_protocol.md'
    protocol.write_bytes(NOTE.read_bytes())
    frozen = write_manifest('landscape_freeze', source=pin(Path(__file__)), protocol=pin(protocol),
                            parent=pin(manifest('sealed')), prior=pin(RESULTS / 'capacity.json'))
    model, matrix = training(training_text())
    disclosures = load(manifest('disclosures'))
    sampler = new_sampler()
    earlier = load(RESULTS / 'capacity.json')['rows']
    scores, stages = {}, []
    for previous in earlier:
        number = previous['packet']
        key = str(number)
        stage = dict(packet=number, status=previous['status'], cpu=previous['cpu'])
        stages.append(stage)
        if previous['status'] != 'ready':
            continue
        item = checked(disclosures['inputs'][key])
        hidden = frozenset(s for s in item['sites'] if item['mapping'][s] < 0)

        def work(deadline):
            groups = first_groups(item)
            assert ordered_vectors(groups) == list(map(bytes.fromhex, item['vectors']))
            scan = placement_grid(item, model, deadline)
            base = scan['rows'][str(item['starts'][1])]
            assert base['matched']
            split = second_crop(groups, hidden, deadline, match=False)
            blinded = {'unmatched_split': split['start'], 'singleton': scan['singleton_start']}
            output, done = {}, {}
            for label, start in blinded.items():
                if start not in done:
                    alt, positions = make_controls(item, start, number, sampler)
                    done[start] = dict(input=alt, positions=positions,
                                       report=decision(alt, model, matrix) if alt is not None else None)
                output[label] = done[start]
            return dict(scan=scan, alternatives=output, split=split, starts=blinded, base_start=item['starts'][1])

        outcome = undertake(stage, 'landscape_score', work)
        if outcome is not None:
            scores[key] = save(number, 'landscape', outcome)
        print('placement score', number, stage['status'], round(stage['cpu']['landscape_score'], 3), flush=True)
    record = write_manifest('landscape_sealed', freeze=frozen, rows=stages, scores=scores,
                            wall_seconds=time.monotonic() - begun)
    print(record['sha256'], flush=True)


def grid_grades(scan, gold):
    totals = {mode: dict(n=0, intact=0, representative=0, intact_group=0, representative_group=0)
              for mode in ('matched', 'any')}
    for row in scan['rows'].values():
        for mode, counts in totals.items():
            if mode == 'matched' and not row['matched']:
                continue
            counts['n'] += 1
            for menu in MENUS:
                counts[menu] += row[menu] == [gold]
    return totals


def audit_stage(digest):
    begun = time.monotonic()
    sealed = open_manifest('landscape_sealed', digest)
    frozen = checked(sealed['freeze'])
    assert pin(Path(__file__)) == frozen['source']
    prepared = load(manifest('disclosures'))
    answers = open_manifest('evaluator', prepared['evaluator_commitment'])['answers']
    parent = checked(frozen['parent'])['forecasts']
    scorer, basis, _ = training(training_text(independent=True), independent=True)
    sampler = new_sampler(independent=True)
    rows = sealed['rows']
    for row in rows:
        key = str(row['packet'])
        if key not in sealed['scores']:
            continue
        score = checked(sealed['scores'][key])
        item = checked(prepared['inputs'][key])
        expected = checked(answers[key])
        primary = checked(parent[key])
        hidden, exhaustive = naming_menu(item)
        sites = item['sites']
        truth_chart, = (i for i, chart in enumerate(exhaustive) if all(chart[s] == expected['ring']['lambda_'][s] for s in sites))
        truth_vector = item['vectors'].index(expected['truth']) if expected['truth'] in item['vectors'] else None
        gold = [truth_vector, truth_chart]

        def work(deadline):
            replay = placement_grid(item, scorer, deadline, independent=True)
            assert replay['singleton_start'] == score['scan']['singleton_start']
            assert replay['rows'] == score['scan']['rows']
            groups = first_groups(item, independent=True)
            split = second_crop(groups, frozenset(hidden), deadline, independent=True, match=False)
            split['profiles'] = list(map(list, split['profiles']))
            assert split == score['split']
            raw_truth = bytes.fromhex(expected['truth'])
            truth_group = set()
            for group in groups['groups']:
                if raw_truth in group:
                    truth_group = {item['vectors'].index(v.hex()) for v in group}
                    break
            base = replay['rows'][str(item['starts'][1])]
            assert all(base[menu] == primary['picks']['main']['full'][menu]['winners'] for menu in MENUS)
            totals = grid_grades(replay, gold)
            for mode, counts in totals.items():
                view = (r for r in replay['rows'].values() if mode == 'any' or r['matched'])
                for r in view:
                    for menu in MENUS:
                        counts[f'{menu}_group'] += all(v in truth_group for v, _ in r[menu])
            checked_alts = {}
            for label in VARIANTS:
                start = score['starts'][label]
                if start in checked_alts:
                    continue
                alternative = score['alternatives'][label]
                alt, positions = make_controls(item, start, row['packet'], sampler)
                assert alt == alternative['input'] and positions == alternative['positions']
                if alt is None:
                    checked_alts[start] = dict(status='control-source-cap')
                    continue
                report = alternative['report']
                numerical = audit_decision(alt, report, scorer, basis)
                assert all(report['picks']['main']['full'][menu]['winners'] == replay['rows'][str(start)][menu]
                           for menu in MENUS)
                replays = named_replay(alt, expected, report, list(map(bytes.fromhex, alt['vectors'])), deadline)
                grade = grading(alt, expected, report)
                checked_alts[start] = dict(status='verified', grade=grade, positions=len(positions),
                                           named_replays=replays, **numerical)
            return dict(totals=totals, score_classes=replay['distinct_pooled_donors'],
                        original_singletons=base['singleton'], original_start=item['starts'][1],
                        split=split, starts=score['starts'],
                        alternatives={label: checked_alts[score['starts'][label]] for label in VARIANTS})

        out = undertake(row, 'landscape_replay', work)
        if out is not None:
            row['replay'] = out
        print('placement replay', key, row['status'], round(row['cpu']['landscape_replay'], 3), flush=True)
    dump(RESULTS / 'landscape.json', dict(rows=rows, seal=pin(manifest('landscape_sealed')),
                                        wall_seconds=time.monotonic() - begun,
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
        parser.error('the placement score seal digest is required')
