"""Disjoint required cuts for arbitrary per-occurrence vowel retention."""
import time, json
from functools import lru_cache
import screen, replay, pieces


def index(bodies):
    @lru_cache(None)
    def by_length(n):
        return {tuple(pieces.pairs(y[:n])) for *_,y in pieces.windows(bodies) if len(y)>=n}
    return by_length


def certificates(raw,anchors,lookup):
    # Filter by previous distance at each mandatory consonant. A run
    # collapsed at the next step cannot invalidate an existing prefix.
    failures=[]
    for i,start in enumerate(anchors):
        candidates={raw[start]}
        for j in range(i+1,len(anchors)):
            stop=anchors[j]
            prev=anchors[j-1]
            for c in raw[prev+1:stop+1]:
                new={s if s.endswith(c) else s+c for s in candidates}
                candidates = new|candidates if c in screen.V else new
            candidates={s for s in candidates if tuple(pieces.pairs(s)) in lookup(len(s))}
            if not candidates:
                failures.append((i,j))
                break
    return failures


def pack(failures,n):
    chosen=[]
    for i,j in sorted(failures,key=lambda t:t[1]):
        if not chosen or chosen[-1][1]<=i:
            chosen.append((i,j))
    score=[0]*n
    for end in range(1,n):
        score[end]=max([score[end-1]]+[score[start]+1 for start,stop in failures if stop==end])
    assert len(chosen)==score[-1]
    return chosen


def main():
    t=time.monotonic()
    raw=''.join(sum(screen.source(),[]))
    anchors=[i for i,c in enumerate(raw) if c not in screen.V]
    bodies=screen.eyes()[0]
    lookup=index(bodies)
    failures=certificates(raw,anchors,lookup)
    chosen=pack(failures,len(anchors))
    independent=replay.physical()[0]
    @lru_cache(None)
    def inventory(n):
        return {frozenset(replay.edges(b[i:i+n][::d])) for b in independent.values()
                for i in range(len(b)-n+1) for d in [1,-1]}
    verified=[]
    for i,j in chosen:
        part=raw[anchors[i]:anchors[j]+1]
        variants=set(pieces.brute([part]))
        assert not any(frozenset(replay.edges(s)) in inventory(len(s)) for s in variants)
        verified.append([anchors[i],anchors[j],part,len(variants)])
    for arm in [0,1]:
        plant=replay.spell(replay.lines(),arm)[0]
        # Check all proposed obstructions against the true local projection,
        # even when an endpoint has merged with a neighbouring consonant.
        loc=index({'plant':list(map(ord,plant))})
        for l,h,part,_ in verified:
            assert any(tuple(pieces.pairs(z)) in loc(len(z)) for z in pieces.brute([part]))
    rec=dict(letters=len(raw),anchors=len(anchors),minimal_ends=failures,packed=verified)
    (screen.OUT/'anchors.json').write_text(json.dumps(rec)+'\n')
    print(len(raw),len(anchors),len(failures),len(chosen),verified,time.monotonic()-t)


if __name__=='__main__':
    main()
