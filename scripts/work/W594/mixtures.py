"""One different natural encoder across exactly four panels, all masks and rivals."""
import itertools
import math
import time
from draws import *
from robust import body
from collections import Counter

pairs=running.PAIRS
masks=list(itertools.combinations(range(9),4))


def terms(rows,tables):
    out=[]
    for b in rows:
        vec=[]
        for lang,size in samples.PALETTES.items():
            base=body(b,lang,tables)
            vec.extend(base+running.term((h,*b[:3]),size,tables[lang]) for h in range(29))
        out.append(vec)
    return out


def top(groups):
    return max(map(sum,zip(*groups)))


def exact(rows,tables):
    out=[]
    for lang,size in samples.PALETTES.items():
        fixed=[running.term(q,size,tables[lang]) for b in rows for q in zip(b,b[1:],b[2:],b[3:])]
        for h in range(29):
            head=[running.term((h,*b[:3]),size,tables[lang]) for b in rows]
            out.append(math.fsum(fixed+head)/1000)
    return max(out)*1000


def run(i,c,tables,replay):
    plain=c['plain']
    h=c['key'][2]
    true=terms([b[1:] for b in plain],tables)
    wires=[emit(plain,(*p,h)) for p in pairs]
    ranks=[running.ranks(w) for w in wires]
    # Every mixed packet has support if each symbol is present in >=5 panels of the base.
    presence=[[sum(1<<x for x in set(row)) for row in w] for w in wires]
    wrong=[]
    upper=[]
    for j in range(64):
        vec=[terms([running.restore(r,q) for r in ranks[j]],tables) if k!=j else None
             for k,q in enumerate(pairs)]
        wrong.append(vec)
        upper.append([max(max(v[l]) for v in vec if v) for l in range(9)])
    records=[]
    closest=math.inf
    strongest=None
    for j,p in enumerate(pairs):
        wins=legal=near=0
        first=None
        best=None
        safety=math.inf
        hist=Counter()
        for k,q in enumerate(pairs):
            if j==k: continue
            for mask in masks:
                union=0
                t=[]
                a=[]
                third=0.
                for l in range(9):
                    use=l in mask
                    src=k if use else j
                    union|=presence[src][l]
                    t.append(wrong[k][j][l] if use else true[l])
                    a.append(true[l] if use else wrong[j][k][l])
                    third+=upper[src][l]
                if union!=(1<<83)-1: continue
                legal+=1
                score=top(t)
                delta=top(a)-score
                if abs(delta)<=1e-7:
                    near+=1
                    packet=[wires[k if l in mask else j][l] for l in range(9)]
                    def ref(pair):
                        return exact([b[1:] for b in audit.invert(packet,(*pair,h))],tables)
                    delta=ref(q)-ref(p)
                closest=min(closest,abs(delta))
                safety=min(safety,score-third)
                if delta>0:
                    wins+=1
                    hist[sum(LENGTHS[l]-1 for l in mask)]+=1
                    item=delta,j,k,mask
                    first=first or item
                    best=max(best or item,item)
                    strongest=max(strongest or item,item)
        records.append(dict(j=j,legal=legal,wins=wins,near=near,first=first,best=best,
                            third_clearance=safety,hist=hist))
    return dict(records=records,closest=closest,strongest=strongest)


def verify(i,c,tables,replay,result):
    start=time.process_time()
    checks=[]
    h=c['key'][2]
    items=[r['first'] for r in result['records'] if r['first']]
    if result['strongest'] and result['strongest'] not in items:
        items.append(result['strongest'])
    for n,(delta,j,k,mask) in enumerate(items):
        wire=[audit.forward([b],(*pairs[k if l in mask else j],h))[0]
              for l,b in enumerate(c['plain'])]
        scores=[]
        for pair in (pairs[j],pairs[k]):
            decoded=audit.invert(wire,(*pair,h))
            assert emit(decoded,(*pair,h))==wire
            scores.append(exact([r[1:] for r in decoded],tables))
        assert scores[1]>scores[0] and abs(scores[1]-scores[0]-delta)<1e-7
        out=running.solve(wire,tables)
        audit.verify(wire,out,replay)
        assert not any(key[:2]==list(pairs[j]) for key in out['winners'])
        checks.append(dict(j=j,k=k,mask=mask,winners=out['winners'],sha=digest(dumps(wire))))
        if n%16==15: print('verified',i,n+1,flush=True)
    write(OUT/f'mixcheck{i}.json',dict(cpu=time.process_time()-start,checks=checks))


def main():
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    cases=generate(books,'development',False)
    for i,c in enumerate(cases):
        path=OUT/f'mix{i}.json'
        if path.exists(): continue
        start=time.process_time()
        result=run(i,c,tables,replay)
        result['cpu']=time.process_time()-start
        rr=result['records']
        print(i,result['cpu'],sum(r['legal'] for r in rr),sum(r['wins'] for r in rr),
              sum(r['wins']>0 for r in rr),min(r['third_clearance'] for r in rr),flush=True)
        write(path,result)
    for i,c in enumerate(cases):
        if not (OUT/f'mixcheck{i}.json').exists():
            verify(i,c,tables,replay,read(OUT/f'mix{i}.json'))

if __name__=='__main__':
    main()
