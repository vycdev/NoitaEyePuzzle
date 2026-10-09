"""Constructive deck + first-return trie framing. Visible synthetic inputs only."""
import argparse
import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'results/counter_deck_framing_v1/PROTOCOL.json'
SELECTORS = tuple(range(26)) + (81,)
BASE = tuple(range(1, 81)) + (0, 81, 82)
HEADER = (11, 14, 14, 10, 7, 4, 17, 4)  # Visible synthetic "lookhere".


def step(deck, selector):
    next_deck = list(deck)
    next_deck[82], next_deck[selector] = next_deck[selector], next_deck[82]
    return tuple(next_deck[j] for j in BASE)


def encode_record(plaintext, key):
    deck = tuple(key)
    ciphertext = []
    for a in plaintext:
        if not 0 <= a < 27:
            raise ValueError('Plaintext units must be in0..26')
        p = SELECTORS[a]
        ciphertext.append(deck[p])
        deck = step(deck, p)
    return ciphertext


def decode_record(ciphertext, key):
    deck = tuple(key)
    plaintext = []
    for c in ciphertext:
        p = deck.index(c)
        if p not in SELECTORS:
            raise ValueError('Ciphertext is not legal under this key')
        plaintext.append(SELECTORS.index(p))
        deck = step(deck, p)
    return plaintext


class Batch:
    """Records have external boundaries; each distinct body-trie edge counts once."""
    def __init__(self):
        self.children = [{}]
        self.residue = 0
        self.records = 0
        self.closed = False

    def add_record(self, ciphertext):
        if self.closed:
            raise ValueError('Batch already closed; start a new batch')
        if not ciphertext:
            raise ValueError('Empty records are outside this baseline')
        node = 0
        novel = 0
        for c in ciphertext:
            if not 0 <= c < 83:
                raise ValueError('Ciphertext labels must be in0..82')
            if c not in self.children[node]:
                self.children[node][c] = len(self.children)
                self.children.append({})
                self.residue = (self.residue + c) % 101
                novel += 1
            node = self.children[node][c]
        self.records += 1
        self.closed = self.residue == 0
        return {'record': self.records, 'novel_edges': novel,
                'residue': self.residue, 'closed': self.closed}


def fixture(seed, deadline):
    # Key and source seeds are visible; this does not test unknown-key recovery.
    key = list(range(83))
    random.Random(seed).shuffle(key)
    source = random.Random(seed + 1000000)
    encoder_batch, decoder_batch = Batch(), Batch()
    histogram = Counter()
    lengths, prefix_residues = [], []
    digest = hashlib.sha256()
    first_header = None
    for _ in range(4096):
        n = source.randrange(80, 141)
        plain = list(HEADER) + [source.randrange(27) for _ in range(n-len(HEADER))]
        cipher = encode_record(plain, key)
        assert decode_record(cipher, key) == plain
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        header = cipher[:len(HEADER)]
        if first_header is None:
            first_header = header
        assert first_header == header
        enc = encoder_batch.add_record(cipher)
        dec = decoder_batch.add_record(cipher)
        assert enc == dec
        histogram.update(cipher)
        lengths.append(n)
        prefix_residues.append(enc['residue'])
        digest.update((json.dumps(cipher, separators=(',', ':'))+'\n').encode())
        if enc['closed']:
            break
        if time.monotonic() > deadline:
            raise TimeoutError('Frozen60-second fixture budget exceeded')
    if not encoder_batch.closed:
        return {'seed': seed, 'status': 'CAPPED', 'records': len(lengths),
                'residue': encoder_batch.residue}
    assert all(x != 0 for x in prefix_residues[:-1])
    total = sum(histogram.values())
    # Frequency is reported, not judged by a post-hoc acceptance threshold.
    return {'seed': seed, 'status': 'CLOSED_AND_ROUNDTRIPPED',
            'records': len(lengths), 'events': total,
            'distinct_labels': len(histogram), 'histogram': [histogram[i] for i in range(83)],
            'minimum_label_fraction': min(histogram[i] for i in range(83))/total,
            'maximum_label_fraction': max(histogram[i] for i in range(83))/total,
            'uniform_fraction_reference': 1/83,
            'trie_edges': len(encoder_batch.children)-1,
            'trie_residue': encoder_batch.residue,
            'proper_record_prefix_residues': prefix_residues[:-1],
            'shared_header_length': len(HEADER),
            'all_records_roundtrip': True, 'no_within_record_adjacent_repeats': True,
            'ciphertext_sha256': digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    protocol_bytes = PROTOCOL.read_bytes()
    protocol = json.loads(protocol_bytes)
    for name, digest in protocol['frozen_files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    if args.output.exists():
        raise FileExistsError(args.output)
    start = time.monotonic()
    rows = [fixture(seed, start+60) for seed in protocol['fixture_seeds']]
    if time.monotonic()-start > 60:
        raise TimeoutError('Frozen60-second fixture budget exceeded')
    result = {'status': 'PASS' if all(r['status']=='CLOSED_AND_ROUNDTRIPPED' for r in rows) else 'CAPPED',
              'protocol_sha256': hashlib.sha256(protocol_bytes).hexdigest(),
              'known_key_demonstration_only': True, 'eye_packet_reads': 0,
              'fixtures': rows}
    with args.output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2,sort_keys=True)
        f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='fixtures'}))
    for r in rows:
        print(json.dumps({k:v for k,v in r.items() if k not in ('histogram','proper_record_prefix_residues')}))


if __name__ == '__main__':
    main()
