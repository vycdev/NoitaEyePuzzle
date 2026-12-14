"""Follow-up 1. Independent marginal training and empirical product calibration."""
from bisect import bisect_right
from collections import Counter
import json
import math
import time

from audit import unpack
from generate import label
from model import CELLS, TMP, OUT, save, scores, L
from test import data, MENUS, tails


def factors(ref,v):
    return [min(5001,2*(1+min(t))) for t in tails(ref,v)]


def combine(vec,idx):
    return math.prod(vec[i] for i in idx)


def logvalue(vec,idx):
    return sum(math.log(vec[i]/5001) for i in idx)


def simultaneous(c,raw):
    hit = Counter()
    by_k = {}
    with (TMP/(label(c)+'_ref.bin')).open('rb') as f:
        for record in raw:
            r,s,_,_,strict,run,m,_,_,k = record
            rows = unpack(f)
            n = sum(x!=y for x,y in zip(rows[6][25:43],rows[8][25:43]))
            assert m<=n*2
            if c[0]=='one':
                assert m<=4*k
            u = by_k.setdefault(k,Counter())
            u['n']+=1
            u['maxM']=max(m,u['maxM'])
            u['M_ge13']+=m>=13
            u['n_ge7']+=n>=7
            u['M_eq13']+=m==13
            u['n_eq7']+=n==7
            u['both_eq']+=m==13 and n==7
            if r==4 and run>=13:
                hit['returns_long']+=1
                for direction,good in [('hi',m>=13),('lo',m<=13)]:
                    if good:
                        hit[direction]+=1
                        if s<=53:
                            hit[direction+'_s2']+=1
                            hit[direction+'_s2_strict']+=strict==18
    return dict(conjunction=hit,by_first_k=by_k)


def run(c,controls,eye):
    raw = json.loads((TMP/(label(c)+'_ref.json')).read_text())
    out = simultaneous(c,raw)
    train = [sorted(v) for v in zip(*(row[:7] for row in raw[:5000]))]
    m,l,_ = c
    hold = [factors(train,v[:7]) for v in raw[5000:]]
    checks = dict(own=data(c,'own'),G8=controls['G8']['P_'+l],
                  matched=controls['G8'][m+'_'+l],N3=controls['N3'])
    for name,idx in MENUS.items():
        ref = sorted(combine(z,idx) for z in hold)
        def p(row):
            return (1+bisect_right(ref,combine(factors(train,row),idx)))/5001
        check = {k:sum(p(v)<=.005 for v in rows) for k,rows in checks.items()}
        ok = check['own']<=10 and check['G8']>=400
        v = factors(train,eye)
        alt = (1+sum(logvalue(z,idx)<=logvalue(v,idx)+1e-12 for z in hold))/5001
        result = p(eye)
        assert result==alt
        out[name] = dict(rejections=check,eligible=ok,p=result,flag=ok and result<=.005)
    return out


if __name__=='__main__':
    begin=time.monotonic()
    checks=json.loads((OUT/'controls.json').read_text())
    eye = json.loads((OUT/'target.json').read_text())['eye']
    assert list(scores(L.EYES))==eye
    result={}
    for c in CELLS:
        r=run(c,checks,eye)
        result[label(c)]=r
        print(label(c),r['seven'],r['six'],r['conjunction'],flush=True)
    save('joint',dict(cells=result,seconds=round(time.monotonic()-begin,3)))
