"""Audit stem spans, real gaps, parity and distribution under fresh N1 controls."""
from collections import Counter,defaultdict
from itertools import combinations
from bisect import bisect_right
from statistics import median
import subprocess,json,time
from guide import OUT,H,S,tag,load,rng
from stems import BASE,valid

def indexes(text,words):
    a=0
    idx=[]
    for stem in words:
        at=text.index(stem,a)
        idx.append(at)
        a=at+len(stem)
    return idx

def phases(text,w):
    i=indexes(text,w)
    return [''.join(str(text[:j].count(text[j])%2) for j in range(a,a+len(word))) for a,word in zip(i,w)]

def call(packets,emit):
    args=' '.join(BASE+phases(H+' '+S,BASE)+phases(S,BASE[3:]))+'\n'
    args+=''.join(' '.join(map(str,[len(v),int(emit),*v]))+'\n' for v in packets)
    r=subprocess.run(['generated/work_W556/skeleton'],input=args,capture_output=True,text=True,check=True)
    records=[]
    totals=[]
    for line in r.stdout.splitlines():
        if line.startswith('TOTAL'):totals.append(list(map(int,line.split()[1:])))
        else:records.append(tuple(map(int,line.split())))
    assert len(totals)==len(packets)
    return totals,records

def shuffle(d,i):
    g=rng('skeleton',i)
    u=[]
    for b in d.values():
        x=b[1:]
        while True:
            g.shuffle(x)
            if b[0]!=x[0] and all(a!=c for a,c in zip(x,x[1:])):break
        u.extend(x)
    return u

def inspect(v,rows,bounds):
    stats={}
    for m,t,w in [(9,H+' '+S,BASE),(6,S,BASE[3:])]:
        idx=indexes(t,w)
        gap=[t[j+len(c):k] for j,k,c in zip(idx,idx[1:],w)]
        for p in (1,2):
            spec=[q for q in rows if q[:2]==(m,p)]
            assert len(spec)==len(set(spec))
            tokens=[tag(t,p)[j+h] for j,x in zip(idx,w) for h in range(len(x))]
            ties={(i,j) for i,a in enumerate(tokens) for j,b in enumerate(tokens[:i]) if a==b}
            positions=[]
            for j,c in enumerate(w):
                positions.extend((j,a) for a in c)
            cnt=Counter()
            spans=Counter()
            best=None
            for _,_,exact,*loc in spec:
                assert valid(w,v,p,dict(enumerate(loc)))
                stream=[v[j+h] for j,x in zip(loc,w) for h in range(len(x))]
                eq={(i,j) for i,a in enumerate(stream) for j,b in enumerate(stream[:i]) if a==b}
                assert (eq==ties)==bool(exact)
                dist=[b-a-len(c) for a,b,c in zip(loc,loc[1:],w)]
                compatible=all(len(s.replace(' ',''))<=d<=len(s) for s,d in zip(gap,dist))
                # Each consecutive pair of equal-letter occurrences gives a parity
                # constraint on the total hidden occurrences inside that interval.
                last={}
                demands=Counter()
                for (j,a),x in zip(positions,stream):
                    if a in last:
                        i,y=last[a]
                        if p==2 and x==y: demands[i,j]+=1
                    last[a]=j,x
                free=dist.copy()
                ok=True
                for (i,j),q in sorted(demands.items(),key=lambda z:z[0][1]):
                    for _ in range(q):
                        h=next((k for k in range(i,j) if free[k]),None)
                        if h is None:ok=False;break
                        free[h]-=1
                end=loc[-1]+len(w[-1])
                n=bisect_right(bounds,end-1)-bisect_right(bounds,loc[0])+1
                spans[n]+=1
                cnt['quote_phases']+=exact
                cnt['gap_lengths']+=compatible
                cnt['both']+=compatible and exact
                cnt['enough_room']+=ok
                if best is None or end-loc[0]<best[0]:best=[end-loc[0],loc]
            stats[f'{m}-{p}']=dict(placements=len(spec),panels=spans,shortest=best,checks=cnt)
    return stats

def checks():
    for k in range(12):
        text=H+' '+S
        g=rng('skeleton-plants',k)
        codes=list(range(83));g.shuffle(codes)
        def synthetic(p):
            x=tag(text,p)
            table={u:codes[j] for j,u in enumerate(sorted(set(x)))}
            return [table[u] for u in x]
        p=1+k%2
        v=synthetic(p)
        loc=indexes(text,BASE)
        # Outside the retained stems the free skeleton fixes no characters.
        # Keep the ordinary comparator legal by removing non-stem doubles.
        retained={j+h for j,w in zip(loc,BASE) for h in range(len(w))}
        for j in range(1,len(v)):
            if v[j]==v[j-1]:
                assert j not in retained
                v[j]=next(c for c in codes if c not in v[j-1:j+2])
        assert all(x!=y for x,y in zip(v,v[1:]))
        expected=(9,p,1,*loc)
        rows=call([v],True)[1]
        assert expected in rows
        # Contradict a D/T inequality at nonadjacent positions.
        v[loc[3]+5]=v[loc[3]]
        assert all(x!=y for x,y in zip(v,v[1:]))
        assert expected not in call([v],True)[1]

def main():
    tic=time.monotonic()
    checks()
    d=load()
    v=sum([b[1:] for b in d.values()],[])
    bounds=[sum(len(b)-1 for b in list(d.values())[:j]) for j in range(1,len(d))]
    totals,rows=call([v],True)
    audit=inspect(v,rows,bounds)
    other=json.loads((OUT/'stems.json').read_text())['rows'][:4]
    for j,key in enumerate(audit):
        assert audit[key]['placements']==other[j][2][-1]==totals[0][2*j]
        assert audit[key]['checks']['quote_phases']==totals[0][2*j+1]
    print(audit,flush=True)
    null=[]
    for i in range(0,999,50):
        null.extend(call([shuffle(d,j) for j in range(i,min(999,i+50))],False)[0])
    assert len(null)==999
    for obs,values in zip(totals[0],zip(*null)):
        print(obs,min(values),median(values),max(values),sum(x>=obs for x in values))
    elapsed=time.monotonic()-tic
    print(elapsed)
    (OUT/'skeleton.json').write_text(json.dumps(dict(audit=audit,null=null,seconds=elapsed))+'\n')
if __name__=='__main__':main()
