"""Reopen the compact certificates and replay every live decision from CSV."""

import argparse
import base64
from collections import Counter
import json
from time import process_time
import zlib

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, TARGET, eye_models, save
from active import Projection, verifiable as active_replay
from domains import verify_domains
from final_pair import verify as check_final_pair
from hybrid import verify as check_hybrid
from integer_lift import check_even, check_lift
from intersection import CATALOGUES, alternate_words, datasets
from panels import filtered as panel_mask
from path_closure import check_closure
from quadratic import check_projection
from replay import rebuild, replay
from reset_graph import eye_inputs, replay_incidence
from sensitivity import incidence_words
from side_reset import side_model, verify as check_side
from small_panels import models as shared_panel_models
from short_proof import check_small_proof
from torsion import verify as check_torsion


def read(name):
    return json.loads((RESULTS / f'{name}.json').read_text())


def unpack(text):
    return json.loads(zlib.decompress(base64.b85decode(text)))


def short_json(item):
    return {**item, 'links': [(tuple(a), tuple(b)) for a, b in item['links']]}


def decode_witness(item):
    result = {**item, 'coordinates': {int(k): v for k, v in item['coordinates'].items()}}
    if 'moves' in item:
        result['moves'] = {int(k): v for k, v in result['moves'].items()}
    return result


def decode_result(item):
    if 'witness' in item:
        item = {**item, 'witness': decode_witness(item['witness'])}
    if 'encoded_proof' in item:
        item = {**item, 'proof': unpack(item['encoded_proof'])}
    return item


