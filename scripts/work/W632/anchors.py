"""Necessary conditions at reset, forced A and forced chart 41."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import ticket
from physical import rebuild


def packing(intervals,n):
    end = -1
    chosen = []
    dp = [0]*(n+1)
    for i in range(n):
        dp[i+1] = dp[i]
        for lo,hi in intervals:
            if hi!=i:
                continue
            dp[i+1] = max(dp[i+1],dp[lo]+1)
            if lo>end:
                chosen.append((lo,hi))
                end = hi
    assert len(chosen)==dp[n]
    return chosen


def audit(w,tail):
    z = [None]
    unconditional = []
    events = [[] for _ in range(8)]
    forced = {0:[],41:[]}
    for t in range(1,len(w)):
        u,v = w[t-1:t+1]
        r = (v-int(v>u)-17*t)%82
        pool = [i for i in range(83) if i!=u]
        assert r==(pool.index(v)-17*t)%82
        z.append(r)
        assert (r in forced)==(tail[t-1] in forced)
        if r in forced:
            assert r==tail[t-1]
            forced[r].append(t)
        reset = t==1 or z[t-1]==0
        possible = [table.index(r) for table in g.audit.TABLES[:8 if reset else 40]]
        if min(possible)>=29:
            unconditional.append(t)
        for b in range(8):
            bad = r==41 or (reset and r*pow(2*b+1,-1,82)%82>=29)
            if reset:
                assert bad==(possible[b]>=29)
            if bad:
                events[b].append((t-1 if r==41 or t==1 else t-2,t))
    return dict(forced=forced,unconditional=unconditional,events=events,
                packs=[packing(e,len(w)) for e in events])


g,_,_ = ticket.check()
assert ticket.pin(ticket.OUT/'sealed.json')==g.read(ticket.OUT/'seal.json')['output']
wire,_,_ = rebuild()
assert g.digest(g.dumps(wire))==g.read(ticket.OUT/'start.json')['wire']
for table in g.audit.TABLES:
    assert table[0]==0 and table[41]==41 and table.index(0)==0 and table.index(41)==41
for a in range(1,9):
    for b in range(8):
        p = [0,1,0,28,0,0,7,0,22,17,0,9,0,6]
        w = g.audit.forward([p],(a,b,0))[0]
        assert not audit(w,p[1:])['events'][b]
        p[3] = 41
        w = g.audit.forward([p],(a,b,0))[0]
        assert all((2,3) in e for e in audit(w,p[1:])['events'])
key = g.read(ticket.OUT/'sealed.json')['winners'][0]
# h does not feed back. Retain tails only for checking forced symbols.
texts = g.audit.invert(wire,(*key[:2],0))
records = [audit(w,p[1:]) for w,p in zip(wire,texts)]
for d in records:
    print(d['forced'],d['unconditional'])
for field in ('events','packs'):
    print(field,[sum(len(d[field][b]) for d in records) for b in range(8)])
g.write(ticket.OUT/'anchors.json',dict(utc=g.utc(),rows=records))
