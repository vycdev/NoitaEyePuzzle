"""One missing token anywhere. Forward bit-parallel subsequence recognizer
versus explicit gap/space choices on a reverse constraint graph."""
from collections import Counter, defaultdict
import json
from common654 import data, cpu, allmoves, solve, save, OUT, damaged, restore, replace
import forward654 as f
import reverse654 as b
from audit654 import literal
from functools import lru_cache

@lru_cache(maxsize=12)
def masks(obs):
    a=[[0]*27 for _ in range(36)]
    for i,w in enumerate(obs):
        for j,t in enumerate(w): a[j][t]|=1<<i
    return a

def aligned(text,wire,i,obs,m):
    mt=masks(obs)
    hits={}
    def walk(s,d,board,w,before,after):
        j=len(w)
        if j==36:
            assert after
            key=f.key(m,27,s,d)
            assert key
            for z,short in enumerate(obs):
                if after&(1<<z):
                    for g in range(36):
                        if w[:g]+w[g+1:]==short: hits[z,g,w[g]]=key
            return
        g=wire[i][j]
        if g in d:
            x=board.index(d[g])
            if x in s.values():
                choices=[next(t for t in s if s[t]==x)]
            else: choices=set(range(27))-s.keys()
        else: choices=range(27)
        for t in choices:
            stay=before&mt[j][t]
            used=before|(after&mt[j-1][t])
            if not (stay or used): continue
            for ns,nd in f.put(t,[(board,g)],m,s,d):
                walk(ns,nd,f.advance(board,m,t==26),w+(t,),stay,used)
    for s,d in f.fixed(text,wire,m,27):
        walk(s,d,tuple(range(83)),(),(1<<len(obs))-1,0)
    return hits

def backward(text,wire,i,obs,m,path):
    base=b.constraints(text,wire,path,27)
    start=b.propagate(base,[(26,0)],{},m,27)
    if start is None: return {}
    out={}
    gs=[27+x for x in wire[i]]
    # Only the positions fixed by space are needed for a first rejection.
    # Every surviving unanchored edge then enters the exact graph.
    for z,short in enumerate(obs):
        for gap in range(36):
            for flag in [0,26]:
                row=short[:gap]+(flag,)+short[gap:]
                todo=[]
                for j,t in enumerate(row):
                    if j==gap: continue
                    v=gs[j]
                    if t in start and v in start:
                        if path(row[:j])[0][start[t]]!=start[v]: break
                    else: todo.append((t,v,j))
                else:
                    graph=defaultdict(list,{u:r[:] for u,r in base.items()})
                    fixed=start.copy()
                    for t,v,j in todo:
                        fixed=b.extend(graph,fixed,(t,v,path(row[:j])),m,27)
                        if fixed is None: break
                    else:
                        v=gs[gap]
                        perm=path(row[:gap])
                        for t in ([26] if flag else range(26)):
                            if t in fixed and v in fixed and perm[0][fixed[t]]!=fixed[v]: continue
                            alt=graph.copy()
                            alt[t]=graph.get(t,[])[:]
                            alt[v]=graph.get(v,[])[:]
                            d=b.extend(alt,fixed.copy(),(t,v,perm),m,27)
                            if d is not None:
                                w=b.fit(alt,d,m,27)
                                if w: out[z,gap,t]=w
    return out

def method(p,m,rev):
    result={}
    if rev: path=b.tables(m,27)
    for i,r in enumerate(p['crib']):
        short=replace(p,i,[])['crib']
        obs=tuple(damaged(r,0))
        a=backward(short,p['glyphs'],i,obs,m,path) if rev else aligned(short,p['glyphs'],i,obs,m)
        for (z,g,t),key in a.items(): result[i,obs[z],g,t]=key
    return result

def analyze(p,r,moves,allfits):
    counts=Counter()
    examples={}
    rows=[]
    for i,a in enumerate(p['crib']):
        for short,gaps in damaged(a,0).items():
            support=allfits[i,short]
            counts['pooled']+=1
            counts['raw']+=len(gaps)
            counts['pooledHits']+=len(support)
            counts['pooledMoveAmb']+=len({x for x,g,t in support})>1
            texts={tuple(restore(short,g,t)) for x,g,t in support}
            counts['pooledTextAmb']+=len(texts)>1
            counts['pooledGapAmb']+=len({g for x,g,t in support})>1
            if len(support)>len(gaps): rows.append([i,gaps,sorted(support)])
            for j in gaps:
                assert (r['rank'],j,a[j]) in support
                known={tuple(restore(short,g,t)) for x,g,t in support if j==g}
                flags={'knownTextAmb':len(known)>1,'unknownTextAmb':len(texts)>1,
                       'locationOnly':len(known)==1<len(texts),
                       'knownMoveAmb':any(x!=r['rank'] and j==g for x,g,t in support),
                       'unknownMoveAmb':any(x!=r['rank'] for x,g,t in support),
                       'tokenTextAmb':len({tuple(restore(short,g,t)) for x,g,t in support if t==a[j]})>1,
                       'unknownGapAmb':len({g for x,g,t in support})>1}
                for tag,flag in flags.items():
                    counts[tag]+=flag
                    if not flag: continue
                    for x,g,t in support:
                        new=restore(short,g,t)
                        if new==a or ('Move' in tag and x==r['rank']): continue
                        if tag.startswith('known') and g!=j: continue
                        if tag=='tokenTextAmb' and t!=a[j]: continue
                        if tag=='unknownGapAmb' and g==j: continue
                        dist=sum(z!=w for z,w in zip(a,new))
                        item=[dist,i,j,g,t,x]
                        if tag not in examples or item<examples[tag]['index']:
                            examples[tag]=dict(index=item,key=support[x,g,t])
    return dict(counts=counts,exceptions=rows,examples=examples)

def run():
    start=cpu()
    prior=json.loads((OUT/'primary.json').read_text())
    out=[]
    for pair,(p,r) in enumerate(data(),1):
        moves,_=allmoves(pair,r)
        runs=[]
        allfits=defaultdict(dict)
        for x,m in enumerate(moves,1):
            try:
                a,t=solve.timed(method,p,m,False,limit=30)
                z,u=solve.timed(method,p,m,True,limit=30)
            except TimeoutError:
                print('cap',pair,x,flush=True)
                runs.append([x,'UNKNOWN'])
                continue
            assert a.keys()==z.keys()
            runs.append([x,len(a),t,u])
            seen=set()
            for (i,w,g,y),key in sorted(a.items()):
                word=tuple(restore(w,g,y))
                if (i,word) not in seen:
                    q=replace(p,i,list(word))
                    literal(q,m,key)
                    solve.replay(q,m,z[i,w,g,y])
                    seen.add((i,word))
                allfits[i,w][x,g,y]=key
            if x%100==0: print('progress',pair,x,cpu()-start,flush=True)
        for i,js,hits in prior['grids'][pair-1]['supports']:
            a=p['crib'][i]
            w=tuple(a[:js[0]]+a[js[0]+1:])
            assert sorted([x,g,y] for x,g,y in allfits[i,w] if g>=30)==hits
        obj=analyze(p,r,moves,allfits)
        out.append(dict(pair=pair,runs=runs,**obj))
        save('window.json',dict(cpu=cpu()-start,grids=out))
        print(pair,obj['counts'],cpu()-start,flush=True)
if __name__=='__main__': run()
