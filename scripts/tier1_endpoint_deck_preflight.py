"""Compatibility receipt: repeated-card endpoint distances exceed static30 ranks.

Known fixed-insertion affine theorem, specialized to endpoints; no new cipher
search/null. Public full/body16 counts are not a fresh holdout or novelty claim.
"""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_endpoint_deck_preflight_20261010'
HELPER = WORK / 'scripts/tier1_keyword_deck.py'
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ'
DISTANCES = tuple(1 + 81 * j // 29 for j in range(30))


def receipt(path):
    raw = path.read_bytes()
    normalized = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'normalized_utf8_lf_sha256': hashlib.sha256(normalized).hexdigest()}


def repeated_distances(cards):
    last = {}; events = []
    for t, card in enumerate(cards):
        if card in last:
            previous = last[card]
            events.append({'index': t, 'previous_index': previous, 'card': card,
                           'distance': len(set(cards[previous + 1:t]))})
        last[card] = t
    return events


def guarded_decrypt():
    source = HELPER.read_text(encoding='utf-8-sig')
    names = ('encrypt', 'decrypt', 'permitted_rank')
    nodes = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    assert all(not node.decorator_list and not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                                                 for child in ast.walk(node)) for node in nodes)
    namespace = {'ALPHABET': ALPHABET, 'DISTANCES': DISTANCES,
                 'DISTANCE_TO_POSITION': {distance: j + 1 for j, distance in enumerate(DISTANCES)}}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(HELPER) + ':guarded_definitions', 'exec'), namespace)
    return namespace['decrypt']


def check_ranks(cards, decrypt):
    events = repeated_distances(cards)
    checks = 0
    for depth in (0, 82):
        decoded = decrypt(cards, list(range(83)), ALPHABET, depth)
        for event in events:
            rank = decoded['observed_ranks'][event['index']]
            assert (rank if depth == 0 else 82 - rank) == event['distance']
            checks += 1
    return events, checks


