#!/usr/bin/env python3
"""64 root witness check: scatter old card positions, no book-gather imports.

Reuses the recorded experiment. No new key/source/menu trial or coloring search.
"""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'results/tier1_homophonic_right_20261016'
WIRE = ROOT / 'data/derived/messages.json'
PACK = ROOT / 'results/tier1_tablet_affine_20261016/generated/MODELS.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, data):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode())


def moved(position, cut, removed):
    rotated = (position - cut) % 83
    if rotated == removed:
        return 41
    return rotated - 1 if removed < rotated <= 41 else rotated


def replay(wire, initial):
    left = {card: position for position, card in enumerate(initial)}
    right = {token: token for token in range(83)}
    events, tokens, edges = [], [], set()
    for c in wire:
        reserved_position = right[0]
        head = next(token for token, position in right.items() if position == 0)
        right[head], right[0] = reserved_position, 0
        j = left[c]; assert j > 0
        selected = next(token for token, position in right.items() if position == j)
        earlier = {token for token, position in right.items() if 0 < position < j}
        assert selected != 0 and selected not in earlier and 0 not in earlier
        tokens.append(selected); events.append((selected, earlier, j))
        edges.update(tuple(sorted((selected, other))) for other in earlier)
        left = {card: moved(position, j, 1) for card, position in left.items()}
        right = {token: moved(position, (j + 1) % 83, 2) for token, position in right.items()}
        assert set(left.values()) == set(right.values()) == set(range(83))
    return tokens, edges, events


def main(output):
    result = json.loads((DATA / 'RESULT.json').read_bytes())
    prepared = json.loads((DATA / 'PREPARE.json').read_bytes())
    trials = json.loads((DATA / 'TRIALS.json').read_bytes())
    stats = {r['left']: r for r in json.loads((DATA / 'GRAPH_STATS.json').read_bytes())}
    source = ROOT / 'scripts/tier1_homophonic_right.py'
    assert sha(source.read_bytes()) == prepared['source_SHA256']
    assert sha(WIRE.read_bytes()) == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    assert sha(PACK.read_bytes()) == 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
    payload = json.loads(WIRE.read_bytes())['messages']
    sources = {r['id']: r['text'] for r in json.loads(PACK.read_bytes())}
    bulk = (ROOT / result['bulk']['path']).read_bytes()
    assert sha(bulk) == result['bulk']['SHA256']
    packet = json.loads(gzip.decompress(bulk)); assert packet['readings'] == []
    graphs = {g['left']: g for g in packet['graphs']}
    event_count, edge_count, proof_count, bounds = 0, 0, 0, []
    complete = set(itertools.combinations(range(1, 83), 2))
    for case in prepared['cases']:
        gid = case['id']; recorded = graphs[gid]; union, points, routes = set(), {}, {}
        for name, recorded_tokens in recorded['routes'].items():
            tokens, edges, events = replay(payload[name]['values'][1:], case['left'])
            assert tokens == recorded_tokens
            union |= edges; points[name] = events; routes[name] = tokens; event_count += len(tokens)
        recorded_edges = set()
        for witness in recorded['edge_witnesses']:
            a, b = witness['tokens']; edge = (a, b); assert edge not in recorded_edges
            selected, earlier, j = points[witness['message']][witness['at_c'] - 1]
            assert j == witness['j'] and selected in edge
            other = b if selected == a else a
            assert other in earlier
            recorded_edges.add(edge); edge_count += 1
        assert recorded_edges == union and len(union) == stats[gid]['edges']
        missing = sorted(complete - union)
        assert len(missing) in (0, 1)
        # A complete82-vertex graph needs82 different faces. Removing one edge
        # permits only its two endpoints to merge, so at least81 are needed.
        bound = 82 if not missing else 81
        bounds.append({'left': gid, 'words': case['words'], 'vertices': 82,
                       'distinct_disequality_edges': len(union), 'missing_pairs': missing,
                       'minimum_required_plaintext_faces': bound,
                       'all_four_small_inventories_impossible_without_any_crib': True})
        for trial in (t for t in trials if t['left'] == gid):
            text = sources[trial['source']]; conflict = trial['conflict']
            x, y = (p - 1 for p in conflict['source_positions'])
            if conflict['kind'] == 'ONE_TOKEN_TWO_FACES':
                assert routes['east1'][x] == routes['east1'][y] == conflict['token']
                assert text[x] != text[y] and [text[x], text[y]] == conflict['faces']
            else:
                assert conflict['kind'] == 'EQUAL_ASSIGNED_FACES_ON_EDGE'
                assert text[x] == text[y] == conflict['face']
                edge = tuple(sorted((routes['east1'][x], routes['east1'][y])))
                assert edge == tuple(conflict['tokens']) and edge in union
                w = conflict['edge_witness']; selected, earlier, j = points[w['message']][w['at_c'] - 1]
                assert selected in edge and j == w['j'] and (set(edge) - {selected}) <= earlier
            assert trial['status'] == 'EXACT_CRIB_CONTRADICTION' and len(trial['memberships']) == 4
            proof_count += 1
    assert event_count == 8216 and edge_count == 7 * 3321 + 3320 and proof_count == 192
    save(output / 'FACE_BOUNDS.json', {'status': 'PASS', 'classification': 'POST_RUN_INTERPRETATION_OF_SAVED_GRAPHS',
                                     'new_ciphertext_or_key_trials': 0, 'coloring_or_clique_search': False,
                                     'scope': 'Eight exact LEFT books/any LEFT rotation/common reset/pinned first-match RIGHT; arbitrary face multiplicities.',
                                     'bounds': bounds})
    save(output / 'ROOT_CHECK.json', {'status': 'PASS', 'source_SHA256': sha(Path(__file__).read_bytes()),
                                    'scatter_replayed_events': event_count, 'verified_disequality_witnesses': edge_count,
                                    'exact_source_conflict_witnesses': proof_count, 'logical_membership_cases': 768,
                                    'new_research_or_key_trials': 0, 'independent_review': False})
    print(json.dumps({'status': 'PASS', 'events': event_count, 'edges': edge_count, 'source_proofs': proof_count,
                      'minimum_faces': [b['minimum_required_plaintext_faces'] for b in bounds]}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, default=DATA)
    main(parser.parse_args().output)
