"""Check unsigned feasibility under retained masks of original patterns."""

import argparse
import base64
from collections import Counter, defaultdict
from itertools import combinations
import json
from time import process_time
import zlib

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached
from model import Model
from replay import rebuild, replay
from reset_graph import action_words, build_graph, eye_inputs, replay_incidence
from short_proof import check_small_proof
from solve import search


EXTENDED = ('september_100_3', 'constructive_100_2')


def cell_index(cell):
    p, t = cell
    return p * 1000 + t


def union_words(rows, links):
    parent = {}

    def root(cell):
        while parent.get(cell, cell) != cell:
            ancestor = parent[cell]
            parent[cell] = parent.get(ancestor, ancestor)
            cell = parent[cell]
        return cell

    for a, b in links:
        x, y = sorted((root(a), root(b)))
        parent[y] = x
    return tuple(tuple(cell_index(root((p, t))) for t in range(1, len(row) + 1))
                 for p, row in enumerate(rows))


def incidence_words(rows, source, kept, anchors):
    columns = {key: column for key, column in source.columns.items()
               if key[0] in kept and (not anchors or key[0][key[1]] != '.')}
    membership, positive_links = defaultdict(list), defaultdict(set)
    for key, column in columns.items():
        for cell in column:
            membership[cell].append(key)
        for pair in combinations(sorted(column), 2):
            positive_links[pair].add(key)
    labels, seen_columns = {}, set()
    for p, row in enumerate(rows):
        for t in range(len(row) + 1):
            start = (p, t)
            if start in labels:
                continue
            labels[start] = cell_index(start)
            pending = [start]
            while pending:
                cell = pending.pop()
                for key in membership[cell]:
                    if key in seen_columns:
                        continue
                    seen_columns.add(key)
                    for next_cell in columns[key]:
                        if next_cell not in labels:
                            labels[next_cell] = cell_index(start)
                            pending.append(next_cell)
    return (tuple(tuple(labels[p, t] for t in range(1, len(row) + 1))
                  for p, row in enumerate(rows)), dict(positive_links))


def encode(data):
    raw = json.dumps(data, separators=(',', ':'), allow_nan=False).encode()
    return base64.b85encode(zlib.compress(raw, 9)).decode()


def equivalent(left, right):
    pairs = list(zip((i for row in left for i in row), (i for row in right for i in row)))
    return len(set(pairs)) == len({a for a, _ in pairs}) == len({b for _, b in pairs})


def run(name):
    start = process_time()
    prev = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
               for suffix in ('', '_paths', '_short'))
    end = start + min(500, CATALOGUE_CPU - prev - 8)
    old = json.loads((RESULTS / f'{name}_short.json').read_text())['proof']
    old['links'] = [(tuple(a), tuple(b)) for a, b in old['links']]
    primary, independent, graph, catalogue, _ = eye_models(name)
    framed, csv = eye_inputs()
    source = replay_incidence(csv, catalogue, 'all', TARGET, False)
    signatures = tuple(pattern.signature for pattern in catalogue)
    assert len(set(signatures)) == len(signatures)
    names = set(signatures)
    masks = [(False, mask) for size in (1, 2) for mask in combinations(range(len(signatures)), size)]
    masks.append((True, ()))
    states, proof_entries, results = [], [], Counter()
    for index, (anchors, dropped) in enumerate(masks):
        case_start = process_time()
        if case_start >= end - 3:
            break
        kept = names - {signatures[i] for i in dropped}
        allowed = {pair: {key for key in origins if key[0] in kept and (not anchors or key[0][key[1]] != '.')}
                   for pair, origins in graph.edges.items()}
        links = {pair: keys for pair, keys in allowed.items() if keys}
        words = union_words(primary.rows, links)
        alternate, reconstructed = incidence_words(independent.rows, source, kept, anchors)
        assert alternate == words and links == reconstructed
        if index in (0, len(masks) - 2, len(masks) - 1):
            scope = 'anchor' if anchors else 'all'
            retained = tuple(pattern for pattern in catalogue if pattern.signature in kept)
            full = build_graph(framed, retained, scope, TARGET, False)
            check = replay_incidence(csv, retained, scope, TARGET, False)
            assert links == full.edges and full.labels == check.labels
            assert equivalent(words, action_words(framed, full.labels))
        if set(old['links']) <= links.keys():
            checked = check_small_proof(independent, old, lambda a, b: reconstructed.get((a, b), set()))
            result = {'status': 'UNSAT', 'existing_short_proof': True, 'replay': checked}
        else:
            model = Model(words, primary.rows, primary.prime)
            comparison = rebuild(alternate, independent.rows, independent.prime)
            assert model.steps == comparison.steps and model.clauses == comparison.clauses
            result = search(model, False, min(case_start + 1.75, end - 2))
            try:
                result['replay'] = replay(comparison, result, False, min(case_start + 2.50, end - 1))
            except BudgetReached:
                result = {'status': 'UNKNOWN', 'unreplayed_status': result['status'], 'stats': result['stats']}
        status = result['status']
        spent = process_time() - case_start
        assert spent < 2.50, (anchors, dropped, spent)
        states.append([list(dropped), anchors, status, len(links), round(spent, 6)])
        proof_entries.append(result)
        results[('anchor' if anchors else str(len(dropped))) + '_' + status] += 1
    receipt = {'catalogue': name, 'pattern_index': signatures, 'declared_masks': len(masks),
               'counts': results, 'states': states, 'payload_codec': 'zlib+base85+JSON',
               'proof_entries': encode(proof_entries), 'cpu_seconds': process_time() - start}
    assert receipt['cpu_seconds'] + prev < CATALOGUE_CPU
    save(f'{name}_sensitivity', receipt)
    print(name, dict(results), receipt['cpu_seconds'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=EXTENDED)
    run(parser.parse_args().stage)


if __name__ == '__main__':
    main()
