"""Simultaneous rank-omission witnesses, no assignment."""
from trial import ABC, OUT, inputs, json, time, direct, OPS
from capacity import ARMS, step, frames, traced, product
from functools import lru_cache

@lru_cache(None)
def palettes(n):
    return [set(range(n))-{p} for p in range(n)]+(
        [set(range(68)),set(range(30))|set(range(68,83))] if n==83 else [{0,1},{0,3}])

@lru_cache(None)
def maps(a,n):
    moves = []
    for t in range(4):
        d = step(list(range(n)),a,t)
        moves.append([d.index(i) for i in range(n)])
    permits = [sum(1<<j for j,s in enumerate(palettes(n)) if i in s) for i in range(n)]
    return moves,permits

def scan(seq,a,phase,n):
    moves,permits = maps(a,n)
    full = (1<<(n+2))-1
    states = {():full}
    names = []
    for j,x in enumerate(seq):
        move = moves[(j+phase)%4]
        forbidden = move[0] if j else -1
        hit = names.index(x) if x in names else -1
        active = [k for k,y in enumerate(names) if y!=x]
        retain = x in seq[j+1:]
        nxt = {}
        for state,mask in states.items():
            pos = tuple(move[p] for p in state)
            # Union the permits for every producing read into its successor.
            if hit>=0:
                p = pos[hit]
                if p==forbidden: continue
                dest = tuple(pos[k]+(pos[k]<p) for k in active)+((0,) if retain else ())
                nxt[dest] = nxt.get(dest,0)|(mask&permits[p])
            else:
                lo = -1
                for hi in sorted(pos)+[n]:
                    allowed = 0
                    for p in range(lo+1,hi):
                        if p!=forbidden: allowed |= permits[p]
                        if allowed==full: break
                    if allowed&mask:
                        dest = tuple(q+(q<hi) for q in pos)+((0,) if retain else ())
                        nxt[dest] = nxt.get(dest,0)|(allowed&mask)
                    lo = hi
        states = {s:m for s,m in nxt.items() if m}
        names = [names[k] for k in active]+([x] if retain else [])
    return full^states.get((),0)

def verify(row,a,t0,n,pal):
    w,b,_ = a
    states = {(-1,)*n}
    for t,x in enumerate(row):
        nxt = set()
        for state in states:
            d = list(state)
            sentinel = 0
            for op in (w if b else w[(t+t0)%4]):
                if op=='W':
                    d.append(d.pop(0))
                    sentinel = (sentinel-1)%n
                if op=='A':
                    d[0],d[1] = d[1],d[0]
                    if sentinel<2: sentinel ^= 1
                if op=='S':
                    d.insert(0,d.pop())
                    sentinel = (sentinel+1)%n
                if op=='D':
                    d.reverse()
                    sentinel = n-1-sentinel
            y = x if x in d else -1
            for p in pal:
                if d[p]==y and (not t or p!=sentinel):
                    nxt.add((x if x in row[t+1:] else -1,*d[:p],*d[p+1:]))
        states = nxt
    return bool(states)

def control(a):
    count = 0
    for row in product(range(4),repeat=4):
        if any(x==y for x,y in zip(row,row[1:])): continue
        bad = scan(row,a,0,4)
        for k,pal in enumerate(palettes(4)):
            assert verify(row,a,0,4,pal)==(not (bad>>k)&1)
            count += 1
    moves,_ = maps(a,83)
    for k,pal in enumerate(palettes(83)):
        ranks = []
        for j in range(15):
            ranks.append(next((i+7*j)%83 for i in range(83)
                              if (i+7*j)%83 in pal and (i+7*j)%83!=moves[j%4][0]))
        row = direct(ranks,a,True)
        assert all(x!=y for x,y in zip(row,row[1:]))
        for i in range(4):
            assert not (scan(row[i:i+12],a,i,83)>>k)&1
            count += 1
    return count

def feedback(rows,a):
    witnesses = [[] for _ in palettes(83)]
    for j,row in enumerate(rows):
        ends = [0]*85
        for i in range(len(row)-11):
            window = row[i:i+12]
            bad = scan(window,a,i,83)
            while bad:
                bit = bad & -bad
                k = bit.bit_length()-1
                bad -= bit
                if i>=ends[k]:
                    assert not verify(window,a,i,83,palettes(83)[k])
                    witnesses[k].append([j,i])
                    ends[k] = i+12
    return witnesses

def static(rows,a):
    path = frames(83,a,max(map(len,rows)))
    assert path==traced(83,a,len(path))
    witnesses = []
    for omit in range(83):
        blocked = [0]*83
        for row in rows:
            for t,x in enumerate(row):
                blocked[x] |= 1<<path[t][omit]
        witness = []
        for transpose in (False,True):
            if transpose:
                blocked = [sum(1<<i for i,d in enumerate(blocked) if (d>>k)&1) for k in range(83)]
            for i,b in enumerate(blocked):
                free = 83-bin(b).count('1')
                if sum(d&b==b for d in blocked)>free:
                    witness = [transpose,i]
                    break
            if witness: break
        witnesses.append(witness)
    return witnesses

def run():
    t0 = time.perf_counter()
    _,_,payload = inputs()
    count = 0
    out = []
    for a in ARMS:
        if a[2]:
            count += control(a)
            cert = feedback(payload,a)
        else:
            cert = static(payload,a)
        req = [i for i,x in enumerate(cert[:83]) if x]
        out.append(dict(arm=a,required=req,cert=cert))
    for move in (True,False):
        vals = [len(r['required']) for r in out if r['arm'][2]==move]
        print(move,min(vals),max(vals))
    for k in (83,84):
        vals = [r['cert'][k] for r in out if r['arm'][2]]
        print(k,sum(bool(x) for x in vals),sum(any(j>=3 for j,i in x) for x in vals),
              min(map(len,vals)),max(map(len,vals)))
    data = dict(tiny_and_synthetic=count,seconds=time.perf_counter()-t0,rows=out)
    (OUT/'required.json').write_text(json.dumps(data)+'\n')
    print(count,data['seconds'])

if __name__=='__main__': run()
