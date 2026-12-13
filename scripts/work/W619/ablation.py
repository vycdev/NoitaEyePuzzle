"""Paired primary ablations and frequency-conditioned alias reference."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import product
from statistics import mean
import json,time,sys
from scale import aggregate
from transfer import (OUT,K,F,PAIRS,packets,rng,verse,aliases,draw,table,direct,residual,select)

def conditional(w,key):
    counts=Counter(m[j] for m,f in zip(w,F) for j in f)
    group=[-1 if a==66 else counts[a] for a in K]
    bins=defaultdict(list)
    for a,c in enumerate(group): bins[c].append(key[a])
    rates={}
    for i,g in bins.items():
        for j,h in bins.items():
            same=i==j
            den=len(g)*(len(h)-same)
            if not den: continue
            u,v=Counter(g),Counter(h)
            num=sum(n*(v[c]-same) for c,n in u.items())
            ref=[a==b for x,a in enumerate(g) for y,b in enumerate(h) if not same or x!=y]
            assert len(ref)==den and sum(ref)==num
            rates[i,j]=Fraction(num,den)
    return [rates[group[a],group[b]] for a,b in PAIRS]

def choices(y,tag,i):
    t=table(y,tag+'-base',i)
    assert direct(y)==t[0]
    r=residual(t)
    return dict(residual=select(r),raw=select(t[0]),expected=select([199*x-v for x,v in zip(t[0],r)]))

def evaluate(data,idx):
    values,_=aggregate([data],idx)
    return values[1][0]

def ci(rows,gen):
    diffs=[]
    for row in rows:
        a,b=row['residual'],row['raw']
        diffs.append((a[0]-b[0],int(a[2]<10)-int(b[2]<10)))
    v=[list(zip(*gen.choices(diffs,k=len(diffs)))) for _ in range(1999)]
    result=[]
    for j,d in enumerate([34,1]):
        stats=sorted(mean(x[j])/d for x in v)
        result.append([mean(x[j] for x in diffs)/d,stats[49],stats[1949]])
    return result

def run(lang):
    start=time.monotonic()
    book=verse.book(lang)
    rows=[]
    contributions={m:Counter() for m in ['cycle','iid']}
    seen={m:Counter() for m in contributions}
    stored=json.loads((OUT/(lang+'.json')).read_text())['rows']
    for i in range(64):
        for tag,key,other,a,b,c in packets(lang,book,i):
            mode=tag.split('-')[-1]
            flags=aliases(key)
            u,v=[draw(y,F,rng(tag+'-twin'+j,i)) for y,j in [(a,'A'),(b,'B')]]
            picks=choices(a,tag+'-A',i)
            noise=choices(u,tag+'-U',i)
            rec=stored[len(rows)]
            assert rec['lists']==[picks['residual'],noise['residual']]
            held=[]
            for j,y in zip('BCV',[b,c,v]):
                z=table(y,tag+'-'+j+'-test',i)
                assert z[0]==direct(y)
                held.append(([0]*len(PAIRS),z))
            expected=conditional(a,key)
            row=dict(mode=mode,i=i)
            for k,idx in picks.items():
                row[k]=[sum(flags[q] for q in idx),float(sum(expected[q] for q in idx)),
                        evaluate(held[0],idx),evaluate(held[1],idx),evaluate(held[2],noise[k])]
            assert row['residual'][2:]==[rec[x][0] for x in ['shared','changed','twin']]
            for j,y,idx in [('B',b,picks['residual']),('V',v,noise['residual'])]:
                r=residual(table(y,tag+'-'+j+'-base',i))
                common=set(idx)&set(select(r))
                assert len(common)==rec['shared' if j=='B' else 'twin'][5]
                row[j]=[len(common),sum(flags[q] for q in common)]
                if j=='B':
                    for q in idx:
                        pair=''.join(sorted(key[a] for a in PAIRS[q]))
                        contributions[mode][pair]+=r[q]
                        seen[mode][pair]+=1
            rows.append(row)
    intervals={}
    for mode in contributions:
        cases=[x for x in rows if x['mode']==mode]
        intervals[mode]=ci(cases,rng('bootstrap-'+lang+'-'+mode,0))
        assert sum(contributions[mode].values())==sum(x['shared'][2] for x in stored if x['mode']==mode)
        assert sum(v for p,v in contributions[mode].items() if p[0]==p[1])==sum(
            x['shared'][4] for x in stored if x['mode']==mode)
    data=dict(rows=rows,intervals=intervals,contributions=contributions,seen=seen,seconds=time.monotonic()-start)
    (OUT/('ablation_'+lang+'.json')).write_text(json.dumps(data,ensure_ascii=False)+'\n')
    print(lang,data['seconds'],intervals,flush=True)
if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
