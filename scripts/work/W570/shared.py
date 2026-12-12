"""Simultaneous direction feasibility; no alternate plaintexts or setting retrieval."""
from itertools import product
from functools import lru_cache
import time, json
import trial570 as t
import replay, power, bounds, directions as d

# A bit for each assignment of direction to 16 output group ordinals.
ALL=(1<<65536)-1
BACK=[ALL//((1<<(1<<i))+1)<<(1<<i) for i in range(16)]

@lru_cache(8192)
def assignment(f,r):
    a=ALL
    while f:
        m=f&-f
        a &= ALL^BACK[m.bit_length()-1]
        f-=m
    while r:
        m=r&-r
        a &= BACK[m.bit_length()-1]
        r-=m
    return a

def signatures(events):
    # For each end, record the longest suffix compatible without conflicts,
    # and per direction the start positions that would force that bit.
    result=[]
    last0=[-1]*16
    last1=[-1]*16
    left=0
    for i,(g,u,v) in enumerate(events):
        if u: last0[g]=i
        if v: last1[g]=i
        left=max(left,min(last0[g],last1[g])+1)
        if i>=left:
            result.append((i-left+1,i+1,tuple(last0),tuple(last1)))
    return sorted(result,reverse=True)

def simultaneous(panels,width):
    hits=[]
    for panel in panels:
        a=0
        for n,end,x,y in panel:
            if n<width: break
            s=end-width
            forward=sum(1<<j for j,z in enumerate(y) if z>=s)
            reverse=sum(1<<j for j,z in enumerate(x) if z>=s)
            assert not (forward&reverse)
            a|=assignment(forward,reverse)
            if a==ALL: break
        if a: hits.append(a)
    dp=[ALL]
    for a in hits:
        dp.append(0)
        for i in range(len(dp)-1,0,-1):
            dp[i]|=dp[i-1]&a
        if not dp[-1]: dp.pop()
    return len(dp)-1

def independent(pairs,width,needed):
    # Encode conflicting directions via disjoint low/high halves.
    # Per-window masks use no shared assignment bitsets.
    options=[]
    mask=(1<<width)-1
    for n,groups in pairs:
        choices=set()
        window=mask
        for _ in range(n-width+1):
            q=0
            for j,(a,b) in enumerate(groups):
                if a&window:
                    if b&window: break
                    q|=1<<j
                elif b&window:
                    q|=1<<(j+16)
            else: choices.add(q)
            window<<=1
        if choices: options.append(choices)
    if len(options)<needed: return False
    options.sort(key=len)
    def extend(i,need,mask):
        if not need: return True
        for j in range(i,len(options)-need+1):
            for q in options[j]:
                union=q|mask
                if not (union&(union>>16)) and extend(j+1,need-1,union): return True
        return False
    return extend(0,needed,0)

def branch(xs,b,desc,k,phase,step,sign,tag):
    shifts=[sign*(ord(k[(phase+step*i)%len(k)])-65) for i in range(len(k))]
    chars=d.alphabets[tag]
    valid=bounds.allowed(chars)
    panels=[]
    pairs=[]
    for x in xs:
        g=d.groups(len(x),b,desc)
        ev=d.flags(x,g,shifts,valid)
        panels.append(signatures(ev))
        masks=d.masks(x,b,desc,k,phase,step,sign,chars)
        if desc: masks=[(v,u) for u,v in reversed(masks)]
        pairs.append((len(x),masks))
    return panels,pairs

def controls():
    k=t.keys[-1]
    for language,v in power.texts():
        xs=[]
        for n in power.LENGTHS:
            g=d.groups(n,'D',1)
            ix=[i for j,row in enumerate(g) for i in (row[::-1] if j%5 in (0,1,3) else row)]
            for s in range(len(v)-n+1):
                x=[(v[s+i]-t.A.index(k[(3-i)%len(k)]))%83 for i in ix]
                if t.old.legal(x): break
            else: raise ValueError('no legal plant')
            xs.append(x)
        panels,pairs=branch(xs,'D',1,k,3,-1,-1,'L')
        for n in sorted(power.LENGTHS):
            m=sum(y>=n for y in power.LENGTHS)
            assert simultaneous(panels,n)==m and independent(pairs,n,m)

def main():
    before=time.monotonic()
    controls()
    xs=replay.source()
    report={}
    for tag in d.alphabets:
        rows={}
        for k in t.keys:
            best={1:0,2:0,3:0,9:0}
            triples={24:0,40:0}
            branches=0
            for b,desc,phase,step,sign in product('CD',(0,1),range(len(k)),(1,-1),(1,-1)):
                panels,pairs=branch(xs,b,desc,k,phase,step,sign,tag)
                branches+=1
                cache={}
                def score(w):
                    if w not in cache: cache[w]=simultaneous(panels,w)
                    return cache[w]
                lim=sorted([p[0][0] if p else 0 for p in panels],reverse=True)
                for m in best:
                    while best[m]<lim[m-1] and score(best[m]+1)>=m:
                        best[m]+=1
                        assert independent(pairs,best[m],m)
                    if best[m]<lim[m-1]:
                        assert not independent(pairs,best[m]+1,m)
                for w in triples:
                    if lim[2]>=w:
                        called=score(w)>=3
                        assert called==independent(pairs,w,3)
                        triples[w]+=called
            print(tag,k,branches,best,triples,flush=True)
            rows[k]=dict(best=best,triples=triples,branches=branches)
        report[tag]=rows
    report['seconds']=time.monotonic()-before
    (t.out/'shared.json').write_text(json.dumps(report)+'\n')
    print(report['seconds'])

if __name__=='__main__': main()