def run(catalogue):
    started = process_time()
    suffixes = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_cubic', '_torsion',
                '_minimum', '_domains', '_sparse_controls', '_hybrid', '_panels', '_side_reset')
    earlier = {suffix: read(catalogue + suffix) for suffix in suffixes
               if (RESULTS / f'{catalogue}{suffix}.json').exists()}
    used = sum(receipt['cpu_seconds'] for receipt in earlier.values())
    if catalogue in CATALOGUES:
        used += sum(read(stem)['cpu_seconds'] for stem in ('intersection', 'intersection_torsion',
                                                         'intersection_panels', 'intersection_audit'))
    assert used < CATALOGUE_CPU - 4
    _, csv = eye_inputs()
    primary, model, graph, patterns, _ = eye_models(catalogue)
    columns = replay_incidence(csv, patterns, 'all', TARGET, False)
    stats = Counter()
    records = earlier['']
    phases = ('relaxation', 'full')
    for phase in phases:
        if phase in records:
            outcome = decode_result(records[phase])
            check = replay(model, outcome, phase == 'full')
            assert check == outcome['replay']
            stats[f'primary_{outcome["status"]}'] += 1
    ratios = earlier['_paths']
    assert check_closure(model, ratios['closure']) == ratios['replay']
    stats['path_stage'] += 1

    def reduced(dropped, anchor=False):
        names = {p.signature for p in patterns}
        retain = names - {patterns[i].signature for i in dropped}
        words, links = incidence_words(model.rows, columns, retain, anchor)
        assert links.keys() <= graph.edges.keys()
        return rebuild(words, model.rows, model.prime), links

    if '_short' in earlier:
        proof = short_json(earlier['_short']['proof'])
        assert check_small_proof(model, proof, columns.origins) == earlier['_short']['replay']
        stats['short_leaves'] += earlier['_short']['replay']['leaves']
        lifted = earlier['_integer']
        assert check_lift(model, proof['proof'], lifted['proof']) == lifted['multipliers']
        for item in lifted['even_core'].values():
            assert check_even(model, proof['links'], decode_witness(item['witness'])) == item['independent_replay']
            stats['even_core_witness'] += 1
        sensitivity = earlier['_sensitivity']
        payload = unpack(sensitivity['proof_entries'])
        assert len(payload) == len(sensitivity['states']) == sensitivity['declared_masks']
        for (dropped, anchor, decided, count, _), details in zip(sensitivity['states'], payload):
            m, links = reduced(dropped, anchor)
            assert count == len(links) and details['status'] == decided
            if details.get('existing_short_proof'):
                assert check_small_proof(model, proof, lambda a, b: links.get((a, b), set())) == details['replay']
            else:
                result = replay(m, decode_result(details), False)
                assert result == details.get('replay')
            stats[f'sensitivity_{decided}'] += 1
    for entry in earlier['_quadratic']['results']:
        m = reduced(entry['scope'])[0] if entry['scope'] else model
        result = entry['projection']
        assert check_projection(m, result) == result['replay']
        stats[f'quadratic_{result["status"]}'] += 1
    if '_torsion' in earlier:
        for result in earlier['_torsion']['arms']:
            m = reduced([], True)[0] if result['repeat_anchors_only'] else model
            assert check_torsion(m, result) == result['replay']
            stats[f'torsion_{result["status"]}'] += 1
    for entry in earlier['_minimum']['candidates']:
        small = short_json(entry['proof'])
        assert entry['minimum_links'] == len(small['links'])
        assert check_small_proof(model, small, columns.origins) == entry['replay']
        stats['minimum_witness'] += 1
    if '_domains' in earlier:
        domains = earlier['_domains']
        m = reduced(domains['dropped'])[0] if domains['dropped'] else model
        result = decode_result(domains['result'])
        assert verify_domains(m, result) == result['replay']
        if domains['full_fixed_chart'] and domains['full_fixed_chart']['status'] == 'FEASIBLE':
            full = decode_result(domains['full_fixed_chart'])
            assert replay(m, full, True) == full['physical_replay']
            stats['full_witness'] += 1
        for case in domains['smaller_scopes']:
            assert verify_domains(reduced(case['scope'])[0], result) == case['verified_unsigned']
        stats[f'domains_{result["status"]}'] += 1
    if '_hybrid' in earlier:
        data = earlier['_hybrid']
        m = reduced(data['dropped'])[0]
        result = data['projection']
        if data['replay'] is not None:
            tree = {**result, 'tree': unpack(result['encoded_proof'])}
            assert check_hybrid(m, tree) == data['replay']
        stats[f'hybrid_{result["status"]}'] += 1
    if '_panels' in earlier:
        data = earlier['_panels']
        payload = unpack(data['proof_entries'])
        assert len(payload) == len(data['masks']) == data['declared_masks']
        for (dropped, status, count, cards, _), result in zip(data['masks'], payload):
            _, m, links = panel_mask(primary, model, graph.edges, columns, dropped)
            assert len(m.cards) == cards and links == count and status == result['status']
            assert replay(m, decode_result(result), False) == result.get('replay')
            stats[f'panel_{status}'] += 1
    if '_side_reset' in earlier:
        for arm in earlier['_side_reset']['scopes']:
            data = reduced([], arm['anchors_only'])[0]
            side = side_model(data.words, data.rows, data.prime, independent=True)
            assert tuple(map(len, side.groups)) == tuple(arm['inventories'])
            assert len(side.clauses) == arm['raw_clauses']
            assert check_side(side, arm['result']) == arm['replay']
            stats[f'side_{arm["result"]["status"]}'] += 1
    elapsed = process_time() - started
    assert elapsed + used < CATALOGUE_CPU
    save(f'{catalogue}_audit', {'catalogue': catalogue, 'replayed': stats,
                                'cpu_seconds': elapsed, 'cumulative_cpu_seconds': elapsed + used})
    print(catalogue, dict(stats), elapsed, elapsed + used)


def shared():
    started = process_time()
    sample, routes, backups = datasets()
    common = set(backups[0]) & set(backups[1])
    overlap = read('intersection')
    verified = []
    for arm in overlap['scopes']:
        strict = arm['identical_source_required']
        links = {pair for pair in common if backups[0][pair] & backups[1][pair]} if strict else common
        m = rebuild(alternate_words(sample[1], links), sample[1], 83)
        assert len(links) == arm['original_links']
        assert replay(m, decode_result(arm['unsigned']), False) == arm['unsigned']['replay']
        proof = short_json(arm['core'])
        assert set(proof['links']) <= links
        witness = {(tuple(a), tuple(b)): [set(map(tuple, x)), set(map(tuple, y))]
                   for a, b, x, y in arm['provenance']}
        assert set(witness) == set(proof['links'])
        assert all(witness[pair] == [route[pair] for route in backups] for pair in proof['links'])
        sources = lambda a, b: (set.intersection if strict else set.union)(*witness[a, b])
        assert check_small_proof(m, proof, sources) == arm['core_replay']
        assert check_lift(m, proof['proof'], arm['integer']) == arm['multipliers']
        verified.append(arm['core_replay']['leaves'])
        if strict:
            data = read('intersection_torsion')
            assert data['strict_shared_links'] == len(links)
            assert check_torsion(m, data['integer']) == data['replay']
    localized = read('intersection_panels')
    checked_sizes = Counter()
    proofs = unpack(localized['proof_entries'])
    assert len(proofs) == len(localized['masks'])
    for (kept, count, status), result in zip(localized['masks'], proofs):
        _, m, links = shared_panel_models(sample, routes, backups, kept)
        assert len(links) == count and status == result['status']
        assert replay(m, decode_result(result), False) == result.get('replay')
        if 'core' in result:
            small = short_json(result['core'])
            assert check_small_proof(m, small, lambda a, b: backups[0][a, b] & backups[1][a, b]) == result['local_core_replay']
        checked_sizes[status] += 1
    cpu = process_time() - started
    save('intersection_audit', {'replayed_leaves': verified, 'localized_replay': checked_sizes, 'cpu_seconds': cpu})
    print('intersection', verified, cpu)


