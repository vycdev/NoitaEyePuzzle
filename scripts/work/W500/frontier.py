"""Pareto frontier for independent injective pieces and optional vowels."""
from functools import lru_cache
import time, json
import pieces, screen, replay


def matcher(bodies):
    @lru_cache(None)
    def table(n):
        return {tuple(pieces.pairs(y[:n])):(name,j,d)
                for name,j,d,y in pieces.windows(bodies) if len(y)>=n}
    def locate(s):
        return table(len(s)).get(tuple(pieces.pairs(s)))
    return locate


def nondominated(costs):
    best=float('inf')
    for count in sorted(costs):
        v,path=costs[count]
        if v<best:
            best=v
            yield count,(v,path)


def advance(raw,locate,free=True):
    # For every distinct current string retain a Pareto set by piece count
    # and emitted vowels. The path is the tuple of earlier piece strings.
    states={'':{0:(0,())}}
    for c in raw:
        vowel=c in screen.V
        new={}
        if vowel:
            new={s:vals.copy() for s,vals in states.items()}
            if not free:
                continue
        for s,vals in states.items():
            if s.endswith(c):
                if not vowel:
                    dest=new.setdefault(s,{})
                    for k,entry in vals.items():
                        if k not in dest or entry[0]<dest[k][0]:
                            dest[k]=entry
                continue
            for cut in ([False,True] if s else [True]):
                z=c if cut else s+c
                if not locate(z):
                    continue
                dest=new.setdefault(z,{})
                for k,(v,path) in vals.items():
                    if k+cut not in dest or dest[k+cut][0]>v+vowel:
                        dest[k+cut]=(v+vowel,path+((s,) if cut and s else ()))
        states={s:dict(nondominated(vals)) for s,vals in new.items()}
    result={}
    for s,vals in states.items():
        for k,(v,path) in vals.items():
            if k not in result or result[k][0]>v:
                result[k]=(v,path+(s,))
    return dict(nondominated(result))


def audit(raw,result,bodies,locate):
    out=[]
    for count,(v,path) in result.items():
        assert len(path)==count
        text=''.join(path)
        assert sum(c in screen.V for c in text)==v
        # Independently decide if the collapsed text can be derived.
        reachable={0}
        for c in raw:
            after=reachable.copy() if c in screen.V else set()
            for i in reachable:
                if i and c==text[i-1]:
                    after.add(i)
                elif i<len(text) and text[i]==c:
                    after.add(i+1)
            reachable=after
        assert len(text) in reachable
        cuts=[]
        for s in path:
            name,start,d=locate(s)
            x=bodies[name][start::d][:len(s)]
            assert len(x)==len(s) and replay.edges(x)==replay.edges(s)
            cuts.append([s,name,start,d])
        out.append([count,v,cuts])
    return out


if __name__=='__main__':
    t=time.monotonic()
    bodies=screen.eyes()[0]
    loc=matcher(bodies)
    data={}
    for n in [13,14]:
        raw=''.join(sum(screen.source()[:n],[]))
        a=advance(raw,loc)
        b=advance(raw[::-1],loc)
        assert {k:v for k,(v,p) in a.items()}=={k:v for k,(v,p) in b.items()}
        pure=advance(raw,loc,False)
        assert max(a)==min(pure) and a[max(a)][0]==0
        if n==14:
            assert min(pure)==21
        for arm in [0,1]:
            plant=replay.spell(replay.lines()[:n],arm)[0]
            assert min(advance(raw,matcher({'p':list(map(ord,plant))})))==1
        data[n]=audit(raw,a,bodies,loc)
        print(n,[(k,v) for k,(v,p) in a.items()],time.monotonic()-t)
    (screen.OUT/'frontier.json').write_text(json.dumps(data)+'\n')
