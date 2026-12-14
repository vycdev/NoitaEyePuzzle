"""W681 primary frozen screen. A state may have many origins and target offsets."""
import time
from collections import Counter, defaultdict
from itertools import product
import zlib

from common import (A, P, N, S, OFF, CRCS, ORDERS, FOLDS, MASK, OUT,
                    old, polynomial, nfc, read_pairs, spellings, check_registry,
                    prior_hashes, both, fold, save, pm, nulls, compare,
                    predecessors, verify_deal, replay, u32digest)


def check_hashes(words):
    assert (old.P, old.A) == (P, A)
    for data in [b'', b'123456789', bytes(range(256)), *words]:
        h1, h2 = polynomial(data, 'BZIP2'), polynomial(data, 'ISO-HDLC')
        assert h1 == old.crc_bzip2(data) and h2 == zlib.crc32(data)
        if data == b'123456789':
            assert (h1, h2) == (0xfc891918, 0xcbf43926)
        if not data:
            assert h1 == h2 == 0
    for data in words:
        s = data.decode()
        for i, (name, _) in enumerate(old.RECIPES):
            got = old.seed_recipe(dict(literal=s, normalized=s), i)
            h = polynomial(data, name)
            assert got['crc_unsigned'] == h and got['seed'] == 1 + h % N
    for h, expected in [(0, (0, 0, 1)), (P, (0, P, 2)), (N, (N, N, 1)),
                        (2*P, (0, N, 3)), (MASK, (1, P, 4))]:
        assert fold(h) == expected
    return dict(polynomial_agreements=2*(len(words)+3), old_recipes=len(words)*4,
                boundary_vectors=5)


def catalog(words):
    """For each word index the 12 seed columns are CRC, endian, fold (fastest)."""
    indexes = list(product(CRCS, ORDERS, FOLDS))
    groups, origins = [], defaultdict(list)
    rejected = []
    for i, (data, refs) in enumerate(words.items()):
        hs = [old.crc_bzip2(data), zlib.crc32(data)]
        seeds = [s for h in hs for v in both(h) for s in fold(v)]
        groups.append([data.decode(), refs, hs, seeds])
        for j, s in enumerate(seeds):
            if 1 <= s <= N:
                origins[s].append((i, j))
            else:
                rejected.append((i, j, s))
    save('origins.json', dict(offsets=OFF, columns=indexes,
         row=['NFC spelling', 'source references', 'unsigned CRCs', 'seeds'],
         reference='6*(line1-1) + 3*(word=0,seed_spelling=1) + stored=0/lower=1/upper=2',
         groups=groups, rejected=rejected), compact=True)
    return groups, indexes, origins, rejected


def forward(seeds, offsets):
    return {s*c % P for c in [pow(A, d, P) for d in offsets] for s in seeds}


def plants(groups, columns, origins, targets):
    """Generate targets with independent CRC, endian, conversion and stream."""
    seen, nblocks = [], 0
    for i, ((j, (name, order, f)), d) in enumerate(product(enumerate(columns), OFF)):
        row = (i*37+1) % len(groups)
        text, refs, hs, _ = groups[row]
        h = polynomial(text.encode(), name)
        if order == 'LE':
            h = int.from_bytes(h.to_bytes(4, 'little'), 'big')
        s = {'mod': divmod(h, P)[1], 'low31': h % (1 << 31),
             'one': h - N*(h//N) + 1}[f]
        assert (row, j) in origins[s]
        x = s
        for _ in range(d):
            x = pm(x)
        assert x in targets and predecessors(x, [d])[d] == s
        nblocks += replay(s, d, x)
        seen.append((row, j, d, s, x))
    return dict(routes=len(seen), unique_targets=len({r[-1] for r in seen}),
                setup_swap_blocks=nblocks, examples=seen)


def run():
    t0 = time.perf_counter()
    pairs = list(read_pairs())
    words = spellings(pairs)
    controls = check_hashes(words)
    controls['rebuilt'] = check_registry(pairs)
    groups, cols, origins, rejected = catalog(words)
    targets = forward(origins, OFF)
    known = prior_hashes()
    prior = forward(known, range(10))
    overlap = {s: [known[s], origins[s]] for s in sorted(known.keys() & origins.keys())}
    overlap_target = prior & targets
    assert S not in prior
    control = plants(groups, cols, origins, targets)
    save('plants.json', control)
    draws = nulls()
    comparison = compare(targets, draws)
    deal = verify_deal()
    save('deal.json', deal)
    pre = predecessors(S, OFF)
    hits = []
    for d, s in pre.items():
        if s in origins:
            replay(s, d, S)
            hits.append(dict(offset=d, seed=s, routes=origins[s], old=S in prior))
    assert bool(hits) == (S in targets)
    multiplicities = {s: sum(len(groups[i][1]) for i, j in paths)
                      for s, paths in origins.items()}
    crc_split = {}
    for c in CRCS:
        seeds = {s for s, paths in origins.items() if any(cols[j][0]==c for i, j in paths)}
        crc_split[c] = [len(seeds), len(forward(seeds, OFF))]
    summary = dict(source_rows=len(pairs), raw_unique=[len(set(col)) for col in zip(*pairs)],
        nfc_changes=sum(nfc(x)!=x for pair in pairs for x in pair),
        distinct_spellings=len(words), ref_counts=Counter(map(len, words.values())),
        raw_routes_before_offset=len(pairs)*6*len(cols),
        collapsed_routes_before_offset=len(groups)*len(cols),
        rejected=rejected, legal_source_routes=sum(multiplicities.values()),
        distinct_seeds=len(origins), seeds_by_raw_multiplicity=Counter(multiplicities.values()),
        seeds_by_spelling_recipe_multiplicity=Counter(map(len, origins.values())),
        crc_seed_target_split=crc_split, offset_count=len(OFF),
        raw_with_offsets=sum(multiplicities.values())*len(OFF),
        distinct_pairs=len(origins)*len(OFF), sorted_u32le_sha256=u32digest(sorted(targets)),
        overlap=dict(W671_legal_seeds=len(known), W671_targets=len(prior),
                     shared_seeds=len(overlap), shared_pairs=len(overlap)*len(set(OFF)&set(range(10))),
                     shared_offsets=sorted(set(OFF)&set(range(10))), shared_targets=len(overlap_target),
                     new_targets=len(targets-prior), details=overlap),
        checks=controls, predecessors=pre, hits=hits,
        null_seed=68120261214, n_draws=len(draws), null_sha256=u32digest(draws),
        **comparison, elapsed_s=time.perf_counter()-t0)
    save('primary.json', summary)
    for k, v in summary.items():
        if k not in ('overlap', 'hits_index0'):
            print(k, v)
    print({k:v for k,v in summary['overlap'].items() if k != 'details'})
    print('deal', deal['first'], deal['after9'], deal['H'])
    print('plants', {k:v for k,v in control.items() if k!='examples'})


if __name__ == '__main__':
    run()
