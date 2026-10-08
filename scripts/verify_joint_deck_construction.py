"""Independent replay by grammar_new_rule_design; no producer imports.

Preserves the completed review, not a fresh calibration or Eye validation.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

BASE = Path('results/joint_deck_construction_v1')
SOURCE = Path('scripts/joint_deck_cipher.py')
EXPECTED_SOURCE_SHA = '71c65685f69c5354059f5466655d522f94086e32992b6e92785a9f1592df1f1c'
SIZE, MOD, HOLD, PARK = 83, 101, 82, 41
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '
KEY_SEED = 'joint-deck-construction-v1-key'
TRAILER_SEED = 'joint-deck-construction-v1-trailers'
HEADERS = [([0, 1, 2], 'beyond the northern gate the river '),
           ([3, 4, 5], 'under the mountain a narrow stair leads down to a '),
           ([6, 7, 8], 'follow the eastern road until the last tall pine then ')]
DIAGONAL = {0, 4, 8}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def h_int(text):
    return int.from_bytes(hashlib.sha256(text.encode('ascii')).digest(), 'big')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def step(deck, rank, shuffle):
    d = list(deck)
    d[rank], d[HOLD] = d[HOLD], d[rank]
    return [d[j] for j in shuffle]


def encode(text, deck0, shuffle):
    d, out = list(deck0), []
    for ch in text:
        r = ALPHABET.index(ch)
        out.append(d[r])
        d = step(d, r, shuffle)
    return out


def decode(labels, deck0, shuffle):
    d, out = list(deck0), []
    for y in labels:
        r = d.index(y)
        assert r < len(ALPHABET), 'cipher label outside selectable ranks'
        out.append(ALPHABET[r])
        d = step(d, r, shuffle)
    return ''.join(out)


def histogram(values):
    c = collections.Counter(values)
    n = len(values)
    return {'size': n, 'coverage': len(c),
            'min_count': min(c.get(i, 0) for i in range(SIZE)),
            'max_count': max(c.values()),
            'ioc': sum(v * (v - 1) for v in c.values()) / (n * (n - 1)),
            'max_to_uniform_mean': max(c.values()) * SIZE / n,
            'counts': [c.get(i, 0) for i in range(SIZE)]}


def trie_union(records):
    # A prefix tuple uniquely identifies one trie edge by its final label.
    edges = set()
    for rec in records:
        body = rec[1:]
        for end in range(1, len(body) + 1):
            edges.add(tuple(body[:end]))
    total = sum(edge[-1] for edge in edges)
    return {'edges': len(edges), 'sum': total, 'residue': total % MOD}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    protocol = read_json(BASE / 'PROTOCOL.json')
    result = read_json(BASE / 'RESULT.json')
    receipt = read_json(BASE / 'RECEIPT.json')
    source_sha = sha(SOURCE.read_bytes())
    assert source_sha == EXPECTED_SOURCE_SHA
    assert protocol['source_sha256'] == result['source_sha256'] == receipt['source_sha256'] == source_sha
    assert sha((BASE / 'PROTOCOL.json').read_bytes()) == receipt['protocol_sha256']
    assert sha((BASE / 'RESULT.json').read_bytes()) == receipt['result_sha256']
    k = result['key']
    deck0, shuffle = k['deck'], k['shuffle']
    assert k['alphabet'] == ALPHABET
    assert sorted(deck0) == list(range(SIZE)) and sorted(shuffle) == list(range(SIZE))
    assert shuffle[PARK] == HOLD
    kd = sorted(range(SIZE), key=lambda i: h_int(f'{KEY_SEED}:deck:{i}'))
    kb = sorted(range(SIZE), key=lambda i: h_int(f'{KEY_SEED}:shuffle:{i}'))
    j = kb.index(HOLD)
    kb[PARK], kb[j] = kb[j], kb[PARK]
    assert kd == deck0 and kb == shuffle
    records, texts = result['ciphertexts'], result['plaintexts']
    assert len(records) == len(texts) == 9
    decoded = []
    for i, (rec, text) in enumerate(zip(records, texts)):
        assert len(rec) == len(text) + 3 and rec[0] == deck0[30 + i]
        assert all(type(v) is int and 0 <= v < SIZE for v in rec)
        assert all(a != b for a, b in zip(rec, rec[1:]))
        body = decode(rec[1:-2], deck0, shuffle)
        assert body == text and encode(body, deck0, shuffle) == rec[1:-2]
        decoded.append(body)
    header_rows = []
    for inds, header in HEADERS:
        w = len(header)
        p_ok = all(texts[i].startswith(header) for i in inds)
        c_ok = all(records[i][1:w + 1] == records[inds[0]][1:w + 1] for i in inds)
        assert p_ok and c_ok
        header_rows.append({'records': inds, 'length': w, 'plaintext_shared': p_ok, 'ciphertext_shared': c_ok})
    trie = trie_union(records)
    assert trie['residue'] == 0
    full_sums = [sum(r) for r in records]
    residues = [x % MOD for x in full_sums]
    assert full_sums == result['full_sums'] and residues == result['residues']
    assert [i for i, x in enumerate(residues) if x == 0] == sorted(DIAGONAL)
    all_hist = histogram([v for r in records for v in r])
    core_hist = histogram([v for r in records for v in r[1:-2]])
    assert all_hist == result['histogram'] and core_hist == result['core_histogram']
    assert all_hist['coverage'] >= 75 and all_hist['ioc'] <= .020 and all_hist['max_to_uniform_mean'] <= 3
    assert not ({r[0] for r in records} & {r[1] for r in records})
    prefixes = [[deck0[30 + i], *encode(texts[i], deck0, shuffle)] for i in range(9)]
    pools = []
    for i, p in enumerate(prefixes):
        total, diag = sum(p), i in DIAGONAL
        pools.append([(x, y) for x in range(SIZE) for y in range(SIZE)
                      if x != p[-1] and y != x and (((total + x + y) % MOD == 0) == diag)])
    assert [len(p) for p in pools] == result['checksum_search']['pair_pool_sizes']
    found = None
    for trial in range(10_000):
        rs = []
        for i, (p, pool) in enumerate(zip(prefixes, pools)):
            x, y = pool[h_int(f'{TRAILER_SEED}:{trial}:{i}') % len(pool)]
            rs.append(p + [x, y])
        tstats = trie_union(rs)
        if tstats['residue'] == 0:
            found = (trial, rs, tstats)
            break
    assert found is not None and found[0] == result['checksum_search']['trial_zero_based']
    assert found[1] == records and found[2] == trie
    audit = {'status': 'independent_replay_pass', 'scope': 'artifact consistency only; not Eye evidence',
             'reviewer': 'grammar_new_rule_design; standalone replay preserved by root',
             'verifier_sha256': sha(Path(__file__).read_bytes()),
             'decoded_records': len(decoded), 'body_lengths': [len(x) for x in decoded],
             'headers': header_rows, 'trie': trie, 'full_sums': full_sums, 'residues': residues,
             'histogram': {x: all_hist[x] for x in ('size', 'coverage', 'max_count', 'ioc', 'max_to_uniform_mean')},
             'core_histogram': {x: core_hist[x] for x in ('size', 'coverage', 'max_count', 'ioc', 'max_to_uniform_mean')},
             'first_accepted_trial': found[0], 'sha_bindings': 'source/protocol/result match receipt'}
    rendered = json.dumps(audit, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding='utf-8', newline='\n')
    print(rendered, end='')


if __name__ == '__main__':
    main()
