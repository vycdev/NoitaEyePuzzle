"""Reassign held reads arbitrarily within the original visible alphabet."""
from collections import Counter,defaultdict
from hashlib import sha256
from time import process_time as cpu
from unittest.mock import patch
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
import maps, rivals, trial
from link import paths
from screen640 import data,compare
from solve import menu,timed,complete,replay
from inputs import out,save

def cells(p): return list(menu(p,27,30))

def applied(p,cs,word):
    text=[r[:] for r in p['crib']]
    for (i,j),u in zip(cs,word,strict=True): text[i][j]=u
    return dict(crib=text,glyphs=p['glyphs'])

def facts(p,m):
    stream=iter(paths(p['crib'],m,27))
    for i,r in enumerate(p['glyphs']):
        for j,g in enumerate(r):
            _,t,d=next(stream)
            yield (i,j),t,d,g

def grids(p,m):
    # All unalterable cells, including held spaces, can constrain sites first.
    old=set(t for r in p['crib'] for t in r[:30])
    new=set(sum(p['crib'],[]))
    short={k:[r[:30] for r in v] for k,v in p.items()}
    assert 26 in old
    event=dict(move=m,witness_sites=list(range(27)))
    cs=cells(p)
    loc={c:z for z,c in enumerate(cs)}
    by=defaultdict(list)
    fixed=[]
    for c,t,d,g in facts(p,m):
        if c in loc:
            by[g].append((loc[c],d))
        else:
            fixed.append((t,d,g))
    words=set()
    counts=Counter()
    for partial in maps.maps(short,event):
        counts['prefix']+=1
        orig={}
        if any(orig.setdefault(g,d[partial[t]])!=d[partial[t]] for t,d,g in fixed): continue
        if len(set(orig.values()))!=len(orig): continue
        free=sorted(set(range(83))-set(orig.values()))
        counts['space']+=1
        for sites in rivals.extensions(m,partial,old,new):
            counts['banks']+=1
            names={sites[t]:t for t in new if t!=26}
            word=bytearray(len(cs))
            choices=[]
            for g,occ in by.items():
                alts=[]
                for x in ([orig[g]] if g in orig else free):
                    a=[]
                    for z,d in occ:
                        u=names.get(d.index(x))
                        if u is None: break
                        a.append((z,u))
                    else: alts.append((x,a))
                if not alts: break
                if len(alts)==1 and g in orig:
                    for z,u in alts[0][1]: word[z]=u
                else: choices.append(alts)
            else:
                choices.sort(key=len)
                def dfs(l,used):
                    if l==len(choices):
                        counts['leaves']+=1
                        words.add(bytes(word))
                        if len(words)>1000000: raise TimeoutError
                        return
                    for x,edits in choices[l]:
                        if x in used: continue
                        for z,u in edits: word[z]=u
                        dfs(l+1,used|{x})
                dfs(0,set())
    return words,counts

def unrestricted(p,m):
    # Reverse motion of each origin expressed as the current position of a card.
    # No per-token edit selectors. Require membership in the active bank.
    v=IDPool()
    with Solver(name='g4') as sat:
        def amo(row): sat.append_formula(CardEnc.atmost(row,1,vpool=v))
        def table(ts):
            d={t:[v.id() for _ in m] for t in sorted(ts)}
            for row in d.values():
                sat.add_clause(row)
                amo(row)
            for col in zip(*d.values()): amo(list(col))
            return d
        sites=table(range(27))
        roots=table(set(sum(p['glyphs'],[])))
        sat.add_clause([sites[26][0]])
        active=set(sum(p['crib'],[]))-{26}
        bank=[v.id() for _ in m]
        allowed=[v.id() for _ in m]
        for x in range(83):
            sat.add_clause([-bank[x],-bank[x-1]])
            if m[x]==82: sat.add_clause([-bank[x]])
            for row in sites.values(): sat.add_clause([-row[x],bank[x]])
            sat.add_clause([-allowed[x]]+[sites[t][x] for t in active])
        inv=[m.index(x) for x in range(83)]
        held=[]
        for i,(r,wire) in enumerate(zip(p['crib'],p['glyphs'])):
            pos=list(range(83))
            for j,(t,g) in enumerate(zip(r,wire)):
                flexible=j>=30 and t!=26
                if flexible: held.append((g,pos))
                row=allowed if flexible else sites[t]
                for x,y in enumerate(pos): sat.add_clause([-roots[g][x],row[y]])
                pos=[(y-1)%83 for y in pos]
                if t==26: pos=[inv[y] for y in pos]
        if not sat.solve(): return
        model=set(sat.get_model())
        def selected(d):
            return {t:next(x for x,b in enumerate(row) if b in model) for t,row in d.items()}
        s,a=selected(sites),selected(roots)
        names={s[t]:t for t in active}
        word=bytes(names[pos[a[g]]] for g,pos in held)
        w=complete(83,27,m,s,a)
        replay(applied(p,cells(p),word),m,w)
        return word,w

def digest(words): return sha256(b''.join(sorted(words))).hexdigest()

def main():
    start=cpu()
    single=trial.read(out/'single.json')['rows']
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        cs=cells(p)
        original=bytes(p['crib'][a][b] for a,b in cs)
        def delta(word):
            return [(*c,x) for c,x,t in zip(cs,word,original) if x!=t]
        fits=defaultdict(list)
        runs=[]
        for j,m in enumerate(r['offers'],1):
            (words,cnt),elapsed=timed(grids,p,m)
            sat,other=timed(unrestricted,p,m)
            assert bool(words)==bool(sat)
            if sat: assert sat[0] in words
            assert (original in words)==(j==r['rank'])
            assert {delta(w)[0] for w in words if len(delta(w))==1}=={
                tuple(x[0]) for x in single[i-1]['runs'][j-1]['hits']}
            for word in words: fits[word].append(j)
            runs.append(dict(rank=j,cpu=[elapsed,other],count=len(words),digest=digest(words),stats=cnt))
        hist=defaultdict(Counter)
        closest=None
        for word,z in fits.items():
            label='tie' if len(z)>1 else 'true' if z==[r['rank']] else 'wrong'
            d=len(delta(word))
            hist[d][label]+=1
            if label=='wrong' and (closest is None or (d,word)<closest):
                closest=(d,word)
        example=None
        if closest:
            q=applied(p,cs,closest[1])
            winners={j:compare(q,m,h=None)[0].get(None) for j,m in enumerate(r['offers'],1)}
            assert [j for j,w in winners.items() if w]==fits[closest[1]]
            example=dict(edits=delta(closest[1]),witnesses=winners)
        rows.append(dict(pair=i,hist=dict(sorted(hist.items())),runs=runs,example=example))
        print(i,[r['count'] for r in runs],dict(hist),cpu()-start,flush=True)
    save('multiple.json',dict(rows=rows,cpu=cpu()-start))

if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
