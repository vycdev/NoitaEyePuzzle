"""Interval witnesses for E3. No native library required."""
import json, time
from replay import load, out

def cover(x,marker):
    n=len(x)
    g=0
    intervals=[]
    while g<=n:
        last=x[:g]+[marker]+x[g:]
        lf=[0]*(n+1)
        for i,j in enumerate(sorted(range(n+1),key=last.__getitem__)):
            lf[j]=i
        seen=set()
        options=[]
        for j in range(n+1):
            if j in seen: continue
            cycle=[]
            while j not in seen:
                seen.add(j)
                cycle.append(j)
                j=lf[j]
            if g in cycle: continue
            end=min([v-1 for v in cycle if v>g]+[n])
            options.append((-end,len(cycle),cycle))
        stop,_,cycle=min(options)
        intervals.append([g,-stop,cycle])
        g=1-stop
    return intervals

def verify(x,marker,intervals):
    start=0
    for a,b,cycle in intervals:
        assert start==a<=b and cycle and len(set(cycle))==len(cycle)
        assert all(j<a or j>b for j in cycle)
        for g in (a,b):
            y=x[:g]+[marker]+x[g:]
            for j,k in zip(cycle,cycle[1:]+cycle[:1]):
                assert sum(v<y[j] for v in y)+y[:j].count(y[j])==k
        start=b+1
    assert start==len(x)+1

if __name__=='__main__':
    t=time.perf_counter()
    bodies,raw=load()
    modes=[]
    report=json.loads((out/'replay.json').read_text())['reports']
    for i in range(8):
        packet=[b[i//4:][::-1 if i&2 else 1] for b in bodies]
        marker=125 if i&1 else -1
        intervals=cover(packet[4],marker)
        verify(packet[4],marker,intervals)
        parity=[]
        for x,g,obs in zip(packet,raw,report[i]):
            inv=sum(v>w for j,v in enumerate(x) for w in x[j+1:])
            parity.append((inv+(len(x)-g if i&1 else g)-len(x))%2)
            assert parity[-1]==(len(obs['raw_cycle_lengths'])-1)%2
        print(i,len(intervals),sum(len(row[2]) for row in intervals),sum(parity))
        modes.append(dict(intervals=intervals,raw_parity_failures=parity))
    (out/'certificate.json').write_text(json.dumps(dict(seconds=time.perf_counter()-t,modes=modes)))
