"""Follow-up 2. Cross S01 bytes and CRCs with the W671 hash family."""
import json
import struct
import time
from collections import defaultdict, Counter
from itertools import product

import numpy as np

from common import (A, P, N, S, OFF, ORDERS, FOLDS, MASK, OUT, PARAMS,
                    dictionary, polynomial, nfc, read_pairs, prior_hashes,
                    both, fold, save, pm, nulls, predecessors, replay, sha)

ENC = ['utf-8', 'latin-1', 'utf-16le', 'utf-16be']
HASHES = [*PARAMS, 'FNV1a', 'djb2', '31']


def projection():
    """Bytes -> all (line1, field, case, encoding). Reversible input projection."""
    data = defaultdict(list)
    skips = Counter()
    for i, pair in enumerate(read_pairs(), 1):
        for j, text in enumerate(pair):
            text = nfc(text)
            valid = set()
            for s, case in zip((text, text.lower(), text.upper(), text.title()),
                               ('stored', 'lower', 'upper', 'title')):
                for enc in ENC:
                    try:
                        b = nfc(s).encode(enc)
                    except UnicodeEncodeError:
                        skips[enc] += 1
                        continue
                    data[b].append((i, j, case, enc))
                    valid.add(b)
            assert valid == {b for _, _, b in dictionary.byte_forms(text)}
    return data, skips


def hashes(data):
    for param in PARAMS.values():
        yield dictionary.crc(data, param)
    f, d, j = 2166136261, 5381, 0
    for b in data:
        f = ((f ^ b) * 16777619) & MASK
        d = (d*33 + b) & MASK
        j = (j*31 + b) & MASK
    yield from (f, d, j)


def independent(data):
    for name in PARAMS:
        yield polynomial(data, name)
    # FNV prime = 2^24 + 403. Use unbounded integers for the other recurrences.
    f = 0x811c9dc5
    for b in data:
        t = f ^ b
        f = ((t << 24) + 403*t) % 2**32
    yield f
    for a, bias in ((33, 5381), (31, 0)):
        yield (bias*a**len(data) + sum(b*a**i for i, b in enumerate(reversed(data)))) % 2**32


def check_prior():
    old = prior_hashes()
    count = 0
    for s, records in old.items():
        for text, name, fold_id in records:
            h = list(independent(text.encode()))[HASHES.index(name)]
            assert {'raw': h, 'mod': h%P, 'low31': h&P}[fold_id] == s
            count += 1
    return count


def cover(seeds, offsets=OFF):
    seeds = np.asarray(seeds, dtype=np.int64)
    values = np.empty((len(offsets), len(seeds)), dtype=np.uint32)
    for k, d in enumerate(offsets):
        values[k] = (pow(A, d, P)*seeds) % P
    return np.unique(values)


def summarize(targets, draws):
    hit = np.flatnonzero(np.isin(draws, targets, kind='sort'))
    return dict(count=len(targets), sorted_u32le_sha256=sha(targets.astype('<u4',copy=False).tobytes()),
                fraction=len(targets)/N, expected=len(draws)*len(targets)/N,
                null_hits=len(hit), null_indices=hit.tolist())


def table(data):
    crc = np.empty((len(data), len(HASHES)), dtype='<u4')
    for i, b in enumerate(data):
        row = list(hashes(b))
        assert list(independent(b)) == row
        crc[i] = row
    raw = np.stack((crc, crc.byteswap()), axis=-1)
    seeds = np.stack((raw%P, raw&P, 1+raw%N), axis=-1)
    return raw, seeds


def routes(data, seeds, wanted):
    """Expand a (seed,offset) hit to every spelling and conversion, including aliases."""
    keys = list(data)
    for d, s in wanted.items():
        for i, k, e, f in np.argwhere(seeds == s).tolist():
            yield dict(d=d, seed=s, spelling_indices=data[keys[i]], hash=HASHES[k],
                       order=ORDERS[e], fold=FOLDS[f])


