"""Supplied synthetic pools only. Precision of flank flags under replication."""
import json,time,sys
from itertools import combinations
from collections import Counter
from test_flanks import inputs, rng, draw, matrices, joins, OUT, K
from replay import digraphs
from verse import book,sample,encode

def flags(y,f,e,audit):
    L,R=matrices(y,e)
    a,b=map(set,L)
    c,d=map(set,R)
    views=[a|b|c|d,(a&b)|(c&d),(a&d)|(c&b),a&b&c&d]
    m,n=[{(i,j) for _,i,j,_ in g} for g in joins(y,e)]
    assert m|n==views[2] and m&n==views[3]
    if audit:
        u,v=digraphs(y,f)
        for i,j in combinations(K,2):
            assert [bool(g[i]&g[j]) for g in [u[1],v[1],u[0],v[0]]]==[(i,j) in z for z in [a,b,c,d]]
    return views

def packet_rows(lang,case,poems,seats,lengths,f,e):
    history=[[Counter() for _ in range(4)] for _ in range(4)]
    results=[[] for _ in history]
    for j in range(8):
        i=case*8+j
        src,ps,ks,_=sample('repeat-'+lang,i,poems,seats,lengths)
        if j==0:
            pools,key=ps,ks
            aliases={(a,b) for a,b in combinations(K,2) if key[a]==key[b]}
        for k,mode in enumerate(['cycle','iid']):
            arm='repeat-'+lang+'-'+mode
            y=encode(src,pools,key,rng(arm,i),k==0)
            for t,z in enumerate([y,draw(y,f,rng(arm+'-N',i))]):
                slot=2*k+t
                for m,view in enumerate(flags(z,f,e,j==0)):
                    history[slot][m].update(view)
                    if j==0:
                        results[slot].append([len(view & aliases),len(view)])
    for slot,h in enumerate(history):
        for cutoff in [2,3]:
            for counts in h:
                found={p for p,v in counts.items() if v>=cutoff}
                results[slot].append([len(found & aliases),len(found)])
    return results

def totals(rows,s,j):
    return [sum(r[s][j][k] for r in rows) for k in [0,1]]

def prec(pair):
    return pair[0]/pair[1] if pair[1] else None

def analyze(lang,rows,na):
    summary=[]
    for s in [0,2]:
        print(lang,s,'aliases',na,flush=True)
        for j in range(12):
            raw,ref=totals(rows,s,j),totals(rows,s+1,j)
            d=dict(slot=s,view=j,raw=raw,ref=ref,precision=prec(raw),baseline=prec(ref),
                   recall=raw[0]/(na*len(rows)),null_recall=ref[0]/(na*len(rows)))
            if j%4==2:
                for other,slot,label in [(j,s+1,'vsN'),(j-1,s,'vsSame')]:
                    r=rng('repeat-'+lang+'-'+label,s*12+j)
                    diff=[]
                    for _ in range(1999):
                        pick=r.choices(rows,k=len(rows))
                        a,b=prec(totals(pick,s,j)),prec(totals(pick,slot,other))
                        if None not in [a,b]: diff.append(a-b)
                    diff.sort()
                    d[label]=[len(diff),diff[int(.025*len(diff))],diff[int(.975*len(diff))]] if diff else []
                print(d,flush=True)
            summary.append(d)
    return summary

def run(lang):
    start=time.monotonic()
    x,f,e,_=inputs()
    lengths=[len(m)-1 for m in x]
    poems,seats=book(lang)
    na=sum(v*(v-1)//2 for v in seats.values())
    rows=[]
    for i in range(512):
        rows.append(packet_rows(lang,i,poems,seats,lengths,f,e))
        if (i+1)%64==0: print(lang,i+1,time.monotonic()-start,flush=True)
    stats=analyze(lang,rows,na)
    d=dict(seconds=time.monotonic()-start,aliases=na,summary=stats,rows=rows)
    (OUT/('pairs_'+lang+'.json')).write_text(json.dumps(d,separators=(',',':'))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
