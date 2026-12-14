"""Independent W681 primary replay, including exact conditional nulls."""
import binascii
import csv
import hashlib
import json
import random
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import tier1_hash_dictionary as s01

R = Path('results/work/W681')
P = (1 << 31) - 1
A = 16807
OFF = sorted({0, 1, 2, 9, 26, 29, 73, 74, 81, 82, 83} |
             {82*k for k in (27, 30, 74, 82, 83)})


def read(name):
    return json.loads((R / (name+'.json')).read_bytes())


def digest(values):
    return hashlib.sha256(np.asarray(values, dtype='<u4').tobytes()).hexdigest()


def required_raw(state):
    """Preimages of mod p, mask, mod(p-1)+1, without applying the forward code."""
    return [range(state, 2**32, P), range(state, 2**32, 2**31),
            range(state-1, 2**32, P-1)]


def check_origins():
    rows = read('origins')['groups']
    by_source = {index: text for text, refs, _, _ in rows for index in refs}
    assert sorted(by_source) == list(range(1176*6))
    assert sum(len(row[1]) for row in rows) == 1176*6
    decoder = json.JSONDecoder()
    path = Path('results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl')
    # Read each permitted string directly via a JSON decoder starting at its quote.
    with path.open(encoding='ascii') as f:
        for i, line in enumerate(f):
            for j, field in enumerate(('"word":', '"seed_spelling":')):
                text, _ = decoder.raw_decode(line, line.index(field)+len(field))
                for k, s in enumerate((text, text.lower(), text.upper())):
                    assert by_source[6*i+3*j+k] == unicodedata.normalize('NFC', s)
    assert i == 1175
    param = next(p for p in s01.PARAMS if p[0] == 'BZIP2')
    all_hashes, multiplicities = set(), Counter()
    for word, refs, expected, seeds in rows:
        data = word.encode('utf-8')
        h1, h2 = s01.crc(data, param), binascii.crc32(data)
        assert [h1, h2] == expected
        raw = [h1, s01.swap(h1), h2, s01.swap(h2)]
        all_hashes.update(raw)
        assert len(seeds) == 12
        for k, seed in enumerate(seeds):
            assert 0 < seed < P and raw[k//3] in required_raw(seed)[k%3]
            multiplicities[seed] += len(refs)
    return all_hashes, multiplicities


def conditional(labels, targets):
    """Invert the first index bin, then condition using the remaining swaps."""
    pool, forced = list(range(83)), []
    for i, card in zip(range(82, 73, -1), reversed(labels)):
        j = pool.index(card)
        assert j <= i
        pool[j] = pool[i]
        pool.pop()
        forced.append(j)
    # First post-step integer x with j-1/2 <= 82x/p < j+1/2.
    lo = max(1, ((2*forced[0]-1)*P+163)//164)
    hi = min(P, ((2*forced[0]+1)*P+163)//164)
    totals = [0]*9
    for start in range(lo, hi, 500000):
        x = np.arange(start, min(start+500000, hi), dtype=np.int64)
        totals[0] += x.size
        for k, j in enumerate(forced[1:], 1):
            x = x*A % P
            diff = (82-k)*x-j*P
            x = x[abs(diff)*2 < P]
            totals[k] += x.size
    assert totals == [26188825, 323376, 4049, 50, 1, 1, 1, 1, 1]
    matches = []
    x = targets
    for k, j in enumerate(forced):
        x = A*x % P
        keep = (x*(82-k)/P + 0.5).astype(np.int64) == j
        x = x[keep]
        matches.append(x.size)
    return dict(j=forced, legal=totals, inside=matches,
                fractions=[v/t for v, t in zip(matches, totals)])


def run():
    t0 = time.perf_counter()
    report = read('primary')
    hashes, multiplicity = check_origins()
    assert {str(k):v for k,v in Counter(multiplicity.values()).items()} == report['seeds_by_raw_multiplicity']
    seeds = np.asarray(sorted(multiplicity), dtype=np.int64)
    x = seeds
    blocks = [x]
    for i in range(1, max(OFF)+1):
        y = x * A
        # 2^31 = 1 mod p, two folds suffice for all valid states.
        x = (y & P) + (y >> 31)
        x = (x & P) + (x >> 31)
        if i in OFF:
            blocks.append(x)
    all_states = np.concatenate(blocks)
    targets, counts = np.unique(all_states, return_counts=True)
    assert digest(targets) == report['sorted_u32le_sha256']
    assert targets.size == report['coverage_num']
    duplicates = []
    for value in targets[counts>1]:
        pairs = [[OFF[k//len(seeds)], int(seeds[k%len(seeds)])]
                 for k in np.flatnonzero(all_states == value)]
        duplicates.append([int(value), pairs])

    gen = random.Random(report['null_seed'])
    draws = np.array([gen.randint(1, 2147483646) for _ in range(99999)], dtype=np.int64)
    assert digest(draws) == report['null_sha256']
    start = np.append(draws, 234899046)
    inverse_hits = []
    n_preimages = []
    for d in OFF:
        required = start*pow(A, -d, P) % P
        s = int(required[-1])
        assert s == report['predecessors'][str(d)]
        preimages = set().union(*required_raw(s))
        assert not preimages.intersection(hashes)
        n_preimages.append(sorted(preimages))
        for idx in np.flatnonzero(np.isin(required, seeds)):
            assert idx < len(draws)
            seed = int(required[idx])
            state = seed
            for _ in range(d):
                state = A*state % P
            assert state == draws[idx]
            inverse_hits.append((int(idx), state, seed, d))
    assert sorted([list(t) for t in {h[:2] for h in inverse_hits}]) == report['hits_index0']
    # Audit previous affirmative cases through the whole independently rebuilt union.
    plants = read('plants')['examples']
    assert all(t in targets and s*pow(A,d,P)%P == t for i,j,d,s,t in plants)
    with Path('data/derived/trigrams.csv').open() as f:
        first = {r['message']: int(r['digits_base5'], 5)
                 for r in csv.DictReader(f) if r['index']=='0'}
    labels = [first[('east' if i%2==0 else 'west') + str(i//2+1)] for i in range(9)]
    cond = conditional(labels, targets)
    result = dict(ordered_crc_values=len(hashes), required_raw_values=n_preimages,
                  distinct_required_raw=len(set().union(*n_preimages)), raw_hits=0,
                  scalar_equivalent_steps=int(len(seeds)*max(OFF)),
                  digest=digest(targets), multiplicities=Counter(counts.tolist()),
                  duplicate_targets=duplicates, inverse_null_hits=inverse_hits,
                  plant_targets=len(plants), conditional=cond, elapsed_s=time.perf_counter()-t0)
    (R / 'audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print({k:v for k,v in result.items() if not isinstance(v, list)})


if __name__ == '__main__':
    run()
