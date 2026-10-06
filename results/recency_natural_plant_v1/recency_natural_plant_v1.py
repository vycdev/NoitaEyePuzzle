import hashlib
import json
import random
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
TARGET = sum(LENGTHS)
SEED = 831006
REFS = [
    ('EN', 'English', 'data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    ('FI', 'Finnish', 'data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'),
]

def sha(b): return hashlib.sha256(b).hexdigest()
def file_identity(p, b): return {'path': p, 'sha256': sha(b), 'size_bytes': len(b)}
def pg_body(text):
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError('expected exactly one ordered outer Gutenberg envelope')
    return text[starts[0].end():ends[0].start()], starts[0].end(), ends[0].start()

def normalize_pg(blob, alphabet):
    decoded = blob.decode('utf-8')
    body, body_start_cp, body_end_cp = pg_body(decoded)
    upper = unicodedata.normalize('NFC', unicodedata.normalize('NFC', body).upper())
    filtered = ''.join(ch for ch in upper if ch in alphabet)
    return filtered, {'decoded_codepoints': len(decoded), 'pg_body_start_codepoint': body_start_cp,
        'pg_body_end_codepoint_exclusive': body_end_cp, 'pg_body_codepoints': len(body),
        'normalization': 'remove only outer Gutenberg START/END marker lines; NFC before and after upper(); retain only fixed alphabet codepoints; delete all other characters without replacement',
        'uppercase_codepoints': len(upper), 'normalized_source_codepoints': len(filtered)}

def allocate(counts, alphabet, body_counts):
    present = [c for c in alphabet if counts[c] > 0]
    if not present: raise ValueError('no target characters')
    minima = {c: (2 if any(body_counts[i][c] > 1 for i in range(len(body_counts))) else 1) for c in present}
    if any(minima[c] > counts[c] for c in present): raise ValueError('minimum pool infeasible')
    if sum(minima.values()) > 83 or sum(counts.values()) < 83: raise ValueError('83-label allocation infeasible')
    sizes = dict(minima)
    remaining = 83 - sum(sizes.values())
    # Capped Hamilton allocation: repeatedly apportion remaining slots by total target frequency;
    # cap any character at its total occurrences, redistribute overflow; ties use alphabet order.
    while remaining:
        eligible = [c for c in present if sizes[c] < counts[c]]
        if not eligible: raise ValueError('could not allocate 83 labels under occurrence caps')
        weight = sum(counts[c] for c in eligible)
        quotas = {c: remaining * counts[c] / weight for c in eligible}
        floors = {c: min(counts[c] - sizes[c], int(quotas[c])) for c in eligible}
        allocated = sum(floors.values())
        for c, amount in floors.items(): sizes[c] += amount
        remaining -= allocated
        if remaining == 0: break
        ranked = sorted((c for c in eligible if sizes[c] < counts[c]), key=lambda c: (-(quotas[c] - int(quotas[c])), alphabet.index(c)))
        if not ranked: continue
        take = min(remaining, len(ranked))
        for c in ranked[:take]: sizes[c] += 1
        remaining -= take
    return present, minima, sizes

def encode(bodies, present, sizes, labels_by_char, seed):
    rng = random.Random(seed)
    first_use = {c: set() for c in present}
    last = {c: None for c in present}
    all_used = set()
    output = []
    traces = []
    for body_i, body in enumerate(bodies):
        last = {c: None for c in present}
        encoded, choices = [], []
        for pos, c in enumerate(body):
            pool = labels_by_char[c]
            unused = [x for x in pool if x not in first_use[c]]
            candidates = unused if unused else pool
            if last[c] is not None and len(candidates) > 1:
                candidates = [x for x in candidates if x != last[c]]
            if not candidates:
                raise ValueError('no legal label under depth-one recency')
            label = rng.choice(candidates)
            if label in first_use[c]:
                phase = 'replacement'
            else:
                phase = 'first_use'
                first_use[c].add(label)
            last[c] = label
            all_used.add(label)
            encoded.append(label)
            choices.append({'position': pos, 'plain_character': c, 'cipher_label': label, 'phase': phase})
        output.append(encoded)
        traces.append(choices)
    return output, traces, all_used

def main():
    started = json.loads((OUT/'recency_natural_plant_v1_STARTED.json').read_text(encoding='utf-8-sig'))
    if started.get('status') != 'STARTED': raise ValueError('fresh STARTED receipt required')
    cases = []
    for ordinal, (code, name, rel, expected, alphabet) in enumerate(REFS):
        path = ROOT / rel
        blob = path.read_bytes()
        actual = sha(blob)
        if actual != expected: raise ValueError(f'{name} pinned source hash mismatch: {actual}')
        normalized, norm = normalize_pg(blob, alphabet)
        start = (4 * len(normalized)) // 5
        target = normalized[start:start+TARGET]
        if len(target) != TARGET: raise ValueError(f'{name}: fixed 914-character target infeasible; no resampling')
        bodies, slices, at = [], [], 0
        for i, n in enumerate(LENGTHS):
            bodies.append(target[at:at+n])
            slices.append({'body_index': i, 'offset_in_target': at, 'offset_in_normalized_source': start+at,
                           'length': n, 'role': 'fit' if i < 6 else 'holdout'})
            at += n
        global_counts = Counter(target)
        body_counts = [Counter(b) for b in bodies]
        present, minima, sizes = allocate(global_counts, alphabet, body_counts)
        # The allocator also checks each present character's in-body depth-one minimum.
        if any(sizes[c] < minima[c] for c in present): raise ValueError('allocation missed minimum')
        if any(sizes[c] > global_counts[c] for c in present): raise ValueError('pool exceeds total occurrences')
        rng = random.Random(SEED + ordinal)
        permuted_labels = list(range(83)); rng.shuffle(permuted_labels)
        labels_by_char, key = {}, [None] * 83
        at_label = 0
        for c in present:
            pool = permuted_labels[at_label:at_label+sizes[c]]
            at_label += sizes[c]
            labels_by_char[c] = pool
            for label in pool: key[label] = c
        if at_label != 83 or any(x is None for x in key): raise ValueError('codebook did not assign exactly all 83 labels')
        cipher, traces, used = encode(bodies, present, sizes, labels_by_char, SEED+100+ordinal)
        # Literal independent replay from key and recorded cipher; verify text, no adjacent same pool label, and coverage.
        decoded = [[key[label] for label in b] for b in cipher]
        if decoded != [list(b) for b in bodies]: raise ValueError('literal decoder replay mismatch')
        for body in cipher:
            prev_by_char = {}
            for label in body:
                c = key[label]
                if prev_by_char.get(c) == label: raise ValueError('depth-one same-pool repeat')
                prev_by_char[c] = label
        if len(used) != 83: raise ValueError('not all 83 labels appeared in target')
        body_cipher_counts = [Counter(x for body in cipher for x in body)]
        cipher_sha = sha(json.dumps(cipher, separators=(',',':')).encode('ascii'))
        target_sha = sha(target.encode('utf-8'))
        cases.append({'language': name, 'code': code, 'alphabet': alphabet, 'reference': file_identity(rel, blob),
          'normalization': norm, 'target': {'normalized_source_start_offset': start, 'length': TARGET,
             'sha256_utf8': target_sha, 'bodies': slices},
          'ciphertext': {'body_lengths': LENGTHS, 'labels_are_integer_ids_0_through_82': True,
             'bodies': cipher, 'sha256_canonical_json': cipher_sha},
          'allocation': {'allocation_rule': 'initialize depth-one minimum per present character (2 iff its target contains a within-body repeat, else 1); apportion remaining labels by capped Hamilton largest remainder weighted by total target character frequency, redistributing caps; ties by fixed alphabet order',
             'present_characters': present, 'target_occurrence_counts': {c:global_counts[c] for c in present},
             'within_body_repeat_minima': minima, 'pool_sizes': sizes,
             'label_coverage_count': len(used), 'label_coverage': sorted(used),
             'target_cipher_label_counts': {str(k):v for k,v in sorted(Counter(x for body in cipher for x in body).items())}},
          '_truth': {'key_label_to_plain_character': key, 'plain_target': target, 'plain_bodies': bodies,
             'label_pools_by_character': labels_by_char, 'encoder_trace': traces}})
    public_cases = [{k:v for k,v in c.items() if k != '_truth'} for c in cases]
    truth_cases = [{'language':c['language'], **c['_truth']} for c in cases]
    public = {'schema':'recency_natural_plant_v1_public_ciphertext_only', 'status':'FIXED_REPLAY_PASS',
      'scope':'Synthetic natural-text calibration fixture only. Public Kalevala references; no Eye/private/raw/ninth input.',
      'model':'83-label stationary homophonic substitution with depth-one recency: key maps each label to one character; selecting a label for a character cannot repeat the last selected label for that character within a body; reset per body.',
      'construction':{'target_length':TARGET, 'body_lengths':LENGTHS, 'split':'first six fit, last two holdout',
        'source_window':'normalized source offsets floor(0.8 * normalized_source_length) through +914; exactly fixed, no resampling',
        'seed_label_permutation':SEED, 'seed_encoder_EN':SEED+100, 'seed_encoder_FI':SEED+101,
        'initial_pool_emit_preference':'choose uniformly from labels in that character pool not previously emitted anywhere in this target; after pool first-use is exhausted, choose uniformly from pool excluding most recent same-character emission in this body',
        'body_state_resets':'last label per plaintext character resets at each body; first-use coverage state persists across all eight bodies'},
      'cases':public_cases}
    truth = {'schema':'recency_natural_plant_v1_truth_separate_do_not_supply_to_solver', 'status':'PRIVATE_TRUTH_SEPARATE',
      'warning':'Contains target plaintext and true key. Keep separate from solver input.', 'cases':truth_cases}
    def save(name, obj):
        with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
            json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2); f.write('\n')
    save('recency_natural_plant_v1_PUBLIC_CIPHERTEXT_ONLY.json', public)
    save('recency_natural_plant_v1_TRUTH_SEPARATE_DO_NOT_SUPPLY.json', truth)
    result_blob = (OUT/'recency_natural_plant_v1_PUBLIC_CIPHERTEXT_ONLY.json').read_bytes()
    save('recency_natural_plant_v1_REPLAY_RECEIPT.json', {'status':'PASS', 'fixture_sha256':sha(result_blob),
      'public_fixture':'recency_natural_plant_v1_PUBLIC_CIPHERTEXT_ONLY.json',
      'truth_fixture':'recency_natural_plant_v1_TRUTH_SEPARATE_DO_NOT_SUPPLY.json',
      'checks':['pinned source byte hashes', 'exact fixed source offsets and target lengths', 'exactly 83 labels assigned and all appear',
        'each pool size within target occurrence cap and above per-character depth-one minimum',
        'literal key replay equals all target plaintext codepoints', 'no same-character pool label repeats within a body',
        'no resampling or text modification']})
    print(json.dumps({'status':'PASS', 'cases':[{'language':c['language'], 'source_sha256':c['reference']['sha256'],
       'normalized_length':c['normalization']['normalized_source_codepoints'], 'start':c['target']['normalized_source_start_offset'],
       'target_sha256':c['target']['sha256_utf8'], 'cipher_sha256':c['ciphertext']['sha256_canonical_json'],
       'coverage':c['allocation']['label_coverage_count'], 'pool_sizes':c['allocation']['pool_sizes']} for c in public_cases]}, ensure_ascii=False))

if __name__ == '__main__': main()


