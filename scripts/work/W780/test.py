"""Controls first. Exact integer decisions, separately recomputed by marginal counts."""
import json
import statistics
import time
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import product

from model import CELLS, TMP, L, W, D, build, encode, nc_key, save, scores, stream, NAMES
from audit import check_cell, check_text, independent
from generate import label

SEVEN = tuple(range(7))
SIX = (0,1,2,3,5,6)
MENUS = {'seven':SEVEN,'six':SIX}


def data(cell,split):
    return [row[:7] for row in json.loads((TMP/(label(cell)+'_'+split+'.json')).read_text())]


def reference(cell):
    rows = data(cell,'ref')
    assert len(rows)==10000
    return [sorted(col) for col in zip(*rows)]


def tails(ref,row):
    return [(bisect_right(col,x),len(col)-bisect_left(col,x)) for col,x in zip(ref,row)]


def decision(pairs,which):
    least = min(min(pairs[i]) for i in which)
    return 200*len(which)*(1+least)<=10001


def joint(pairs,which):
    return min(1,2*len(which)*(1+min(min(pairs[i]) for i in which))/10001)


def describe(ref,row):
    terms = tails(ref,row)
    return dict(inclusive=terms,p=[min(1,2*(1+min(z))/10001) for z in terms],
                **{name:dict(p=joint(terms,which),reject=decision(terms,which))
                   for name,which in MENUS.items()})


def crosscheck(col,x):
    return sum(t<=x for t in col),sum(t>=x for t in col)


def rejection_rates(ref,rows):
    # Compare every result with a test based on extreme order statistics.
    z = {name:0 for name in MENUS}
    for r in rows:
        pairs = tails(ref,r)
        for name,idx in MENUS.items():
            reject = decision(pairs,idx)
            limit = 7 if name=='seven' else 8
            assert reject==any(r[i]<ref[i][limit-1] or r[i]>ref[i][-limit] for i in idx)
            z[name]+=int(reject)
    return z


def g8(m,lang):
    tests = []
    rng = stream('g8',m,lang)
    for i in range(500):
        tx,k,_,_ = build(rng,lang,m)
        rows,_ = L.encode_packet('G8',rng,tx,lang)
        stats = scores(rows)
        if i<100:
            check_text(tx,m,k)
            assert stats==independent(rows)
        tests.append(stats)
    return tests


def x4():
    results = {}
    for lang,a,k in product(('EN','FI'),(50,75,100,'G8'),range(1,5)):
        rng = stream('x4',lang,a,k)
        book,alpha = L.TEXT[lang]
        offsets = []
        for i in range(2000):
            tx = W.make_pair(rng,book,k)
            if a=='G8':
                rows,_ = L.encode_packet('G8',rng,tx,lang)
            else:
                rows = encode(tx,nc_key(len(alpha),rng,a/100))
            diff = [u!=v for u,v in zip(rows[0][21:],rows[1][21:])]
            x = W.xq(diff,4)
            assert diff[0] and len(diff)==60
            eq = ''.join('0' if d else '1' for d in diff)
            found = eq.find('1111',1,44)
            assert (None if found==-1 else found)==x
            offsets.append(41 if x is None else x)
        med = statistics.median(offsets)
        results[label((lang,a,k))] = dict(n=2000,median=med if med<=40 else '>40',
                    count_le4=sum(t<=4 for t in offsets),censored=offsets.count(41))
    return results


def controls():
    begin = time.monotonic()
    checks = {label(c):check_cell(c) for c in CELLS}
    print('Independent replay complete',round(time.monotonic()-begin,3),flush=True)
    save('audit',checks)
    g = {(m,l):g8(m,l) for m,l in product(('P','one','five'),('EN','FI'))}
    r = stream('n3')
    n3 = []
    for _ in range(99):
        rows = L.n3_packet(r)
        s = scores(rows)
        assert s==independent(rows)
        n3.append(s)
    checks = {}
    for c in CELLS:
        m,l,a = c
        ref = reference(c)
        own = data(c,'own')
        assert len(own)==500
        own_rej = rejection_rates(ref,own)
        orig = rejection_rates(ref,g['P',l])
        matched = rejection_rates(ref,g[m,l])
        n3r = rejection_rates(ref,n3)
        checks[label(c)] = {name:dict(own=own_rej[name],G8=orig[name],matched=matched[name],
                          N3_accept=99-n3r[name],power=own_rej[name]<=10 and orig[name]>=400)
                          for name in MENUS}
        print(label(c),checks[label(c)],flush=True)
    save('controls',dict(cells=checks,N3=n3,G8={label(c):v for c,v in g.items()},
                         seconds=round(time.monotonic()-begin,3)))
    return checks


def target(checks):
    e = scores(L.EYES)
    assert e==independent(L.EYES)
    print('eyes',e)
    r = stream('invariance')
    variants = []
    for _ in range(8):
        variants.append(scores(L.relabelled(r)))
    for i in range(8):
        deck = r.sample(D[:74],74)+D[74:]
        assert sorted(deck)==list(range(83)) and deck[74:]==[z[0] for z in L.EYES]
        # Score the unchanged glyphs and also test actual deck substitution on a plant.
        variants.append(scores(L.EYES))
        tx,_,_,_ = build(r,'EN','P')
        key = nc_key(27,r,0.75)
        assert scores(encode(tx,key,deck))==scores(encode(tx,key))
    assert variants==[e]*16
    cells = {}
    decisions = {}
    for c in CELLS:
        ref = reference(c)
        t = describe(ref,e)
        assert all(describe(ref,v)==t for v in variants)
        for i,x in enumerate(e):
            assert crosscheck(ref[i],x)==t['inclusive'][i]
        t['bands'] = [[col[i] for i in (0,249,4999,9749,9999)] for col in ref]
        key = label(c)
        for name in MENUS:
            power = checks[key][name]['power']
            t[name]['status'] = 'UNKNOWN' if not power else ('reject' if t[name]['reject'] else 'survive')
        print(key,t['seven'],t['six'],t['inclusive'])
        cells[key] = t
    for name in MENUS:
        decisions[name] = {m:all(cells[label(c)][name]['status']=='reject' for c in CELLS if c[0]==m)
                           for m in ['P','one','five']}
    save('target',dict(names=NAMES,eye=e,independent=True,relabels=8,heads=8,excluded=decisions,cells=cells))
    print('excluded',decisions)


if __name__=='__main__':
    begin = time.monotonic()
    checks = controls()
    save('x4',x4())
    print('all controls done',round(time.monotonic()-begin,3),flush=True)
    target(checks)
    print('elapsed',round(time.monotonic()-begin,3))
