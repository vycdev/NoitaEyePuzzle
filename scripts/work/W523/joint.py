"""Finite projected automaton for WADS. No initial deck variables."""
from trial import OUT, inputs, json, time, direct, legal, verse, ABC
from capacity import step, permutations, product
A = ('WADS',True,True)
class Limit(Exception): pass

def monitor(row,pal,n=83,deadline=float('inf')):
    # Original slots 2,0,n-1,...,3,1 in that order.
    loc = [1,n-1,0]+[n+1-i for i in range(3,n)]
    assert [loc.index(i) for i in range(n)]==step(list(range(n)),A,0)
    names = []
    states = {()}
    sizes = [1]
    for t,v in enumerate(row):
        remaining = row[t+1:]
        hit = names.index(v) if v in names else -1
        keep = [i for i,x in enumerate(names) if x!=v]
        retain = v in remaining
        choices = set(pal)
        if t: choices.discard(1)
        new = set()
        for state in states:
            pos = tuple(loc[i] for i in state)
            if hit>=0:
                reads = [pos[hit]] if pos[hit] in choices else []
            else:
                # Only one representative per gap in the monitored positions matters.
                reads = []
                lo = -1
                for hi in sorted(pos)+[n]:
                    x = next((p for p in pal if lo<p<hi and (t==0 or p!=1)),None)
                    if x is not None: reads.append(x)
                    lo = hi
            for p in reads:
                s = tuple(pos[i]+(pos[i]<p) for i in keep)
                new.add(s+(0,) if retain else s)
            if len(new)>20000 or time.perf_counter()>deadline: raise Limit
        names = [names[i] for i in keep]+([v] if retain else [])
        sizes.append(len(new))
        if not new: break
        states = new
    return sizes

def wildcard(row,pal,n=83):
    # All untracked slots contain -1. Explicit operations and no gap reduction.
    states = {(-1,)*n}
    sizes = [1]
    for t,v in enumerate(row):
        new = set()
        for state in states:
            d = list(state)
            d.append(d.pop(0))
            d[0],d[1] = d[1],d[0]
            d.reverse()
            d.insert(0,d.pop())
            item = v if v in d else -1
            for p in pal:
                if (t and p==1) or d[p]!=item: continue
                new.add((v if v in row[t+1:] else -1,*d[:p],*d[p+1:]))
        sizes.append(len(new))
        if not new: break
        states = new
    return sizes

def control():
    count = 0
    for start in permutations(range(4)):
        for ranks in product((0,2,3),repeat=5):
            row = []
            d = list(start)
            for p in ranks:
                d = step(d,A,0)
                row.append(d[p])
                d.insert(0,d.pop(p))
            s = monitor(row,(0,2,3),4)
            assert legal(row) and s[-1] and s==wildcard(row,(0,2,3),4)
            count += 1
    for book,start in [('english_pg5186','In primeval times'),('finnish_pg7000','Mieleni minun')]:
        p = [ABC.index(c) for c in verse(book,start) if c!='B']
        c = direct(p,A,True)
        assert legal(c)
        for i in range(len(c)-11):
            x = c[i:i+12]
            s = monitor(x,tuple(range(30)))
            assert s[-1] and s==wildcard(x,tuple(range(30)))
            count += 1
    return count

def search(rows,pal):
    start = time.perf_counter()
    total = peak = 0
    try:
        for length in (12,20,32,48,64,None):
            for j,row in enumerate(rows):
                L = length or len(row)
                for i in range(len(row)-L+1):
                    seq = row[i:i+L]
                    sizes = monitor(seq,pal,deadline=start+120)
                    total += 1
                    peak = max(peak,max(sizes))
                    if sizes[-1]: continue
                    # A failed layer can depend on labels retained for later returns. Keep the full window until checked trims.
                    while not monitor(seq[1:],pal)[-1]:
                        seq = seq[1:]
                        i += 1
                    while not monitor(seq[:-1],pal)[-1]: seq.pop()
                    for l in range(len(seq)):
                        for r in range(l+1,len(seq)+1):
                            v = monitor(seq[l:r],pal)
                            assert v==wildcard(seq[l:r],pal)
                            assert bool(v[-1])==(l!=0 or r!=len(seq))
                    return dict(panel=j,offset=i,seq=seq,sizes=monitor(seq,pal),total=total,
                                peak=peak,seconds=time.perf_counter()-start)
    except Limit:
        return dict(status='UNKNOWN',total=total,peak=peak,seconds=time.perf_counter()-start)
    return dict(status='survives',total=total,peak=peak,seconds=time.perf_counter()-start)

def run():
    t0 = time.perf_counter()
    count = control()
    _,_,payload = inputs()
    pal = json.loads((OUT/'windows.json').read_text())['palette']
    out = []
    for chars in (pal,ABC[:68]):
        out.append(search(payload,tuple(map(ABC.index,chars))))
        print(out[-1],flush=True)
    data = dict(controls=count,rows=out,seconds=time.perf_counter()-t0)
    (OUT/'joint.json').write_text(json.dumps(data)+'\n')
    print(count,data['seconds'])

if __name__=='__main__': run()
