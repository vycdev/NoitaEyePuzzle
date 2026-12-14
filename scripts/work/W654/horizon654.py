"""Truncated observations. Same exact solvers, with the reverse cache shared."""
from collections import defaultdict, Counter
from common654 import data, cpu, allmoves, solve, save, digest, OUT, damaged, restore, replace
from screen654 import method, panel
import forward654 as f
import reverse654 as b
from functools import lru_cache
import json

def lengths(grids,m,module):
    out={30:(module.clean(grids[30]['crib'],grids[30]['glyphs'],m,27),{})}
    for l in range(31,36):
        out[l]=method(module,grids[l],m,27,30)
    return out

def compare(grids,m):
    a,t=solve.timed(lengths,grids,m,f,limit=30)
    z,u=solve.timed(lengths,grids,m,b,limit=30)
    for l,(c,hits) in a.items():
        d,other=z[l]
        assert bool(c)==bool(d) and hits.keys()==other.keys()
        p=grids[l]
        seen=set()
        if c:
            solve.replay(p,m,c)
            solve.replay(p,m,d)
        for (i,v,g,y),key in hits.items():
            short=panel(p,i,30)[1][v]
            row=restore(short,g,y)
            if row==p['crib'][i]:
                assert c
                continue
            if (i,tuple(row)) in seen: continue
            seen.add((i,tuple(row)))
            q=replace(p,i,row)
            solve.replay(q,m,key)
            solve.replay(q,m,other[i,v,g,y])
    return a,[t,u]

def evaluate(grids,r,rows,moves,n):
    out={}
    for l,p in grids.items():
        clean=[x for x in range(1,n+1) if rows[x][l][0]]
        assert r['rank'] in clean
        counts=Counter()
        examples={}
        indices=defaultdict(list)
        for x in range(1,n+1):
            for i,z,g,t in rows[x][l][1]: indices[i,z].append((x,g,t))
        for i,row in enumerate(p['crib']):
            for z,(short,js) in enumerate(damaged(row,30).items()):
                options=indices[i,z]
                unknown={x for x,g,t in options}
                assert set(clean)<=unknown
                counts['pooled']+=1
                counts['pooledAmb']+=len(unknown)>1
                for j in js:
                    known={x for x,g,t in options if g==j}
                    assert set(clean)<=known<=unknown
                    counts['cases']+=1
                    counts['knownAmb']+=len(known)>1
                    counts['unknownAmb']+=len(unknown)>1
                    counts['more']+=len(unknown-known)>0
                    counts['onlyLocation']+=len(known)==1<len(unknown)
                    for tag,group in [('known',known-set(clean)),('onlyLocation',unknown-known)]:
                        if not group or tag in examples: continue
                        x,g,t=min((x,g,t) for x,g,t in options if x in group and (g==j or tag!='known'))
                        examples[tag]=dict(panel=i,dropped=j,at=g,token=t,rank=x,known=sorted(known),unknown=sorted(unknown))
        out[l]=dict(clean=clean,counts=counts,examples=examples)
    return out

def run():
    start=cpu()
    prior=json.loads((OUT/'primary.json').read_text())
    out=[]
    for pair,(p,r) in enumerate(data(),1):
        grids={l:{k:[row[:l] for row in rows] for k,rows in p.items()} for l in range(30,37)}
        moves,_=allmoves(pair,r)
        runs=[]
        records={}
        primary=prior['grids'][pair-1]
        for x,m in enumerate(moves,1):
            rows,t=compare(grids,m)
            assert rows[30][0]
            runs.append([x,t,[len(rows[l][1]) for l in range(31,36)],
                         digest([sorted(rows[l][1]) for l in range(31,36)])])
            records[x]={l:(bool(c),list(hits)) for l,(c,hits) in rows.items()}
            actual=[]
            if x==r['rank']:
                for i,row in enumerate(p['crib']):
                    for z,js in enumerate(damaged(row,30).values()):
                        hits=next(h for a,d,h in primary['supports'] if a==i and d==js)
                        actual.extend((i,z,g,y) for y0,g,y in hits if y0==x)
            records[x][36]=(x==r['rank'],actual)
            if x%50==0: print('progress',pair,x,cpu()-start,flush=True)
        short=evaluate(grids,r,records,moves,len(r['offers']))
        full=evaluate(grids,r,records,moves,len(moves))
        print(pair,[(l,len(v['clean']),v['counts']['unknownAmb'],v['counts']['more']) for l,v in full.items()],cpu()-start,flush=True)
        out.append(dict(pair=pair,runs=runs,short=short,full=full))
        save('horizons.json',dict(cpu=cpu()-start,grids=out))

if __name__=='__main__':
    b.tables=lru_cache(maxsize=1)(b.tables)
    run()
