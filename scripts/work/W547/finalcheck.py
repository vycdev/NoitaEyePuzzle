"""Cross-receipt checks and independent line-cut counting."""
from base import *
from replay import parse,windows,prev
from free import joined
from time import perf_counter

def read(name):return json.loads((O/(name+'.json')).read_text())

def cuts(runs,shapes):
    # Dynamic programming over verse ends. Carry all possible earlier cuts
    # as a multiplicity. The third pair is the only one with a ragged end.
    res=Counter()
    for lines in runs:
        n=len(lines)
        incoming=[[] for _ in range(n+1)]
        for a in range(n):
            total=0
            for b in range(a+1,n+1):
                total+=len(lines[b-1])
                if total>28:break
                if total>=5:incoming[b].append((a,total))
        for first in (24,26):
            start=[sum(abs(m-first)<=2 for a,m in options) for options in incoming]
            mid=[sum(start[a] for a,m in options if 24<=m<=28) for options in incoming]
            last=Counter()
            for options in incoming:
                for a,m in options:last[m]+=mid[a]
            for shape in shapes:
                if shape[0]==first:
                    res[shape]+=sum(last[w] for w in range(shape[-1]-2,shape[-1]+3))
    return res

def main():
    start=perf_counter()
    _,_,ws=inputs()
    mixed=read('mixed')['stats']
    distances=read('distance')['stats']
    incidence=read('incidence')['stats']
    shapes={q[3] for q in ws}
    summary={}
    corpora=[parse(),joined()]
    for join,src in enumerate(corpora):
        for l,runs in src.items():
            n=cuts(runs,shapes)
            for p,j,_,shape,scopes in ws:
                for k in (1,2):
                    vector=incidence[f'{join} {l} {N[p]} {j} {k}']
                    for v in (0,1):
                        key=f'{join} {l} {k} {v} {N[p]} {j}'
                        assert mixed[key][0]==n[shape]
                        assert vector[1]==sum(distances[key].values())
                        for s in scopes:
                            d=summary.setdefault(f'{s} {join} {l} {v}',dict(n=0,center=0,hit=0,packed=0,min=999,frac=1))
                            for field,h in zip(['n','center','hit'],mixed[key]):d[field]+=h
                            d['packed']+=vector[1]
                            d['min']=min(d['min'],min(map(int,distances[key])))
                            d['frac']=min(d['frac'],min(map(int,distances[key]))/sum(shape))
    # Verify the original all-distinct stress examples directly at their
    # planted cuts. All 24 mates have too few distinct values in row one.
    for j in range(24):
        x=[];y=[];h=0
        for i in range(3):
            n=24 if i==0 and j%2 else 26
            m=n+(j+i)%5-2
            k=max(m,n)-2
            a=list(range(h+j,h+j+k))+list(range(100+k,100+m))
            h+=k
            b=[v%83 for v in a[:k]]+[(h+t+5)%83 for t in range(k,n)]
            assert len(a)-k<=2 and len(b)-k<=2
            x+=a[:k];y+=b[:k]
            assert len(set(b))-2>3
        assert prev(x)==prev(y)
    # Verify planted natural placements and their recorded first violations.
    controls=read('main')['controls']
    for l,k,v,shape,r,ends,j,old,new,first in controls:
        lines=corpora[0][l][r-1]
        assert [sum(map(len,lines[a:b])) for a,b in zip(ends,ends[1:])]==shape
        x=codes([w for line in lines[ends[0]:ends[-1]] for w in line[::1-2*v]],k)
        h,i=first
        assert j in first and old!=new
        if x[i]==x[h]:assert i==x.index(x[h])
    assert len(controls)==24
    print(summary)
    for s in SC:print(s,[sum(d[q] for key,d in summary.items() if key.startswith(s+' ')) for q in ('n','center','hit','packed')])
    for name,pin in [('reject.tsv',read('main')['bulk']),('capacity.in',read('capacity')['bulk']),*read('free')['bulk'].items()]:
        assert receipt(D/name)==pin
    save('finalcheck.json',dict(summary=summary,seconds=perf_counter()-start))
if __name__=='__main__':main()