def smaller():
    started = process_time()
    sample, routes, backups = datasets()
    receipt = read('intersection_smaller_panels')
    traces = unpack(receipt['proof_entries'])
    assert len(traces) == len(receipt['masks']) == receipt['declared_scopes']
    checked = Counter()
    for (kept, count, unsigned, full), case in zip(receipt['masks'], traces):
        _, m, links = shared_panel_models(sample, routes, backups, kept)
        assert len(links) == count and case['unsigned']['status'] == unsigned
        outcome = decode_result(case['unsigned'])
        assert replay(m, outcome, False) == outcome['replay']
        checked[f'unsigned_{unsigned}'] += 1
        if full == 'FEASIBLE':
            witness = decode_result(case['full'])
            assert replay(m, witness, True) == witness['physical_replay']
            checked['physical_completions'] += 1
    spent = process_time() - started
    save('intersection_smaller_panels_audit', {'replayed': checked, 'cpu_seconds': spent})
    print('smaller panels', dict(checked), spent)


def active():
    started = process_time()
    sample, routes, backups = datasets()
    prior = read('intersection_smaller_panels')
    open_pairs = {tuple(scope) for scope, _, status, _ in prior['masks'] if status == 'UNKNOWN' and len(scope) == 2}
    receipt = read('intersection_active')
    cases = unpack(receipt['results'])
    assert len(open_pairs) == receipt['scopes']
    checked = Counter()
    observed = set()
    for data in cases:
        scope = tuple(data['scope'])
        assert scope in open_pairs and scope not in observed
        observed.add(scope)
        _, m, links = shared_panel_models(sample, routes, backups, scope)
        assert data['links'] == len(links) and data['observed_names'] == len(m.cards)
        projected = Projection(m, True)
        assert len(projected.cards) == data['active_names']
        result = decode_result(data['result'])
        checked_result, chart = active_replay(projected, result, data['engine'])
        assert checked_result == data['replay']
        assert chart == (decode_witness(data['completed_chart']) if data['completed_chart'] is not None else None)
        checked[result['status']] += 1
        if data['full'] and data['full']['status'] == 'FEASIBLE':
            full = decode_result(data['full'])
            assert replay(m, full, True) == full['physical_replay']
            checked['physical_completions'] += 1
    spent = process_time() - started
    save('intersection_active_audit', {'replayed': checked, 'cpu_seconds': spent})
    print('active projection', dict(checked), spent)


def last_pair():
    started = process_time()
    sample, routes, backups = datasets()
    receipt = read('intersection_final_pair')
    _, m, links = shared_panel_models(sample, routes, backups, receipt['panels'])
    projection = Projection(m, independent=True, full=True)
    assert len(links) == receipt['links'] and len(m.cards) == receipt['observed_names']
    assert len(projection.cards) == receipt['active_names']
    checked = check_final_pair(projection, decode_result(receipt['result']))
    assert checked == receipt['replay']
    spent = process_time() - started
    save('intersection_final_pair_audit', {'status': receipt['result']['status'],
                                           'checked': checked, 'cpu_seconds': spent})
    print('final pair', receipt['result']['status'], checked, spent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('intersection', 'smaller', 'active', 'last-pair', *RECIPES))
    name = parser.parse_args().stage
    if name == 'intersection':
        shared()
    elif name == 'smaller':
        smaller()
    elif name == 'active':
        active()
    elif name == 'last-pair':
        last_pair()
    else:
        run(name)


if __name__ == '__main__':
    main()
