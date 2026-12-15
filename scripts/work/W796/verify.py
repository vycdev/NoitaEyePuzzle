"""Independent forward glyph transport, power, tie and fork checks."""
import csv
import hashlib
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from statistics import median
import core as c


def data(name):
    with (c.OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def obj(name):
    return json.loads((c.OUT/(name+'.json')).read_text())


def transport(rows,bases):
    # W777 verify.transport with signed clock differences instead of raw lag.
    # Work in glyph coordinates only. Directly test each unordered clock pair.
    answer = []
    for j,d,f in c.CELLS:
        B,S = bases[j!=0],c.MOVES[j]
        P = tuple(B[S[B.index(g)]] for g in c.I)
        neg = [P.index(g) for g in c.I]
        power = {0:c.I}
        for k in range(1,95):
            power[k] = [P[g] for g in power[k-1]]
            power[-k] = [neg[g] for g in power[1-k]]
        positive = [B[::2],B[1::2],B[:41],B[41:],B,[]][d]
        seen = []
        num = den = same = same_match = 0
        for t in range(48):
            cur = []
            for prefix in set(tuple(row[f:f+t+1]) for row in rows):
                g = prefix[-1]
                h = 2*sum(x in positive for x in prefix[:-1])-t
                cur.append((h,g))
                den += len(seen)
                for u,v in seen:
                    num += power[h-u][v]==g
                    if h==u:
                        same += 1
                        same_match += (g==v)
            seen.extend(cur)
        answer.append([num,den,same_match,same])
    return answer


def check_fields(r,pre=''):
    hit = all(int(r[pre+arm+'ge'])<=19 for arm in 'HS')
    assert int(r[pre+'hit'])==hit
    for arm in 'HS':
        assert int(r[pre+arm+'tie'])<=int(r[pre+arm+'ge'])
        val = int(r[pre+'num'])*(int(r['den1'])*int(r['den3'])//int(r[pre+'den']))
        assert (int(r[pre+arm+'99'])<val)==(int(r[pre+arm+'ge'])<=19)


def controls():
    check = c.checks()
    assert all(v==obj('checks')[k] for k,v in check.items())
    power = data('power')
    batch = data('batch')
    assert len(power)==1300 and len(batch)==16
    for r in power+batch:
        check_fields(r)
        check_fields(r,'fixed_')
        assert [int(r[k]) for k in ['den1','den3']]==[50918,56134]
    for r,(tag,l,a,i,u) in zip(power,c.cases()):
        assert (r['tag'],r['lang'],int(r['act']),int(r['given']))==(tag,l,a,i)
        assert r['tag'].startswith('U')==u
        assert int(r['given_hit'])==all(int(r['given_'+arm+'ge'])<=19 for arm in 'HS')
        assert r['given_hit']<=r['hit']
        for arm in 'HS':
            assert int(r['given_'+arm+'ge'])>=int(r[arm+'ge'])
    sums = {}
    ok = True
    for lang,q in c.STRATA:
        sub = [r for r in power if r['lang']==lang and int(r['act'])==q and r['tag'][0]=='T']
        hist = Counter(int(r['given']) for r in sub)
        assert len(sub)==200 and len(hist)==24 and set(hist.values())=={8,9}
        hits = [sum(int(r[k]) for r in sub) for k in ('hit','given_hit','fixed_hit')]
        ok &= min(hits[:2])>=160
        scores = [int(r['num'])/int(r['den']) for r in sub]
        sums[lang+str(q)] = hits+[min(scores),median(scores),sum(r['rank']=='1' for r in sub),
                                 sum(int(r['rank'])<=2 for r in sub)]
    for name,sub in [('U',power[800:]),('body',batch[:8]),('deck',batch[8:])]:
        if name=='U':
            assert len(sub)==500
            assert set(Counter(r['given'] for r in sub).values())=={20,21}
        scores = [int(r['num'])/int(r['den']) for r in sub]
        sums[name] = [sum(int(r[k]) for r in sub) for k in ('hit','fixed_hit')]+[min(scores),median(scores),max(scores)]
    ok &= sums['U'][0]<=10
    print(sums,'power',ok,'retries',sum(int(r['retries']) for r in power))
    return dict(passed=ok,hits=sums,deep_returns=sum(int(r['zero']) for r in power+batch))


def forks():
    rows = data('forks')
    assert len(rows)==288
    for r in rows:
        counts = [int(r[str(i)]) for i in range(1,41)]+[int(r['censored'])]
        assert sum(counts)==2000 and sum(counts[:4])==int(r['le4'])
        assert 0<=int(r['h_equal_le4'])<=min(int(r['h_equal']),int(r['le4']))
    out = {}
    for family in ['signed','fixed']:
        for k in range(1,5):
            sub = [r for r in rows if (r['move'].split('.')[-1] in ('plus','minus'))==(family=='fixed')
                   and int(r['k'])==k]
            n = len(sub)*2000
            same,fast,quick,cens = [sum(int(r[key]) for r in sub) for key in
                                   ('h_equal','h_equal_le4','le4','censored')]
            counts = [sum(int(r[str(i)]) for r in sub) for i in range(1,41)]+[cens]
            med = median(i+1 for i,v in enumerate(counts) for _ in range(v))
            out[family+str(k)] = [n,med,quick,cens,same,fast]
            print(family,k,n,med,quick,cens,same,fast,round(fast/same,4),
                  round((quick-fast)/(n-same),4) if n!=same else '-')
    return out


def eyes():
    o = obj('eyes')
    rows = c.m.scalar.load_trigrams()
    v = transport(rows,c.BASE)
    assert [r[0] for r in v]==o['counts']
    assert [r[1] for r in v]==o['den']*18
    assert o['counts'][24:]==[573,632,586,645,591,660,621,673,647,706,644,726]
    assert o['labels']==c.LABELS
    rates = [Fraction(a,b) for a,b,_,_ in v]
    prod = o['den'][0]*o['den'][1]
    assert [x*prod for x in rates]==o['scaled']
    print('cells',v)
    for h,(a,b,field) in enumerate([(0,24,'signed'),(24,36,'constant')]):
        r = o[field]
        top = max(rates[a:b])
        assert r[0]==rates.index(top,a,b) and Fraction(*r[1:3])==top
        print(field,c.LABELS[r[0]],float(top),r)
        for arm in range(2):
            x = o['arms'][arm]
            vals = sorted(Fraction(j,prod) for j in x['maxima'][h])
            assert len(vals)==1999
            assert r[3+3*arm:6+3*arm]==[sum(y>=top for y in vals),vals.count(top),vals[1979]*prod]
            assert x['per'][r[0]]<=r[3+3*arm]
            print(arm,'median',float(vals[999]),'99%',float(vals[1979]),'p',(1+r[3+3*arm])/2000)
        assert r[-1]==(max(r[3],r[6])<20)
    return v


def budget():
    sizes = {p.name:p.stat().st_size for p in c.OUT.iterdir()}
    assert max(sizes.values())<2**20 and sum(sizes.values())<5*2**20
    print(len(sizes),max(sizes.values()),sum(sizes.values()))


if __name__=='__main__':
    tic = time.monotonic()
    if sys.argv[1]=='forks':
        forks()
    elif sys.argv[1]=='controls':
        controls()
    elif sys.argv[1]=='eyes':
        c.m.dump('verify.json',dict(controls=controls(),forks=forks(),transport=eyes()))
    elif sys.argv[1]=='budget':
        budget()
    else:
        raise ValueError(sys.argv[1])
    print('elapsed',time.monotonic()-tic)