def run():
    t0 = time.perf_counter()
    data, skips = projection()
    assert list(hashes(b'123456789'))[:12] == [p[-1] for p in PARAMS.values()]
    assert list(independent(b'123456789')) == list(hashes(b'123456789'))
    prior_checks = check_prior()
    raw, seeds = table(data)
    assert np.all((seeds>0) & (seeds<P))
    prior = list(prior_hashes())
    older = cover(prior, range(10))
    all_seeds = np.unique(seeds)
    targets = cover(all_seeds)
    draws = np.array(nulls(), dtype=np.uint32)
    summary = summarize(targets, draws)
    primary = json.loads((OUT/'origins.json').read_bytes())['groups']
    primary_seeds = np.unique([g[3] for g in primary])
    assert np.isin(primary_seeds, all_seeds, kind='sort').all()
    primary_targets = cover(primary_seeds)
    assert np.isin(primary_targets, targets, kind='sort').all()
    # Check every sampled control target by inverse powers and seed membership.
    x = np.append(draws.astype(np.int64), S)
    hits = np.zeros(x.size, dtype=bool)
    for d in OFF:
        hits |= np.isin((x*pow(A,-d,P)) % P, all_seeds, kind='sort')
    assert summary['null_indices'] == np.flatnonzero(hits[:-1]).tolist()
    # Separate reverse path: which raw 32-bit integers can give each predecessor?
    pre = predecessors(S, OFF)
    direct = list(routes(data, seeds, pre))
    candidate = {}
    for d,s in pre.items():
        possible = {h for base, step in [(s,P),(s,1<<31),(s-1,N)]
                    for h in range(base, 1<<32, step)}
        found = sorted(set(raw[np.isin(raw, list(possible), kind='sort')].tolist()))
        if found:
            candidate[d] = found
            replay(s, d, S)
    assert {r['d'] for r in direct} == set(candidate)
    assert bool(direct) == bool(hits[-1]) == (S in targets)
    # Canonical declaration order chooses a reproducible plant for every cell.
    index = {k: i for i, k in enumerate(data)}
    samples = {enc: [b for b, refs in data.items() if any(r[-1]==enc for r in refs)]
               for enc in ENC}
    nplants = 0
    for i, (k, enc, e, f) in enumerate(product(range(len(HASHES)), ENC, range(2), range(3))):
        b = samples[enc][(137*i+29) % len(samples[enc])]
        h = list(independent(b))[k]
        v = struct.unpack(('>I','<I')[e], struct.pack('>I',h))[0]
        s = fold(v)[f]
        assert s == int(seeds[index[b],k,e,f])
        d = OFF[i % len(OFF)]
        y = s
        for _ in range(d):
            y = pm(y)
        assert y == s*pow(A,d,P)%P
        assert np.searchsorted(targets, y) < len(targets) and targets[np.searchsorted(targets,y)] == y
        replay(s, d, y)
        nplants += 1
    per_hash = {}
    for k,h in enumerate(HASHES):
        u = np.unique(seeds[:, k, :, :])
        per_hash[h] = [len(u), len(cover(u))]
    overlaps = np.intersect1d(all_seeds, prior)
    result = dict(byte_origins=sum(map(len,data.values())), skipped_encodings=skips, byte_strings=len(data),
                  checks=12, independently_compared=len(data)*len(HASHES), plants=nplants,
                  legal_W671_hash_records_checked=prior_checks, menu_hashes=HASHES,
                  raw_routes=sum(map(len, data.values()))*90*len(OFF),
                  digest_bytes_hash_BE_or_LE_fold=sha(seeds.tobytes()), distinct_ordered_hashes=np.unique(raw).size,
                  seeds=all_seeds.size, pairs=all_seeds.size*len(OFF), per_hash_seeds_and_targets=per_hash,
                  W671_overlap_seeds=overlaps.tolist(), W671_pairs=len(overlaps)*4,
                  W671_targets=np.intersect1d(targets, older).size,
                  new_over_primary=len(targets)-len(primary_targets), coverage=summary,
                  hits=direct, raw_matches=candidate, elapsed_s=time.perf_counter()-t0)
    save('expanded.json', result)
    print({k:v for k,v in result.items() if k not in ('coverage','W671_overlap_seeds')})
    print({k:v for k,v in summary.items() if k!='null_indices'})


if __name__ == '__main__':
    run()
