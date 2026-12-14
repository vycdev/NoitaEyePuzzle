"""Run from the root with W572 env + W640/W592 on PYTHONPATH."""
from common654 import cpu, save, digest, solve, damaged, restore, replace, data, allmoves
from collections import Counter, defaultdict
from itertools import permutations, product
import sys
import forward654 as f
import reverse654 as b

def panel(p,i,h):
    obs=damaged(p['crib'][i],h)
    return replace(p,i,p['crib'][i][:h])['crib'],tuple(obs)

def method(module,p,m,k,h):
    w=module.clean(p['crib'],p['glyphs'],m,k)
    out={}
    for i in range(len(p['crib'])):
        text,obs=panel(p,i,h)
        a=module.solve_panel(text,p['glyphs'],i,obs,m,k,h)
        out.update({(i,*x):v for x,v in a.items()})
    return w,out

def compare(p,m,k,h):
    (c,a),t=solve.timed(method,f,p,m,k,h,limit=30)
    (d,z),u=solve.timed(method,b,p,m,k,h,limit=30)
    assert a.keys()==z.keys() and bool(c)==bool(d)
    if c:
        for w in c,d: solve.replay(p,m,w)
    for (i,l,j,y),w in a.items():
        obs=panel(p,i,h)[1][l]
        q=replace(p,i,restore(obs,j,y))
        assert (q==p)==bool(q==p and c)
        for key in w,z[i,l,j,y]: solve.replay(q,m,key)
    return c,a,[t,u]

def tiny():
    start=cpu()
    count=Counter()
    for n,k,rows,h in [(5,2,[[1,0,1,1],[0,1,0,0]],1),(6,3,[[0,2,1,0],[2,1,1,0]],1)]:
        def enc(r,deck,m,sites):
            w=[]
            for x in r:
                w.append(deck[sites[x]])
                deck=tuple(deck[((m[s] if x==k-1 else s)+1)%n] for s in range(n))
            return w
        wire=[enc(r,tuple(range(n)),tuple(range(n)),tuple(range(2,2*k,2))+(0,)) for r in rows]
        p=dict(crib=rows,glyphs=wire)
        tests=defaultdict(set)
        for i,row in enumerate(rows):
            for l,short in enumerate(damaged(row,h)):
                for j,t in product(range(h,len(row)),range(k)):
                    tests[i,tuple(restore(short,j,t))].add((i,l,j,t))
        for m in permutations(range(n)):
            good=set()
            clean=False
            for alt in permutations(range(1,n),k-1):
                sites=alt+(0,)
                if any(m[s]==n-1 or (s+1)%n in sites for s in sites): continue
                for deck in permutations(range(n)):
                    count['keys']+=1
                    ok=[enc(r,deck,m,sites)==w for r,w in zip(rows,wire)]
                    clean|=all(ok)
                    if any(ok):
                        for (i,r),events in tests.items():
                            if ok[1-i] and enc(r,deck,m,sites)==wire[i]:
                                good.update(events)
            c,a,_=compare(p,m,k,h)
            assert bool(c)==clean and good==a.keys()
            count['moves']+=1
            count['clean']+=clean
            count['positive']+=len(good)
            count['negative']+=sum(map(len,tests.values()))-len(good)
            count['rival']+=bool(good) and not clean
    save('tiny.json',dict(cpu=cpu()-start,counts=count))
    print(count,cpu()-start)

def assess(p,r,fits,moves,h=30):
    counts=Counter()
    examples={}
    rows=[]
    for i,row in enumerate(p['crib']):
        for a,(obs,js) in enumerate(damaged(row,h).items()):
            support=sorted(fits[i,a])
            rows.append([i,js,support])
            counts['pooled']+=1
            counts['deletions']+=len(js)
            counts['spaces']+=int(row[js[0]]==26)*len(js)
            counts['candidates']+=len({tuple(restore(obs,j,t)) for j in range(h,len(row)) for t in range(27)})
            for j in js:
                assert (r['rank'],j,row[j]) in support
            for label,den,options in [('unknown',1,support),('raw',len(js),support)]+[
                    ('known',1,[x for x in support if x[1]==z]) for z in js]:
                size=dict(moves={x for x,j,t in options},gap={j for x,j,t in options},
                          token={t for x,j,t in options},text={tuple(restore(obs,j,t)) for x,j,t in options})
                counts[label+'_hits']+=len(options)*den
                for key,v in size.items():
                    counts[label+'_'+key+'Amb']+=den*(len(v)>1)
                    counts[label+'_'+key+'Count']+=den*len(v)
                counts[label+'_joint']+=den*(len(options)==1)
            for x,j,t in support:
                new=restore(obs,j,t)
                d=sum(v!=z for v,z in zip(new,row))
                if not d: continue
                tag='move' if x!=r['rank'] else 'text'
                item=[d,i,js[0],j,t,x]
                if tag not in examples or item<examples[tag]['index']:
                    examples[tag]=dict(index=item,original=row[h:],restored=new[h:],wire=p['glyphs'][i][h:],
                        originalKey=fits[i,a][r['rank'],js[0],row[js[0]]],otherKey=fits[i,a][x,j,t])
    return dict(counts=counts,examples=examples,supports=rows)

def run(expand):
    start=cpu()
    grids=data()
    out=[]
    for i,(p,r) in enumerate(grids,1):
        moves,status=allmoves(i,r)
        if not expand: moves=r['offers']
        runs=[]
        fits=defaultdict(dict)
        for x,m in enumerate(moves,1):
            c,a,t=compare(p,m,27,30)
            assert bool(c)==(x==r['rank'])
            for (panel_id,l,j,y),w in a.items(): fits[panel_id,l][x,j,y]=w
            runs.append([x,len(a),t])
        obj=assess(p,r,fits,moves)
        print(i,len(moves),len(fits),obj['counts']['unknown_textAmb'],obj['counts']['unknown_movesAmb'],cpu()-start,flush=True)
        out.append(dict(pair=i,rank=r['rank'],status=status,runs=runs,moveHash=digest(moves),**obj))
        save('expanded.json' if expand else 'primary.json',dict(cpu=cpu()-start,grids=out))
if __name__=='__main__':
    if sys.argv[1]=='tiny': tiny()
    else: run(sys.argv[1]=='expanded')
