"""Tail resolution, strict conditioning and cross-policy power from independent draws."""
import json
from collections import Counter
import itertools
import time

from generate import label
from model import TMP, OUT, W, L, save, scores
from precision import REC, masks
from test import MENUS,SIX

POLICIES = ('P','one','five')


def bound(n,k):
    # 99% simultaneous for 18 x 2 samples x 2 directions.
    alpha=.01/(2*72)
    return [k,1-W.cp_upper(n-k,n,alpha),W.cp_upper(k,n,alpha)]


def rank_table(hist):
    out=[]
    for h in hist:
        n=sum(h.values())
        lo=0
        vals={}
        for i in range(max(h)+1):
            hi=n-lo
            lo+=h[i]
            vals[i]=min(n+1,2*(min(lo,hi)+1))
        out.append(vals)
    return out


def evaluate(hist,others,tests,e):
    n=sum(hist[0].values())
    rank=rank_table(hist)
    def factors(r):
        return [v.get(x,2) for v,x in zip(rank,r)]
    def testcount(rows,idx):
        threshold=(n+1)//(100*len(idx))
        return sum(any(rank[j].get(row[j],2)<=threshold for j in idx) for row in rows)
    out={}
    for name,idx in tests.items():
        rejections={m:[testcount(rows,idx),len(rows)] for m,rows in others.items()}
        p=min(1,min(factors(e)[i] for i in idx)*len(idx)/(n+1))
        out[name]=dict(reject_n=rejections,p=p)
    return dict(n=n,individual=[v/(n+1) for v in factors(e)],**out)


def aggregate(c,nref,nown,eye_masks):
    src=TMP/('precision_'+label(c)+'.dat')
    raw=src.read_bytes()
    assert len(raw)==(nref+nown)*REC.size
    hist=[[Counter() for _ in range(7)] for _ in range(2)]
    ks=[Counter() for _ in range(5)]
    select=Counter()
    for rec in REC.iter_unpack(memoryview(raw)[:nref*REC.size]):
        r,s,t,d,strict,run,m,k,ne,x1,x2=rec
        if c[0]=='one':
            assert m<=4*k
        for h,x in zip(hist[0],rec):
            h[x]+=1
        if strict==18:
            for h,x in zip(hist[1],rec):
                h[x]+=1
        ks[k][m]+=1
        if ne==7:
            select['seven_unequal']+=1
            if m==13:
                select['M13_and_seven']+=1
        if x1==eye_masks[0]:
            select['mask1']+=1
        if x2==eye_masks[1]:
            select['mask2']+=1
            if x1==eye_masks[0]:
                select['both']+=1
                if m==13:
                    select['both_M13']+=1
                    if strict==18:
                        select['both_M13_strict']+=1
    assert sum(hist[0][0].values())==nref
    def band(h):
        n=sum(h.values())
        return dict(n=n,lo=bound(n,sum(v for x,v in h.items() if x<=13)),
                    hi=bound(n,sum(v for x,v in h.items() if x>=13)))
    extra=dict(all=band(hist[0][-1]),k4=band(ks[4]),max_m_by_k=[max(z,default=None) for z in ks[1:]],
               strict_zero=hist[0][4][0],matches=select,M=hist[0][6],S5s=hist[0][4])
    own=[z[:7] for z in REC.iter_unpack(memoryview(raw)[nref*REC.size:])]
    return hist,extra,own


def run():
    begin=time.monotonic()
    info=json.loads((OUT/'precision.json').read_text())
    ctrl=json.loads((OUT/'controls.json').read_text())
    e=scores(L.EYES)
    eye_masks=masks(L.EYES)
    assert eye_masks==(15+(15<<8),15+(1<<7)+(7<<11)+(3<<15)+(1<<20))
    cells={}
    for lang,a in itertools.product(('EN','FI'),[50,75,100]):
        batch={m:aggregate((m,lang,a),info['nref'],info['nown'],eye_masks) for m in POLICIES}
        for m,(hist,extra,own) in batch.items():
            others={k:o for k,(_,_,o) in batch.items()}
            strict={k:[z for z in v if z[4]==18] for k,v in others.items()}
            others.update(G8=ctrl['G8']['P_'+lang],matched=ctrl['G8'][m+'_'+lang],N3=ctrl['N3'])
            unconditional=evaluate(hist[0],others,MENUS,e)
            conditional=evaluate(hist[1],strict,dict(six=SIX),e)
            name=label((m,lang,a))
            cells[name]=dict(**extra,full=unconditional,conditioned=conditional)
            print(name,extra['all']['hi' if m=='one' else 'lo'],unconditional['seven'],
                  conditional['n'],conditional['six'],flush=True)
    save('estimate',dict(eye_masks=eye_masks,cells=cells,elapsed=round(time.monotonic()-begin,3)))


if __name__=='__main__':
    run()
