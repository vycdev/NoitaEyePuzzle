"""Minimum number of locally compatible pieces, freely placed."""
import itertools, json, time
from functools import lru_cache
import screen, replay


def windows(bodies):
    for name,b in bodies.items():
        for step in (1,-1):
            for i in range(len(b)):
                yield name,i,step,b[i::step]


def reach(s,ws,hom):
    # Gather longest compatible interval at each source position.
    ans=[]
    for i in range(len(s)):
        best=0
        for name,j,d,y in ws:
            if len(y)<=best:
                continue
            seen={}
            for n,(c,g) in enumerate(zip(s[i:],y)):
                if seen.setdefault(g,c)!=c or (not hom and seen.setdefault(c,g)!=g):
                    break
            else:
                n=min(len(y),len(s)-i)
            if n>best:
                best=n
                witness=[name,j,d]
        ans.append([i+best,witness])
    return ans


def minpieces(reach,cuts):
    paths={0:[]}
    for stop in cuts[1:]:
        options=[paths[i]+[[i,stop,*reach[i][1]]] for i in paths if reach[i][0]>=stop]
        if options:
            paths[stop]=min(options,key=len)
    return paths.get(cuts[-1])


def pairs(seq):
    # Previous-distance representation for independent comparison
    last={}
    for i,v in enumerate(seq):
        yield i-last.get(v,i)
        last[v]=i


def independent(s,ws,hom,cuts):
    # Greedy longest feasible prefix is optimal by suffix closure.
    i=0
    while i<len(cuts)-1:
        start=cuts[i]
        p=list(pairs(s[start:]))
        m=0
        for q in ws:
            n=0
            for j,(u,v) in enumerate(zip(p,q)):
                if hom:
                    if v and s[start+j]!=s[start+j-v]:
                        break
                elif u!=v:
                    break
                n+=1
            m=max(m,n)
        js=[j for j in range(i+1,len(cuts)) if cuts[j]<=start+m]
        if not js:
            yield None
            return
        i=max(js)
        yield cuts[i]


def split(s,cuts,bodies,hom):
    ws=list(windows(bodies))
    q=[tuple(pairs(x)) for *_,x in ws]
    r=reach(s,ws,hom)
    out={}
    for label,bounds in [('any',list(range(len(s)+1))),('verse',cuts)]:
        path=minpieces(r,bounds)
        greedy=list(independent(s,q,hom,bounds))
        assert (path is None)==(None in greedy)
        if path:
            assert len(path)==len(greedy)
            for i,k,name,j,d in path:
                y=bodies[name][j::d][:k-i]
                assert len(y)==k-i
                assert not (replay.edges(y)-replay.edges(s[i:k]))
                assert hom or replay.edges(y)==replay.edges(s[i:k])
        out[label]=path
    out['impossible']=[i+1 for i,(l,h) in enumerate(zip(cuts,cuts[1:])) if r[l][0]<h]
    return out


def variants(line):
    candidates={''}
    for c in ''.join(line):
        extended={s+c if not s.endswith(c) else s for s in candidates}
        candidates=extended if c not in screen.V else candidates|extended
    return candidates


def brute(words):
    w=''.join(words)
    vowels=[i for i,c in enumerate(w) if c in 'AEIOUYÄÖ']
    for i in range(1<<len(vowels)):
        drop={v for j,v in enumerate(vowels) if i>>j&1}
        yield ''.join(k for k,g in itertools.groupby(c for j,c in enumerate(w) if j not in drop))


def main():
    t=time.monotonic()
    bodies=screen.eyes()[0]
    assert bodies==replay.physical()[0]
    out={}
    for a in range(2):
        s,cuts=screen.project(screen.source(),a)
        y=list(map(ord,s))
        for hom in [False,True]:
            assert len(split(s,cuts,{'plant':y},hom)['any'])==1
            bad=y[:]
            bad[cuts[-3]]=y[s.index('N')]
            assert len(split(s,cuts,{'broken':bad},hom)['any'])>1
            rec=split(s,cuts,bodies,hom)
            out[str((a,hom))]=rec
            print(a,hom,len(rec['any']),len(rec['verse'] or []),rec['impossible'],flush=True)

    ws=list(windows(bodies))
    @lru_cache(None)
    def indexes(n):
        prev=screen.Counter(tuple(pairs(y[:n])) for *_,y in ws if len(y)>=n)
        eq=screen.Counter(frozenset(replay.edges(b[j:j+n][::d]))
                          for b in bodies.values() for j in range(len(b)-n+1) for d in [1,-1])
        return prev,eq
    isolated=[]
    for line in screen.source():
        choices=variants(line)
        assert choices==set(brute(line))
        hits=trials=good=0
        for s in sorted(choices):
            prev,eq=indexes(len(s))
            n=prev[tuple(pairs(s))]
            assert n==eq[frozenset(replay.edges(s))]
            trials+=sum(prev.values())
            hits+=n
            good+=bool(n)
        isolated.append([len(choices),trials,good,hits])
    print(isolated,time.monotonic()-t)
    out['isolated']=isolated
    (screen.OUT/'pieces.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
