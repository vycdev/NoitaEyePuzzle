"""Third check using a selector for each distinct restored row."""
from collections import defaultdict
from itertools import product, combinations
from common654 import data, cpu, allmoves, solve, save, digest, damaged, replace
from audit654 import literal, read
from continuations import packet
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from link import paths
import sys

def template(p,m):
    pool=IDPool()
    cnf=[]
    def inject(labels):
        matrix={t:[pool.id() for _ in m] for t in labels}
        for row in matrix.values():
            cnf.append(row)
            cnf.extend(CardEnc.atmost(row,1,vpool=pool).clauses)
        for col in zip(*matrix.values()):
            cnf.extend(CardEnc.atmost(list(col),1,vpool=pool).clauses)
        return matrix
    sites=inject(range(27))
    origins=inject(sorted(set(sum(p['glyphs'],[]))))
    cnf.append([sites[26][0]])
    used=[pool.id() for _ in m]
    for j in range(len(m)):
        if m[j]==82: cnf.append([-used[j]])
        cnf.append([-used[j],-used[j-1]])
        for t in sites: cnf.append([-sites[t][j],used[j]])
    keep=[pool.id() for _ in p['crib']]
    for z,row in enumerate(p['crib']):
        for j,t,b in paths([row],m,27):
            root=origins[p['glyphs'][z][j]]
            for x,y in enumerate(b):
                cnf.append(([-keep[z]] if j>=30 else [])+[-sites[t][x],root[y]])
    return cnf,pool,sites,origins,keep

def sat_panel(p,m,i,words,base):
    cnf,pool,sites,origins,keep=base
    # Match the entire set of words conditionally. Every shared slot
    # constraint gets one activation literal, irrespective of multiplicity.
    with Solver(name='g4',bootstrap_with=cnf) as sat:
        for j,x in enumerate(keep): sat.add_clause([-x] if i==j else [x])
        if not sat.solve(): return set()
        selectors={w:pool.id() for w in words}
        sat.append_formula(CardEnc.equals(list(selectors.values()),1,vpool=pool).clauses)
        guards={}
        start=list(paths([p['crib'][i][:31]],m,27))[-1][2]
        for w,a in selectors.items():
            board=tuple(start)
            for j,t in enumerate(w,30):
                item=j,t,board
                if item not in guards:
                    flag=guards[item]=pool.id()
                    root=origins[p['glyphs'][i][j]]
                    for x,y in enumerate(board): sat.add_clause([-flag,-sites[t][x],root[y]])
                sat.add_clause([-a,guards[item]])
                board=board[1:]+board[:1]
                if t==26: board=tuple(board[x] for x in m)
        hits=set()
        while sat.solve():
            model=set(sat.get_model())
            word,= [w for w,a in selectors.items() if a in model]
            def selected(rows): return {k:next(j for j,x in enumerate(v) if x in model) for k,v in rows.items()}
            key=solve.complete(83,27,m,selected(sites),selected(origins))
            q=replace(p,i,p['crib'][i][:30]+list(word))
            literal(q,m,key)
            hits.add(word)
            sat.add_clause([-selectors[word]])
        return hits

def insertions(short):
    for g,t in product(range(len(short)+1),range(27)):
        yield g+30,t,short[:g]+(t,)+short[g:]

def allpanels(p,m):
    base=template(p,m)
    out=[]
    for i,r in enumerate(p['crib']):
        words=defaultdict(list)
        for short,gaps in damaged(r,30).items():
            for j,t,w in insertions(short[30:]): words[w].append((i,gaps[0],j,t))
        for w in sat_panel(p,m,i,words,base): out.extend(words[w])
    return sorted(out)

def primary():
    start=cpu()
    expected=read('primary')['grids']
    rows=[]
    for pair,(p,r) in enumerate(data(),1):
        for x,m in enumerate(r['offers'],1):
            try: result,t=solve.timed(allpanels,p,m,limit=30)
            except TimeoutError:
                rows.append([pair,x,'UNKNOWN'])
                print('cap',pair,x,flush=True)
                continue
            assert result==sorted((i,js[0],j,t) for i,js,hits in expected[pair-1]['supports'] for y,j,t in hits if y==x)
            rows.append([pair,x,len(result),t,digest(result)])
        print(pair,rows[-1][:4],cpu()-start,flush=True)
        save('sat.json',dict(cpu=cpu()-start,runs=rows))

def one(p,m,i,words):
    return sat_panel(p,m,i,words,template(p,m))

def examples():
    start=cpu()
    grids=data()
    p,r=grids[6]
    records=[read('double')['witness']]
    for name in ['lock','smooth']:
        records.extend(w['witness'] for w in read(name)['runs'].values() if w['witness'])
    out=[]
    for w in records:
        q=packet(solve.change(p,(5,33,1)),w['sig'])
        q=replace(q,0,q['crib'][0][:30]+w['before'])
        g=w['trueGap']-30
        short=tuple(w['before'][:g]+w['before'][g+1:])
        trials=list(insertions(short))
        choices=set(z for j,t,z in trials)
        hits=[]
        times=[]
        for x,m in enumerate(r['offers'],1):
            words,u=solve.timed(one,q,m,0,choices,limit=30)
            hits.extend([x,j,t] for j,t,z in trials if z in words)
            times.append(u)
        assert sorted(hits)==w['support']
        out.append(dict(hits=hits,cpu=times))
    p,r=grids[8]
    moves,_=allmoves(9,r)
    base=p['crib'][8][30:]
    short=tuple(base[:3]+base[4:5])
    words=set()
    for a,b in combinations(range(6),2):
        for t,u in product(range(27),repeat=2):
            w=list(short)
            w.insert(a,t)
            w.insert(b,u)
            words.add(tuple(w))
    checks=[]
    # Only moves with any possible continuation in B can fit.
    for x in [2,60,69]:
        got,t=solve.timed(one,p,moves[x-1],8,words,limit=30)
        checks.append([x,len(got),t,sorted(got)])
    print(len(words),[x[:3] for x in checks],out,cpu()-start)
    assert len(checks[1][3])==12 and not checks[2][3]
    save('sat_witness.json',dict(cpu=cpu()-start,examples=out,two=checks))
if __name__=='__main__':
    if sys.argv[1]=='primary': primary()
    else: examples()
