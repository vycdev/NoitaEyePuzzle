"""Audit direct reads, canonical first-index patterns, misses and full menu tails."""
from prepare610 import *
import csv
from collections import defaultdict

def firsts(x):
    first={}
    return [first.setdefault(c,i) for i,c in enumerate(x)]

def conflict(x,y,homo):
    if not homo:
        assert firsts(x)!=firsts(y)
    for j in range(len(y)):
        for i in range(j):
            if (not homo or y[i]==y[j]) and (x[i]==x[j])!=(y[i]==y[j]):
                return i,j
    return None

def readints(path):
    return [tuple(map(int,s.split())) for s in path.read_text().splitlines()]

def verify():
    miss=readints(D/'miss')
    assert len(set(m[:5] for m in miss))==len(miss)==756
    chart,targets=prior.eyes()
    info=json.loads((O/'inputs.json').read_text())
    yall=[[ord(c)-33 for c in y] for y in (D/'packets').read_text().splitlines()]
    assert len(yall)==900 and yall[:9]==targets
    for p,y in enumerate(yall):
        assert sorted(y)==sorted(targets[p%9]) and prior.legal(y,chart.index(66))
    hits=readints(D/'hits')
    assert len(hits)==len(set(hits))
    checked=0
    with (D/'transforms').open('rb') as wire, (O/'miss.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('edition lang d mode panel runo offset i j ri rj token_i token_j src_i src_j'.split())
        for alt in (False,True):
            for h,(lang,runs) in enumerate(books(alt)):
                alpha=info[lang]['alpha']
                for r,run in enumerate(runs,1):
                    for d in range(7):
                        rows=[m for m in miss if m[:3]==(-int(alt),h,d) and m[5]==r]
                        if alt and not rows:continue
                        for flag in (0,1):
                            x,ids,t=transform(run,d,flag)
                            if not alt:
                                encoded=bytes(alpha.index(c)+32*z for c,z in t)
                                assert wire.read(len(x))==encoded
                                checked+=len(x)
                                if flag:
                                    assert wire.read(len(x))==bytes(alpha.index(c) for c in x)
                                    checked+=len(x)
                            for trial,_,_,mode,p,_,a,i,j in rows:
                                if min(mode,1)!=flag:continue
                                y=targets[p];xx=(x if mode==2 else t)[a:a+len(y)]
                                assert conflict(xx,y,mode==2)==(i,j)
                                def show(k):return x[a+k]+('*' if mode!=2 and t[a+k][1] else '')
                                w.writerow(['alt' if alt else 'K',lang,d,mode,names[p],r,a,i,j,
                                           y[i],y[j],show(i),show(j),ids[a+i],ids[a+j]])
                            for l,n,b,e,m,p,u,a in hits:
                                if (l,b,e,u,min(m,1))!=(-int(alt),h,d,r,flag):continue
                                y=yall[9*n+p];xx=(x if m==2 else t)[a:a+len(y)]
                                if m<2:assert firsts(xx)==firsts(y)
                                else:assert conflict(xx,y,True) is None
        assert not wire.read(1)
    print('backwards replay',checked,'misses',len(miss))
    return checked

def totals():
    hits=readints(D/'hits')
    table=defaultdict(set)
    for l,n,h,d,m,p,r,a in hits:table[l,n,h,d,m].add((p,r,a))
    summary={}
    for arm in ('K','alt','N','line'):
        rows=[]
        for i in (range(1,100) if arm in ('N','line') else [0]):
            l,n={'K':(0,0),'alt':(-1,0),'N':(0,i),'line':(i,0)}[arm]
            raw=shared=baseline=score=coverage=0
            for h in range(2):
                for m in range(3):
                    base=table[l,n,h,0,m]
                    baseline+=len(base)
                    for d in range(1,7):
                        z=table[l,n,h,d,m]
                        raw+=len(z);shared+=len(z&base)
                        new=z-base
                        panels=len({k[0] for k in new})
                        coverage=max(coverage,panels)
                        if panels==9:score=max(score,len(new))
            rows.append([baseline,raw,shared,coverage,score])
        summary[arm]=rows
    obs=summary['K'][0][-1]
    tails={k:(1+sum(r[-1]>=obs for r in summary[k]))/100 for k in ('N','line')}
    ordered=sorted(tails.values())
    result=dict(columns='forward raw shared max_new_panels score',counts=summary,tails=tails,
                holm_both=ordered[0]<=.025 and ordered[1]<=.05,hits=hits)
    print('tails',tails,'hits',len(hits))
    return result

if __name__=='__main__':
    result=totals()
    result['verified_cells']=verify()
    meta=json.loads((O/'inputs.json').read_text())
    result['windows']={k:sum(v['letters']-50*(n-1) for n in prior.lens)
                       for k,v in meta.items() if isinstance(v,dict)}
    print(result['windows'])
    (O/'summary.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
