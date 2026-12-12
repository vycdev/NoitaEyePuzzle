"""Audit N and D, including exact short-run N marginals over whole bodies."""
from main import *
from support import histogram
from functools import lru_cache

def project(s):
    # For every two ranks, count sets of four successive blocks and interior monochrome
    # runs. Each extra member of an interior monochrome run is one nest.
    pos=defaultdict(list)
    for i,t in enumerate(s):
        pos[t].append(i)
    n=c=0
    for a,b in combinations([v for v in pos.values() if len(v)>1],2):
        t=[s[i] for i in sorted(a+b)]
        lengths=[len(list(g)) for _,g in __import__('itertools').groupby(t)]
        n+=sum(q-1 for q in lengths[1:-1])
        c+=max(0,len(lengths)-3)
    return n,c

def shapes(length):
    def extend(s,counts):
        if len(s)==length:
            yield s
            return
        for i,k in enumerate(counts):
            if k==1 and i!=s[-1]:
                y=counts[:]
                y[i]+=1
                yield from extend(s+[i],y)
        yield from extend(s+[len(counts)],counts+[1])
    yield from extend([],[])

def marginal(m,intervals,focus):
    a,b=focus
    counts=Counter(t for lo,hi in intervals for t in m[lo:hi])
    assert max(counts.values())<=2
    boundary=set()
    for lo,hi in intervals:
        boundary.add(m[lo-1])
        boundary.update(m[hi:hi+1])
    fixed=sorted(boundary&set(counts))
    generic=Counter(k for t,k in counts.items() if t not in fixed)
    initial=(generic[1],generic[2],tuple(counts[t] for t in fixed))

    def key(t):
        return fixed.index(t) if t in fixed else -1

    def completions(parts):
        # At a gap, restart with the actual left boundary. Ordinary singleton
        # residue of a two-use symbol just played has a single-step embargo.
        spec=[]
        for lo,hi in parts:
            for i in range(lo,hi):
                spec.append((key(m[lo-1]) if i==lo else None,
                             key(m[hi]) if i+1==hi and hi<len(m) else -1))
        @lru_cache(None)
        def walk(i,u,d,f,prev):
            if i==len(spec):
                assert u+d+sum(f)==0
                return 1
            L,R=spec[i]
            if L is not None: prev=L
            z=0
            singles=u-(prev==-2)
            if singles: z+=singles*walk(i+1,u-1,d,f,-1)
            if d: z+=d*walk(i+1,u+1,d-1,f,-2)
            for j,k in enumerate(f):
                if k and j!=prev and j!=R:
                    z+=walk(i+1,u,d,f[:j]+(k-1,)+f[j+1:],j)
            return z
        return lambda u,d,f:walk(0,u,d,f,-1)
    whole=completions(intervals)(*initial)
    rest=completions([z for z in intervals if z!=focus])
    L,R=key(m[a-1]),key(m[b]) if b<len(m) else -1

    @lru_cache(None)
    def assign(tasks,u,d,f,spent):
        # Reserve entire pattern labels at once. A residual singleton from
        # a double assigned to a singleton is unavailable within this run.
        if not tasks: return rest(u+spent,d,f),1
        k,left,right=tasks[0]
        opts=[]
        if u and k==1: opts.append((u,u-1,d,f,spent))
        if d: opts.append((d,u,d-1,f,spent+2-k))
        for j,t in enumerate(f):
            if t>=k and not ((left and j==L) or (right and j==R)):
                # Negative bitwise complement marks used special labels.
                opts.append((1,u,d,f[:j]+(~(t-k),)+f[j+1:],spent))
        z=w=0
        for mult,uu,dd,ff,ss in opts:
            if len(tasks)==1: ff=tuple(v if v>=0 else ~v for v in ff)
            count,words=assign(tasks[1:],uu,dd,ff,ss)
            z+=mult*count
            w+=mult*words
        return z,w
    h=Counter()
    shapes_ok=0
    strings=0
    for s in shapes(b-a):
        tasks=tuple(sorted((k,i==s[0],i==s[-1]) for i,k in Counter(s).items()))
        z,w=assign(tasks,*initial,0)
        if z:
            assert quad(s)==sweep(s)==project(s)
            h[quad(s)]+=z
            shapes_ok+=1
            strings+=w
    assert sum(h.values())==whole
    vals=[score(i,j) for i,j in h if i+j]
    return dict(total=whole,patterns=shapes_ok,local_strings_before_completion_check=strings,
                hist=histogram(h),empty=h[0,0]/whole,
                limits=[min(vals),max(vals)] if vals else None)

