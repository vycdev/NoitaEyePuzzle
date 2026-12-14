"""Nonlinear opening check, no assumed order of the 83 cards."""
from openings import *
from functools import reduce
from operator import or_
import offsets as prior


def force_a(x,y,start,blocks):
    bits=0
    for j in range(blocks):
        i=start+3*j
        if x[i-(j>0):i+3]==y[i-(j>0):i+3]:
            bits|=1<<j
    return bits


def force_b(x,y,start,blocks):
    same=[a==b for a,b in zip(x[start:],y[start:])]
    fixed=[s and (t==0 or same[t-1]) for t,s in enumerate(same)]
    return sum(1<<j for j in range(blocks) if all(fixed[3*j:3*j+3]))


def options_a(rows,start,mask):
    states={frozenset()}
    for (x,y),m in zip(itertools.combinations(rows,2),mask):
        last=None
        for t in range(m.bit_length()*3):
            i=t+start
            if (m>>(t//3))&1 and x[i]!=y[i]:
                cur=frozenset((x[i],y[i]))
                choices=[]
                if t==0 or x[i-1]==y[i-1]:
                    choices=[cur]
                elif last and last!=cur:
                    choices=[last,cur]
                if choices:
                    states={s|a for s in states for a in choices if len(s|a)<=4}
                    if not states:
                        return False
                last=cur
            else:
                last=None
    return True


def options_b(rows,start,mask):
    clauses=set()
    for (x,y),m in zip(itertools.combinations(rows,2),mask):
        active={start+3*j+k for j in range(m.bit_length()) if m&(1<<j) for k in range(3)}
        pairs={i:((1<<x[i])|(1<<y[i])) for i in active if x[i]!=y[i]}
        for i,k in pairs.items():
            if i==start or x[i-1]==y[i-1]:
                clauses.add((k,k))
            elif i-1 in pairs and (x[i-1],y[i-1])!=(y[i],x[i]):
                clauses.add((k,pairs[i-1]))
    def ok(bits):
        if bits.bit_count()>4:
            return False
        for a,b in clauses:
            if a&bits!=a and b&bits!=b:
                return ok(bits|a) or (a!=b and ok(bits|b))
        return True
    return ok(0)


def inspect(route,text,rows,start,n,extra=None):
    force,options=(force_a,options_a) if route=='a' else (force_b,options_b)
    bits=force(*rows[:2],start,n)
    prefix=next((k for k in range(n) if not bits&(1<<k)),n)
    assert prefix>=6
    # Append virtual suffix so the fixed 120-character helper admits every
    # start with 4*n real characters and no padded test positions.
    data=text+bytes([255])*(120-4*n)
    groups=prefixes(data,4*prefix,route)
    bound=sum(len(g)**2 for g in groups)
    assert bound<=CAP
    word=np.lib.stride_tricks.sliding_window_view(np.frombuffer(text,np.uint8),4).view('V4').ravel()
    if route=='a':
        def same(i,j):
            return sum(1<<k for k in range(n)
                       if text[i+4*k:i+4*k+4]==text[j+4*k:j+4*k+4])
    else:
        def same(i,j):
            ok=word[i:i+4*n:4]==word[j:j+4*n:4]
            return int.from_bytes(np.packbits(ok,bitorder='little'),'little')
    @lru_cache(None)
    def accept(a,b,m):
        return options([rows[a],rows[b]],start,[m])
    pair=Counter()
    triple=Counter()
    h=0
    for g in groups:
        # The third panel breaks the i,j symmetry of the two-panel test.
        for i,j in itertools.product(g,repeat=2):
            v=same(i,j)
            if bits&v!=bits:
                continue
            pair[v]+=1
            if not accept(0,1,v):
                continue
            for k in g:
                h+=1
                if h>CAP:
                    raise OverflowError('E2 joins')
                w,u=same(i,k),same(j,k)
                if any(m&force(rows[l],rows[2],start,n)!=force(rows[l],rows[2],start,n)
                       or not accept(l,2,m) for l,m in enumerate((w,u))):
                    continue
                if not options(rows,start,[v,w,u]):
                    continue
                if any((v&w&u)>>(t//3)&1 and len({r[start+t] for r in rows})==3 and
                       (t==0 or len({r[start+t-1] for r in rows})==1) for t in range(3*n)):
                    continue
                if extra is None or extra(v,w,u):
                    triple[v,w,u]+=1
    counts=[bound,sum(pair.values()),sum(v for m,v in pair.items() if accept(0,1,m)),h,sum(triple.values())]
    return counts,[i for i in range(n) if bits&(1<<i)],sorted(pair.items())


def check():
    tiny=plants=0
    for d in itertools.permutations(range(4)):
        for a,b in itertools.combinations(range(3),2):
            bins=defaultdict(list)
            for path in itertools.product(range(3),repeat=3):
                bins[tuple(a if j==b else j for j in path)].append(ind.write_slots(d,[55],path))
            for paths in bins.values():
                for x,y in itertools.product(paths,repeat=2):
                    assert options_a((x,y),1,[1]) and options_b((x,y),1,[1])
                    assert force_a(x,y,1,1)==force_b(x,y,1,1)
                    tiny+=1
    rng=random.Random(751)
    for lang,space,text in corpus('a'):
        for start in [1,3]:
            for _ in range(8):
                d=rng.sample(range(83),83)
                q=rng.sample(range(82),82)
                v=rng.randrange(81)
                locs=rng.sample(range(len(text)-120),3)
                excerpts=[bytearray(text[i:i+120]) for i in locs]
                for i in (1,2):
                    excerpts[i][:32]=excerpts[0][:32]
                    excerpts[i][44:68]=excerpts[0][44:68]
                paths=[[] for x in excerpts]
                for j in range(30):
                    used={}
                    for i,x in enumerate(excerpts):
                        key=bytes(x[4*j:4*j+4])
                        if key not in used:
                            while True:
                                block=rng.choices(range(81),k=3)
                                block[0]=v
                                if block not in used.values():
                                    used[key]=block
                                    break
                        paths[i].extend(q[81 if z==v and rng.randrange(2) else z] for z in used[key])
                wires=[ind.write_slots(d,[d[74+k]]+([66,5] if start==3 else []),r)
                       for k,r in enumerate(paths)]
                masks=[eq_a(bytes(a+b),0,120) for a,b in itertools.combinations(excerpts,2)]
                assert options_a(wires,start,masks) and options_b(wires,start,masks)
                for (u,w),m in zip(itertools.combinations(wires,2),masks):
                    f=force_a(u,w,start,30)
                    assert f==force_b(u,w,start,30) and f&m==f
                plants+=1
    return tiny,plants


def main():
    cpu=time.process_time()
    tiny,plants=check()
    wa=p.inputs()[0][:3]
    wb=p.w.load_trigrams()[:3]
    assert wa==wb
    thresholds=[]
    for start in (1,3):
        v=[prior.common_limit(a,b,start) for a,b in itertools.combinations(wa,2)]
        assert v==[prior.independent_limit(a,b,start) for a,b in itertools.combinations(wb,2)]
        thresholds.append(v)
    print(tiny,plants,thresholds)
    results=[]
    for r in ('a','b'):
        st=time.process_time()
        out=[]
        for lang,s,t in corpus(r):
            for start in (1,3):
                for n in (16,30):
                    counts,forced,hist=inspect(r,t,wa if r=='a' else wb,start,n)
                    out.append([lang,s,start,n,counts,forced,hist])
                    print(r,lang,s,start,n,counts,forced,flush=True)
        results.append(out)
        save('anydeck_'+r,dict(rows=out,fields='lang spaced start blocks (prefix, forced, cover, expanded, triple) required histogram',
              tiny=tiny,plants=plants,thresholds=thresholds,cpu=time.process_time()-st))
    assert results[0]==results[1]
    print('total CPU',time.process_time()-cpu)


if __name__=='__main__':
    main()
