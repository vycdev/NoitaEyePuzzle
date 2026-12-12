"""Check whether short windows can force nonletters under feedback."""
import time, json
from trial import OUT, inputs, ABC, MENU, direct
from capacity import ARMS, step
from required import maps, verify

LOW = set(range(30))
PAL = LOW|set(range(68,83))

def horizon(a,limit,restricted):
    moves,_ = maps(a,83)
    for gap in range(1,limit):
        for phase in range(4):
            pos = {0}
            reverse = set(range(83))-PAL
            # Independently pull forbidden slots back with list operations.
            for j in reversed(range(gap)):
                if j<gap-1:
                    if restricted:
                        # Relax any intervening read to either kind (return or first).
                        choices = PAL
                    else: choices = range(83)
                    reverse = {x for x in range(83) if any(x!=p and x+(p>x) in reverse for p in choices)}
                d = step(list(range(83)),a,phase+j)
                reverse = {d[x] for x in reverse}
            for j in range(gap):
                pos = {moves[(phase+j)%4][p] for p in pos}
                if j<gap-1: pos = {q for p in pos for q in (p,p+1) if 0<q<83}
            # 0 and 82 belong to PAL so both sides are possible at every interior position.
            assert (0 in reverse)==bool(pos-PAL)
            if pos-PAL: return gap
    return limit

class Cap(Exception): pass

def monitor(row,a,phase,end):
    moves,_ = maps(a,83)
    names = []
    states = {()}
    peak = 1
    for j,x in enumerate(row):
        move = moves[(j+phase)%4]
        forbidden = move[0] if j else -1
        hit = names.index(x) if x in names else -1
        keep = [k for k,y in enumerate(names) if y!=x]
        tail = (0,) if x in row[j+1:] else ()
        nxt = set()
        for state in states:
            pos = tuple(move[p] for p in state)
            if hit>=0:
                p = pos[hit]
                if p in PAL and p!=forbidden:
                    nxt.add(tuple(pos[k]+(pos[k]<p) for k in keep)+tail)
            else:
                lo = -1
                for hi in sorted(pos)+[83]:
                    if any(i in PAL and i!=forbidden for i in range(lo+1,hi)):
                        nxt.add(tuple(q+(q<hi) for q in pos)+tail)
                    lo = hi
            if len(nxt)>10000 or time.perf_counter()>end: raise Cap
        states = nxt
        peak = max(peak,len(nxt))
        names = [names[k] for k in keep]+([x] if tail else [])
        if not states: return False,peak
    return True,peak

def scan(a,rows):
    start = time.perf_counter()
    peak = done = 0
    try:
        for L in (24,36,48):
            for j,row in enumerate(rows):
                for i in sorted(set(range(0,len(row)-L+1,L))|{len(row)-L}):
                    ok,p = monitor(row[i:i+L],a,i,start+5)
                    done += 1
                    peak = max(peak,p)
                    if not ok:
                        assert not verify(row[i:i+L],a,i,83,PAL)
                        return ['reject',done,peak,L,j,i]
    except Cap:
        return ['cap',done,peak,L,j,i]
    return ['survives',done,peak]

def run():
    t0 = time.perf_counter()
    _,_,payload = inputs()
    out = []
    for a in ARMS:
        if not a[2]: continue
        h = horizon(a,45,False)
        low = horizon(a,30,True)
        assert low==min(30,h)
        # Supplied, synthetic palette check. Slice clocks at their true phase.
        plant = direct([i%30 for i in range(48)],a,True)
        for t in range(4):
            row = plant[t:t+24]
            # Split at a double, since each monitored input must be legal.
            left = 0
            for i in range(1,len(row)+1):
                if i==len(row) or row[i-1]==row[i]:
                    assert monitor(row[left:i],a,t+left,float('inf'))[0]
                    left = i
        res = ['covered'] if low>=max(map(len,payload)) else scan(a,payload)
        out.append(dict(arm=a,h=h,low=low,scan=res))
        if a in MENU: print(a,h,low,res,flush=True)
    from collections import Counter
    print(Counter(r['h'] for r in out),Counter(r['scan'][0] for r in out))
    data = dict(rows=out,seconds=time.perf_counter()-t0)
    (OUT/'horizon.json').write_text(json.dumps(data)+'\n')
    print(data['seconds'])

if __name__=='__main__': run()