def tiny():
    from itertools import permutations
    n=0
    for m in ['abcdefabca','abacbadcab','babcdeabca','ababcdedcb']:
        for intervals in [[(1,5),(6,9)],[(1,4),(5,10)]]:
            cells=[i for a,b in intervals for i in range(a,b)]
            if max(Counter(m[i] for i in cells).values())>2:continue
            for a,b in intervals:
                h=Counter()
                for z in set(permutations(m[i] for i in cells)):
                    s=list(m)
                    for i,t in zip(cells,z):s[i]=t
                    if all(i!=j for i,j in zip(s,s[1:])):
                        h[quad(s[a:b])]+=1
                assert histogram(h)==marginal(m,intervals,(a,b))['hist']
                n+=1
    return n

def main():
    start=time.monotonic()
    out=dict(tiny=tiny())
    x,_,runs=load()
    expected=json.loads((OUT/'main.json').read_text())['eye']
    support=json.loads((OUT/'support.json').read_text())['rows']
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    bounds=[]
    for p,a,b in runs:
        intervals=[(lo,hi) for q,lo,hi in runs if p==q]
        bounds.append(marginal(x[p],intervals,(a,b)) if b-a<=10 else None)
    pairs=[project(s) for s in obs]
    assert [list(t) for t in pairs]==[z['nc'] for z in expected['runs']]
    def sum_pairs(values,p):
        return tuple(sum(t[j] for t,r in zip(values,runs) if r[0]!=p) for j in (0,1))
    out['rows']=[]
    gen=n_sampler(x,runs)
    samplers=list(map(EulerSampler,obs))
    for k in ['N','D']:
        sample=[Counter() for s in runs]
        pool=Counter()
        leave=[[] for p in names]
        for j in range(999):
            r=rng('eye.0.'+k,j)
            paths=gen(r) if k=='N' else [tuple(o.draw(r)) for o in samplers]
            y=[m[:] for m in x]
            for (p,a,b),s,h in zip(runs,paths,sample):
                y[p][a:b]=s
                h[s]+=1
            assert legal(y)
            assert all(Counter(u)==Counter(v) for u,v in zip(x,y))
            if k=='D':
                assert all(Counter(zip(u,u[1:]))==Counter(zip(v,v[1:])) for u,v in zip(x,y))
            v=[project(s) for s in paths]
            pool[sum_pairs(v,-1)]+=1
            for p in range(9):leave[p].append(score(*sum_pairs(v,p)))
        assert histogram(pool)==expected[k]['hist']
        for p,col in enumerate(leave):
            d=score(*sum_pairs(pairs,p))-statistics.fmean(col)
            assert abs(d-expected[k]['loo'][names[p]]['delta'])<1e-14
        for i,(h,s,row) in enumerate(zip(sample,obs,expected['runs'])):
            assert len(h)==row[k]['distinct'] and len(set(h)-{s})==row[k]['nonidentity']
            hist=Counter()
            for word,mass in h.items(): hist[project(word)]+=mass
            exact=bounds[i] if k=='N' else support[i]
            if exact and 'hist' in exact:
                assert set(hist)<={(a,b) for a,b,_ in exact['hist']}
            if k=='N':out['rows'].append(dict(panel=row['panel'],start=row['start'],N=bounds[i]))
            rec=out['rows'][i]
            rec[k+'_empty']=hist[0,0]
            rec[k+'_bins']=len(hist)
            if k=='D' and 'hist' in exact:
                rec['D_exact_bins']=len(exact['hist'])
                rec['D_exact_NC']=[sum(z[j]*z[2] for z in exact['hist'])/exact['size'] for j in (0,1)]
                rec['D_sample_NC']=[sum(z[j]*v for z,v in hist.items())/999 for j in (0,1)]
    out.update(seconds=time.monotonic()-start)
    print(out['tiny'],out['seconds'])
    (OUT/'audit.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
