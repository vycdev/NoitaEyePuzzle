from itertools import permutations
from collections import Counter,defaultdict
from time import process_time as cpu
import trial, checks
from inputs import save,out
from solve import change,menu,replay,forward,reverse,timed

def compare(p,m,k=27,h=30):
    a,at=timed(forward,p,m,k,h)
    b,bt=timed(reverse,p,m,k,h)
    assert a.keys()==b.keys()
    for e in a:
        q=change(p,e)
        for w in (a[e],b[e]): replay(q,m,w)
    return a,b,[at,bt]

def tiny():
    counts=Counter()
    # Six cards force an alternating bank. Enumerate even the unused cards.
    for text,wire,h in [([[2,0,1],[2,1,0]],[[0,3,0],[0,5,4]],1),
                        ([[0,1,2,0]],[[2,5,2,1]],1)]:
        p=dict(crib=text,glyphs=wire)
        edits=[(*c,u) for c,ts in menu(p,3,h).items() for u in ts]
        for m in permutations(range(6)):
            expected=set()
            for e in edits:
                q=change(p,e)
                for a,b in [(2,4),(4,2)]:
                    if 5 in (m[0],m[2],m[4]): continue
                    bank=(a,b,0)
                    for key in permutations(range(6)):
                        counts['physical']+=1
                        ok=True
                        for row,obs in zip(q['crib'],wire):
                            d=key
                            for t,g in zip(row,obs):
                                if d[bank[t]]!=g:
                                    ok=False
                                    break
                                d=d[1:]+d[:1]
                                if t==2: d=tuple(d[i] for i in m)
                            if not ok: break
                        if ok: expected.add(e)
            a,b,_=compare(p,m,3,h)
            assert expected==a.keys()
            counts['moves']+=1
            counts['positive']+=len(a)
            counts['negative']+=len(edits)-len(a)
    assert counts['positive'] and counts['negative']
    return counts

def data():
    return list(zip(trial.read(out/'grids.json'),trial.read(trial.R/'scores.json')['rows'].values(),strict=True))

def controls():
    start=cpu()
    tc=tiny()
    print(tc,flush=True)
    records=[]
    for i,(p,r) in enumerate(data(),1):
        first=next(q for (a,j,b,l),q in checks.edits(p) if a==b)
        cases={'clean':p,'swap':first}
        hit={6:(0,32,2,32),9:(3,35,6,30),11:(4,33,8,33)}.get(i)
        if hit:
            cases['cross']=next(q for e,q in checks.edits(p) if e==hit)
        for tag,q in cases.items():
            selected=[]
            times=[]
            for j,m in enumerate(r['offers'],1):
                a,_,t=compare(q,m,h=None)
                times.append(t)
                if a: selected.append(j)
            assert selected==([] if tag=='swap' else [r['rank']])
            records.append(dict(pair=i,case=tag,selected=selected,times=times))
    save('controls.json',dict(tiny=tc,records=records,cpu=cpu()-start))
    print('controls',len(records),cpu()-start,flush=True)

def main():
    start=cpu()
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        grid={(*c,t):[] for c,ts in menu(p,27,30).items() for t in ts}
        runs=[]
        for j,m in enumerate(r['offers'],1):
            a,b,times=compare(p,m)
            for e in a: grid[e].append(j)
            runs.append(dict(rank=j,cpu=times,hits=[[e,a[e],b[e]] for e in sorted(a)]))
        counts=Counter('empty' if not x else 'tie' if len(x)>1 else 'true' if x==[r['rank']] else 'wrong' for x in grid.values())
        survival=sum(r['rank'] in x for x in grid.values())
        rows.append(dict(pair=i,clean=r['rank'],counts=counts,survival=survival,runs=runs))
        print(i,counts,survival,cpu()-start,flush=True)
        if counts['wrong']: break
    save('single.json',dict(rows=rows,cpu=cpu()-start))

if __name__=='__main__':
    controls()
    main()