def main():
    assert not (OUT / 'RESULT.json').exists(), 'Preserve existing receipt'
    decrypt = guarded_decrypt()
    synthetic_checks = 0
    for cards in ([1, 2, 3, 2, 1], [3, 4, 5, 4, 5, 3], [1, 1], [82, 81, 80, 81, 82], []):
        events, checks = check_ranks(list(cards), decrypt)
        synthetic_checks += checks
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text(encoding='utf-8-sig'))
    assert len(packet['messages']) == 9
    frames = []; literal_checks = 0
    for frame, offset in (('full', 0), ('body16', 16)):
        witnesses = {}; repeated_total = 0; per_message = []
        for name, message in packet['messages'].items():
            cards = message['values'][offset:]
            assert all(0 <= card < 83 for card in cards)
            events, checks = check_ranks(cards, decrypt)
            literal_checks += checks; repeated_total += len(events)
            per_message.append({'message': name, 'events': len(cards), 'repeated_events': len(events),
                                'mandatory_distances': sorted({event['distance'] for event in events})})
            for event in events:
                distance = event['distance']
                witnesses.setdefault(distance, {'message': name, 'card': event['card'],
                    'frame_index': event['index'], 'previous_frame_index': event['previous_index'],
                    'original_index': event['index'] + offset, 'previous_original_index': event['previous_index'] + offset})
        support = sorted(witnesses)
        frames.append({'frame': frame, 'original_message_reset': True, 'header_offset': offset,
            'repeated_events': repeated_total, 'mandatory_distance_count': len(support),
            'mandatory_distances': support, 'minimum_stationary_rank_inventory_lower_bound': len(support),
            'static30_all_valid_impossible': len(support) > 30,
            'one_zero_based_witness_per_distance': {str(distance): witnesses[distance] for distance in support},
            'per_message': per_message})
    assert [f['mandatory_distance_count'] for f in frames] == [59, 56]
    files = [ROOT / 'data/derived/messages.json', ROOT / 'notes/IDEAS.md', ROOT / 'data/research-map.json',
        ROOT / 'notes/INSERTION_FORCED_EQUALITIES.md', ROOT / 'results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md',
        HELPER, WORK / 'results/tier1_keyword_deck_20261010/INPUTS.json',
        WORK / 'results/tier1_keyword_deck_20261010/RESULT.json', Path(__file__).resolve()]
    inputs = {'screen': 'endpoint_static_rank_compatibility', 'tier': 1, 'files': [receipt(path) for path in files],
        'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'helper_access': 'Only encrypt/decrypt/permitted_rank AST definitions; no main or prior generated outputs.',
        'fixtures_before_packet': {'synthetic_rank_equalities': synthetic_checks, 'both_endpoints': True,
                                  'repeated_intervening_labels_adjacent_repeat_and_empty': True},
        'known_proof_nodes': ['fixed-depth-insertion-deck', 'fixed-insertion-side-bits'],
        'different_property_node': 'fixed-insertion-rank-span: coverage interval condition; interior insertion only, not repeated-event support.',
        'duplicate_scope': 'Endpoint invariant is a specialization of the existing affine repeated-output rank theorem and recency-list invariant, not a new mechanism. This receipt supplies current full/body16 mandatory-support counts to correct the earlier30-character endpoint trial interpretation.'}
    result = {'screen': 'endpoint_static_rank_compatibility', 'status': 'STRUCTURALLY_PRECLUDED_STATIC30_ENDPOINT',
        'frames': frames, 'synthetic_literal_rank_checks': synthetic_checks,
        'actual_literal_rank_checks_both_endpoints': literal_checks,
        'proof': 'After output c it occupies the endpoint. Each distinct other card subsequently emitted lies ahead of c in endpoint-distance order; re-emitting an already more-recent card does not increase c distance. Before the next c, its distance is exactly the number of distinct labels between consecutive c occurrences. This is independent of original deck/card labeling/key. A stationary injective30-character→rank map supplies at most30 distances, but full/body16 require59/56 distinct distances; no such all-valid interpretation exists for either endpoint.',
        'existing_theorem_specialization': 'Affine theorem rank=k+1+n-sum(L_s)-(n+2)L_c. At k0 allL=0 gives rank=n+1; at k82 allL=1 gives rank=81-n, distance82-rank=n+1. Here n excludes the last pivot, so n+1 counts distinct intervening cards. Immediate repeat has distance0.',
        'source_links': ['notes/INSERTION_FORCED_EQUALITIES.md', 'results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md'],
        'prior_trial_correction': 'All-valid ordinary30-character text in the prior fixed static30-rank endpoint keyword trials was impossible for every keyword/deck/palette, before experimentation. Preserve numerical trial receipts; their invalid outputs cannot discriminate keywords. This count checks whole fixed endpoint/static small-inventory interpretation only.',
        'first_occurrence_and_trim': 'First occurrences in each framed message are omitted from the mandatory support bound; body16 starts fresh and ignores previous occurrences outside that frame. No initial-deck assumption enters repeated-card distances.',
        'scope_limits': 'Does not preclude interior insertion, position-dependent rank masks, XGAK shuffles, changing palettes, complete82 inventories, noninjective/multirank encodings or plaintext recovery in any broader deck family. No source/key/content/recovery/novelty/holdout claim.',
        'nulls': 0, 'optimizer_sweeps': 0, 'new_key_trials': 0,
        'generated_manifest': [], 'regenerate': {'command': 'python scripts/tier1_endpoint_deck_preflight.py',
            'cwd': str(WORK), 'dependencies': 'Python3 standard library only, exact allowed old helper definitions.'}}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, value in (('INPUTS.json', inputs), ('RESULT.json', result)):
        with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2); handle.write('\n')
    print(json.dumps({'status': result['status'], 'support_counts': [f['mandatory_distance_count'] for f in frames],
        'repeated_events': [f['repeated_events'] for f in frames], 'synthetic_checks': synthetic_checks,
        'actual_helper_checks': literal_checks}, ensure_ascii=True))


if __name__ == '__main__':
    main()
