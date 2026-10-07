import hashlib
import json
from pathlib import Path

own_path = Path('results/lzw_pair_actual_peer_v2/ACTUAL_RESULT.json')
peer_path = Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json')
own_sha = hashlib.sha256(own_path.read_bytes()).hexdigest()
own = json.loads(own_path.read_text(encoding='utf-8'))
peer = json.loads(peer_path.read_text(encoding='utf-8'))
if peer.get('input_sha256') != own.get('input_sha256'):
    raise SystemExit('Peer result input SHA does not match the frozen input; refusing comparison claim')
peer_by_name = {row['body']: row for row in peer['bodies']}
if set(peer_by_name) != set(own['body_names']):
    raise SystemExit('Peer result body-name set mismatch')
differences = []
for direction in ('forward', 'reverse'):
    for name in own['body_names']:
        left = {
            (tuple(item['pair']), tuple(item['start_positions']))
            for item in own['directions'][direction][name]
        }
        right = {
            (tuple(item['pair']), tuple(item['positions']))
            for item in peer_by_name[name][direction]
        }
        if left != right:
            differences.append({
                'direction': direction,
                'body': name,
                'own_only': sorted([{'pair': list(p), 'positions': list(pos)} for p, pos in left-right], key=lambda x: (x['pair'], x['positions'])),
                'peer_only': sorted([{'pair': list(p), 'positions': list(pos)} for p, pos in right-left], key=lambda x: (x['pair'], x['positions']))
            })
comparison = {
    'protocol': 'lzw_pair_actual_peer_v2',
    'own_result_sha256_before_peer_read': own_sha,
    'peer_result_path': 'results/lzw_pair_root_v1/ACTUAL_RESULT.json',
    'peer_input_sha256_matches': True,
    'comparison_unit': 'every repeated ordered adjacent pair and its complete zero-based start-position list, per body and direction',
    'comparisons': 16,
    'differences': differences,
    'match': not differences
}
out = Path('results/lzw_pair_actual_peer_v2/PEER_COMPARISON.json')
with out.open('x', encoding='utf-8', newline='\n') as f:
    json.dump(comparison, f, indent=2, sort_keys=True)
    f.write('\n')
print(json.dumps({'match': comparison['match'], 'comparisons': comparison['comparisons'], 'difference_count': len(differences), 'own_result_sha256': own_sha}, sort_keys=True))
