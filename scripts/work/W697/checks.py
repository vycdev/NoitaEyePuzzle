"""W697 checks before any eye decoding: deal/end states, W675 control, certification, independent draw replay,
scale-vs-count separation, forced retry, bilingual plants with two decoders."""
import json, os, sys, time, hashlib
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w697lib as L

t0 = time.time()
R = {}
# 1. deal
D = None
for mode in ('poro', 'exact'):
    for sing in (False, True):
        d, st = L.deal(mode, sing)
        assert d[74:] == L.C0, (mode, sing)
        if D is None: D = d
        assert d == D
        assert st.n == (83 if sing else 82)
        assert st.s == (L.H83 if sing else L.H82), (mode, sing, st.s)
        R['deal_%s_%s' % (mode, 'singleton' if sing else 'plain')] = dict(draws=st.n, end=st.s, tail_ok=True)
R['D'] = D
print('deal ok', time.time() - t0)

# 2. build everything
banks = {}
for mode in ('poro', 'exact'):
    for v in L.VARIANTS:
        banks[(mode, v)] = L.build_banks(mode, v)
print('built', time.time() - t0)

# 3. W675 control: V0 exact shared banks == W675 legal.py 'continue' banks
ref = json.load(open(os.path.join(L.HERE, 'w675_ref_banks.json')))
match = 0
for b in banks[('exact', 'V0_none_control')]:
    if b['m']: continue
    key = '%d_%s_%s' % (b['A'], 'mix' if b['mixed'] else 'plain', b['kind'])
    rb = ref[key]
    assert rb['read'] == b['read'] and rb['qs'] == b['qs'], key
    assert rb['used'] == b['draws'], (key, rb['used'], b['draws'])
    match += 1
R['w675_control_banks_identical'] = match
print('W675 control', match)

# 4. certify every bank, all ordered pairs
pairs = 0; capped = 0; nb = 0
for k, bl in banks.items():
    for b in bl:
        if b.get('capped'):
            capped += 1; continue
        pairs += L.certify(b); nb += 1
R['certified_banks'] = nb; R['ordered_pairs'] = pairs; R['capped_banks'] = capped
print('certified', nb, pairs, 'capped', capped)

# 5. independent draw replay: states by jump-ahead, cuts by exact rational and Fraction-emulated poro doubles
CF = Fraction(L.SCALE)
def poro_emul(i, s):
    u = Fraction(float(Fraction(s) * CF))          # fl(s * c)
    t = Fraction(float(Fraction(i) * u))           # fl(i * u)
    v = float(t + Fraction(1, 2))                  # fl(t + 0.5)
    return int(v)
ndraw = 0; scale_diff = {}
for (mode, v), bl in banks.items():
    for b in bl:
        s = b['start']
        for (st, i, j) in b['log']:
            s = s * L.G % L.P
            assert st == s
            je = (i * s + L.P // 2) // L.P
            if mode == 'exact':
                assert j == je
            else:
                assert j == poro_emul(i, s), (i, s, j)
                if j != je:
                    scale_diff.setdefault(v, []).append((i, s, j, je))
            ndraw += 1
R['draws_replayed'] = ndraw
R['poro_vs_exact_cut_differences'] = {v: len(x) for v, x in scale_diff.items()}
R['poro_vs_exact_examples'] = {v: x[:5] for v, x in scale_diff.items()}
print('replayed', ndraw, 'scale diffs', R['poro_vs_exact_cut_differences'], time.time() - t0)

# 6. do poro and exact banks differ?
bank_diff = {}
for v in L.VARIANTS:
    n = 0
    for a, b in zip(banks[('poro', v)], banks[('exact', v)]):
        if (a['read'], a['qs']) != (b['read'], b['qs']): n += 1
    bank_diff[v] = n
R['banks_differing_poro_vs_exact'] = bank_diff
# call-count effect: how many banks differ between variants (poro)
cc = {}
base = banks[('poro', 'V0_none_control')]
for v in L.VARIANTS:
    cc[v] = sum((a['read'], a['qs']) != (b['read'], b['qs']) for a, b in zip(banks[('poro', v)], base))
R['banks_differing_from_V0_poro'] = cc
# shared draws: does any non-control bank coincide with a V0 bank (alias)?
seen = {}
for v in L.VARIANTS:
    for b in banks[('poro', v)]:
        if b.get('capped'): continue
        h = hashlib.sha256(json.dumps([b['read'], b['qs']]).encode()).hexdigest()
        seen.setdefault(h, []).append(v + ':' + str(b['A']) + ('mix' if b['mixed'] else 'plain') + b['kind'])
R['alias_groups'] = [x for x in seen.values() if len(x) > 1]
print('bank diffs', bank_diff, cc, 'aliases', len(R['alias_groups']))

# 7. rejections / forced retry
rej = {}
forced = None
for v in L.VARIANTS:
    for b in banks[('poro', v)]:
        if b['m']:
            rej[v + ':%d%s%s' % (b['A'], 'mix' if b['mixed'] else 'plain', b['kind'])] = b['rejections']
            if forced is None and b['first_reject']:
                a, att, q = b['first_reject']
                p = b['read'][a]
                assert any(q[t] == p for t in b['read'])        # the rejected product really violates the rule
                assert all(b['qs'][a][t] != p for t in b['read'])  # the accepted one passes
                forced = dict(bank=v + ' A=%d %s %s' % (b['A'], 'mixed' if b['mixed'] else 'plain', b['kind']),
                              letter=a, attempt=att, reader=p,
                              violating_slots=[t for t in b['read'] if q[t] == p])
R['transposition_rejections_poro'] = rej
R['forced_retry_example'] = forced
R['max_draws_per_bank'] = max(b['draws'] for bl in banks.values() for b in bl)
print('forced', forced)

# 8. plants: Kalevala EN (A=27) and FI (A=30), both namings, eye body lengths, two decoders
plants = 0
texts = {27: L.prose(os.path.join(L.HERE, 'kal_en.txt'), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
         30: L.prose(os.path.join(L.HERE, 'kal_fi.txt'), 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')}
for (mode, v), bl in banks.items():
    for bi, b in enumerate(bl):
        if b.get('capped'): continue
        A = b['A']
        for book in L.BOOKS[A]:
            for k, n in enumerate(L.LENS):
                off = 5000 + 1777 * k + 131 * bi
                txt = texts[A][off:off + n - 1]
                pt = [book.index(ch) for ch in txt]
                ct = L.encode(D, b['read'], b['qs'], pt)
                assert all(x != y for x, y in zip(ct, ct[1:]))
                o1, ok1 = L.decode_phys(D, b['read'], b['qs'], ct)
                o2, ok2 = L.decode_inv(D, b['read'], b['qs'], ct)
                assert ok1 and ok2 and o1 == pt == o2
                plants += 1
        # impossible-symbol control: a card that is never at a reader at step 0
        bad = next(c for j, c in enumerate(D) if j not in set(b['read']))
        assert not L.decode_phys(D, b['read'], b['qs'], [bad])[1] and not L.decode_inv(D, b['read'], b['qs'], [bad])[1]
R['plants_round_trip'] = plants
print('plants', plants, time.time() - t0)
R['seconds'] = round(time.time() - t0, 1)
json.dump(R, open(os.path.join(L.HERE, 'checks.json'), 'w'), indent=1)
# keep banks for the eye run (compact, without logs)
keep = {'%s|%s' % k: [{x: y for x, y in b.items() if x not in ('log',)} for b in bl] for k, bl in banks.items()}
json.dump(keep, open(os.path.join(L.HERE, 'banks.json'), 'w'))
print('done', R['seconds'])
