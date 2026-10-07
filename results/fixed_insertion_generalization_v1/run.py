"""Frozen synthetic generalization runner. No external fixtures."""
import hashlib, json, random
from datetime import datetime, timezone
from pathlib import Path
import recover

OUT = Path(__file__).resolve().parent
NODE_CAP = 200000

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_new(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')

def independent_encrypt(deck, k, ranks, plain):
    state = list(deck)
    out = []
    for ch in plain:
        rank = ranks[ch]
        card = state[rank]
        out.append(card)
        state = state[:rank] + state[rank+1:]
        state.insert(k, card)
    return out

def independent_decrypt(deck, k, ranks, cipher):
    state = list(deck)
    chars = {r: ch for ch, r in ranks.items()}
    out = []
    for card in cipher:
        rank = state.index(card)
        if rank not in chars:
            raise AssertionError('cipher card has no plaintext rank')
        out.append(chars[rank])
        state = state[:rank] + state[rank+1:]
        state.insert(k, card)
    return out

def make_key(rng, n, m, k, include_k):
    if include_k:
        fixed = {k}
        edge_preference = [0, n-1]
    else:
        fixed = set()
        edge_preference = [0, n-1]
        # Keep both boundary ranks unless either is the excluded insertion rank.
        edge_preference = [r for r in edge_preference if r != k]
    chosen = list(dict.fromkeys(edge_preference + sorted(fixed)))
    pool = [r for r in range(n) if r not in chosen and (include_k or r != k)]
    chosen.extend(rng.sample(pool, m-len(chosen)))
    rng.shuffle(chosen)
    assert len(chosen) == m and len(set(chosen)) == m
    assert ((k in chosen) == include_k)
    if not include_k:
        assert k not in chosen
    return chosen

configs = [
    {'config': 'n7_k0', 'N': 7, 'm': 4, 'k': 0, 'body_lengths': [60]*4},
    {'config': 'n7_k1', 'N': 7, 'm': 4, 'k': 1, 'body_lengths': [60]*4},
    {'config': 'n7_k5', 'N': 7, 'm': 4, 'k': 5, 'body_lengths': [60]*4},
    {'config': 'n7_k6', 'N': 7, 'm': 4, 'k': 6, 'body_lengths': [60]*4},
    {'config': 'n83_k0', 'N': 83, 'm': 26, 'k': 0, 'body_lengths': [98,102,117,101,136,123,118,119]},
    {'config': 'n83_k1', 'N': 83, 'm': 26, 'k': 1, 'body_lengths': [98,102,117,101,136,123,118,119]},
    {'config': 'n83_k20', 'N': 83, 'm': 26, 'k': 20, 'body_lengths': [98,102,117,101,136,123,118,119]},
    {'config': 'n83_k62', 'N': 83, 'm': 26, 'k': 62, 'body_lengths': [98,102,117,101,136,123,118,119]},
    {'config': 'n83_k81', 'N': 83, 'm': 26, 'k': 81, 'body_lengths': [98,102,117,101,136,123,118,119]},
    {'config': 'n83_k82', 'N': 83, 'm': 26, 'k': 82, 'body_lengths': [98,102,117,101,136,123,118,119]},
]

menu = []
for ci, cfg in enumerate(configs):
    for rep in range(2):
        menu.append({**cfg, 'replicate': rep, 'seed': 2026100700 + ci*2 + rep,
                     'include_insertion_rank': rep == 0})
assert len(menu) == 20
assert sum(x['include_insertion_rank'] for x in menu) == 10

recover_path = Path(recover.__file__).resolve()
runner_path = Path(__file__).resolve()
method = ('Ciphertext-routed side-bit affine expressions; equal-character rank equations over '
          'the stated modulus; enumerate signed nullspace candidates; propagate partial rank '
          'assignments; classify node-cap exhaustion as UNKNOWN; require full literal replay.')
save_new('STARTED.json', {
    'utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Synthetic constructed controls only. No Eye input, scratch/private fixture, or source books.',
    'method': method,
    'source_sha256': {'recover.py': sha(recover_path), 'run.py': sha(runner_path)},
    'node_cap': NODE_CAP,
    'case_menu': menu,
})
save_new('EXECUTION.json', {
    'utc': datetime.now(timezone.utc).isoformat(),
    'source_sha256': {'recover.py': sha(recover_path), 'run.py': sha(runner_path)},
    'started_after_menu_freeze': True,
    'case_count': len(menu),
})

results = []
for case in menu:
    rng = random.Random(case['seed'])
    n, m, k = case['N'], case['m'], case['k']
    deck = list(range(n))
    rng.shuffle(deck)
    selected = make_key(rng, n, m, k, case['include_insertion_rank'])
    chars = [chr(65+i) for i in range(m)]
    key = dict(zip(chars, selected))
    plain_bodies = []
    cipher_bodies = []
    for length in case['body_lengths']:
        plain = [chars[0]] + [rng.choice(chars) for _ in range(length-1)]
        plain_bodies.append(plain)
        cipher_bodies.append(independent_encrypt(deck, k, key, plain))
    ans = recover.recover(cipher_bodies, plain_bodies, n, node_cap=NODE_CAP)
    verification = {'independent_decryption': False, 'permutation': False,
                    'key_injective': False, 'literal_replay': False}
    witness = {q: ans[q] for q in ('rank_map','insertion_rank','initial_deck') if q in ans}
    if ans['status'] == 'MATCH':
        wdeck, wk, wranks = ans['initial_deck'], ans['insertion_rank'], ans['rank_map']
        verification['permutation'] = len(wdeck) == n and set(wdeck) == set(range(n))
        verification['key_injective'] = len(wranks) == m and len(set(wranks.values())) == m
        verification['independent_decryption'] = all(
            independent_decrypt(wdeck, wk, wranks, cb) == pb
            for cb, pb in zip(cipher_bodies, plain_bodies))
        verification['literal_replay'] = all(
            independent_encrypt(wdeck, wk, wranks, pb) == cb
            for cb, pb in zip(cipher_bodies, plain_bodies))
        if not all(verification.values()):
            raise AssertionError('MATCH witness failed independent verification')
    results.append({
        **{q: case[q] for q in ('config','replicate','seed','N','m','k','include_insertion_rank')},
        'status': ans['status'], 'reason': ans.get('reason'),
        'modular_rank': ans.get('modular_rank'), 'nullity': ans.get('nullity'),
        'side_candidate_count': ans.get('side_candidate_count'),
        'partial_nodes': ans.get('partial_nodes'),
        'propagated_assignments': ans.get('propagated_assignments'),
        'missing_character_count': ans.get('missing_character_count'),
        'verification': verification, 'plaintext_bodies': [''.join(x) for x in plain_bodies],
        'ciphertext_bodies': cipher_bodies, 'witness': witness,
    })

counts = {s: sum(x['status'] == s for x in results) for s in ('MATCH','EXCLUDED','UNKNOWN')}
assert len(results) == 20
assert sum(x['include_insertion_rank'] for x in results) == 10
save_new('RESULT.json', {
    'source_sha256': {'recover.py': sha(recover_path), 'run.py': sha(runner_path)},
    'status': 'COMPLETE', 'counts': counts, 'case_count': len(results), 'cases': results,
    'limitations': [
        'Synthetic constructed controls only; no external cipher compatibility claim.',
        'Known plaintext is required; this does not recover unknown text.',
        'Node-cap exhaustion is UNKNOWN; no such result is interpreted as exclusion.',
        'MATCH witnesses are independently decrypted and replayed, with permutation and key checks.',
    ],
})
print(json.dumps({'counts': counts, 'cases': len(results)}))
