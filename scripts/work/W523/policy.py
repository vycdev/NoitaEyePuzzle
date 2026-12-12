"""One fixed sufficient test for nonemptiness of the relaxation."""
from horizon import PAL
from trial import OUT, inputs, json, time, direct
from capacity import ARMS, step
from required import maps

def sparse(seq,a,t):
    moves,_ = maps(a,83)
    tracked = {}
    for j,x in enumerate(seq):
        move = moves[(j+t)%4]
        pos = {k:move[p] for k,p in tracked.items()}
        allowed = PAL-{move[0]} if j else PAL
        if x in pos:
            p = pos.pop(x)
            if p not in allowed: return j
        else:
            free = allowed-set(pos.values())
            if not free: return j
            p = min(free)
        tracked = {k:q+(q<p) for k,q in pos.items()}
        if x in seq[j+1:]: tracked[x] = 0
    return len(seq)

def full(seq,a,t):
    slots = [None]*83
    for j,x in enumerate(seq):
        d = step(slots,a,j+t)
        block = step(list(range(83)),a,j+t).index(0) if j else -1
        item = x if x in d else None
        for p,v in enumerate(d):
            if p in PAL and v==item and p!=block:
                d.pop(p)
                d.insert(0,x if x in seq[j+1:] else None)
                slots = d
                break
        else: return j
    return len(seq)

def run():
    t0 = time.perf_counter()
    _,_,payload = inputs()
    out = []
    total = 0
    for a in ARMS:
        if not a[2]: continue
        fails = []
        for L in (24,36,48):
            for j,row in enumerate(payload):
                for i in sorted(set(range(0,len(row)-L+1,L))|{len(row)-L}):
                    x = row[i:i+L]
                    r = sparse(x,a,i)
                    assert r==full(x,a,i)
                    total += 1
                    if r<L: fails.append([L,j,i,r])
        out.append(dict(arm=a,fails=fails))
    data = dict(total=total,rows=out,seconds=time.perf_counter()-t0)
    (OUT/'policy.json').write_text(json.dumps(data)+'\n')
    print(total,sum(len(x['fails']) for x in out),sum(not x['fails'] for x in out),data['seconds'])

if __name__=='__main__': run()
