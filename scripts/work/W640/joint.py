"""Minimum token changes under a shared, unspecified held wire."""
from collections import Counter
from itertools import product,permutations
from time import process_time as cpu
from unittest.mock import patch
from pysat.solvers import Solver
from pysat.formula import IDPool
import maps,rivals,trial
from inputs import out,save
from solve import timed,complete,replay
from multiple import facts
from continuations import observed,refit
from screen640 import data,compare

def prefixes(p,m):
    short={k:[r[:30] for r in v] for k,v in p.items()}
    old=set(sum(short['crib'],[]))
    bs=list(facts(p,m))
    worlds=[]
    for bank in maps.maps(short,dict(move=m,witness_sites=list(range(27)))):
        fixed={g:d[bank[t]] for (i,j),t,d,g in bs if j<30}
        worlds.append(({t:bank[t] for t in old},fixed))
    return m,worlds,[(c,t,d) for c,t,d,g in bs if c[1]>=30]

def query(p,a,b,sa,sb,maxcost):
    m,_,left=a
    n,_,right=b
    new=set(sum(p['crib'],[]))
    v=IDPool()
    with Solver(name='mc') as sat:
        add=sat.add_clause
        yes=v.id()
        add([yes])
        def distinct(cols):
            for col in cols:
                if len(col)>1: sat.add_atmost(col,1)
        def one(options):
            q={i:v.id() for i in options}
            add(list(q.values()))
            distinct([list(q.values())])
            return q
        def readers(move,s):
            used=set(s.values())
            choices=[x for x in range(83) if move[x]!=82 and not any((x+d)%83 in used for d in (-1,0,1))]
            d={t:{x:yes} for t,x in s.items()}
            if new-s.keys():
                for t in sorted(new-s.keys()): d[t]=one(choices)
                bank=[v.id() for _ in move]
                sat.add_atmost([-x for x in bank],83-27)
                for x in range(83):
                    add([-bank[x],-bank[x-1]])
                    if move[x]==82: add([-bank[x]])
                    lits=[q[x] for q in d.values() if x in q]
                    for l in lits: add([-l,bank[x]])
                    distinct([lits])
            return d
        l=readers(m,sa[0])
        r=readers(n,sb[0])
        arc={x:{sb[1][g]:yes} for g,x in sa[1].items()}
        free=sorted(set(range(83))-set(sb[1].values()))
        fresh=sorted(set(range(83))-arc.keys())
        for x in fresh: arc[x]=one(free)
        distinct([[arc[x][y] for x in fresh] for y in free])
        allowed={x:[q[x] for t,q in r.items() if t!=26 and x in q] for x in range(83)}
        changes=[]
        for (c,t,d),(cc,u,h) in zip(left,right):
            assert c==cc and t==u
            inv=[h.index(y) for y in range(83)]
            if t!=26:
                edit=v.id()
                changes.append(edit)
            for x,lit in l[t].items():
                for y,aij in arc[d[x]].items():
                    pos=inv[y]
                    clause=[-lit,-aij]
                    if t==26:
                        if pos!=0: add(clause)
                    else:
                        add(clause+allowed[pos])
                        add(clause+[edit]+([r[t][pos]] if pos in r[t] else []))
        if maxcost<len(changes): sat.add_atmost(changes,maxcost)
        best=None
        while sat.solve():
            model=set(sat.get_model())
            def pick(q): return {t:next(x for x,l in row.items() if l in model) for t,row in q.items()}
            sl,sr,links=map(pick,(l,r,arc))
            wl=complete(83,27,m,sl.copy(),sa[1])
            wr=complete(83,27,n,sr.copy(),{g:links[x] for x,g in enumerate(wl['deck'])})
            by={x:t for t,x in sr.items()}
            edits=[]
            for (c,t,d),(_,_,h) in zip(left,right):
                z=by[h.index(links[d[sl[t]]])]
                if z!=t:
                    assert 26 not in (t,z)
                    edits.append((*c,z))
            best=(edits,wl,wr)
            if not edits: break
            sat.add_atmost(changes,len(edits)-1)
        return best

def solve(p,a,b):
    best=None
    for sa,sb in product(a[1],b[1]):
        w=query(p,a,b,sa,sb,54 if best is None else len(best[0])-1)
        if w is not None:
            best=w
            if len(w[0])==0: break
    return best

def evaluate(p,r,a,b,w):
    edits,l,h=w
    from solve import change
    m,n=r['offers'][a-1],r['offers'][b-1]
    obs=[[] for _ in p['crib']]
    for (i,j),t,d,_ in facts(p,m): obs[i].append(l['deck'][d[l['sites'][t]]])
    clean=p|dict(glyphs=obs)
    changed=clean
    for e in edits: changed=change(changed,e)
    replay(clean,m,l)
    replay(changed,n,h)
    results=[]
    for q in (clean,changed):
        hits=[]
        for j,move in enumerate(r['offers'],1):
            if compare(q,move,h=None)[0]: hits.append(j)
        results.append(hits)
    return dict(src=a,target=b,sig=list(observed(clean)),edits=edits,keys=[l,h],selected=results)

def main():
    start=cpu()
    rows={}
    for i,(p,r) in enumerate(data(),1):
        if len(r['offers'])<2: continue
        opts=[timed(prefixes,p,m)[0] for m in r['offers']]
        answers=[]
        runs=[]
        for a,b in permutations(range(len(opts)),2):
            try:
                w,t=timed(solve,p,opts[a],opts[b])
                if w: answers.append((len(w[0]),a+1,b+1,w))
                runs.append([a+1,b+1,None if w is None else len(w[0]),t])
            except TimeoutError:
                runs.append([a+1,b+1,'UNKNOWN',12])
        print(i,Counter(x[2] for x in runs),max(x[3] for x in runs),cpu()-start,flush=True)
        examples=[]
        for d,a,b,w in sorted(answers):
            if d>min(answers)[0]: break
            example=evaluate(p,r,a,b,w)
            examples.append(example)
            if example['selected']==[[a],[b]]: break
        rows[str(i)]=dict(runs=runs,examples=examples)
        save('joint.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
