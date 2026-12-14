"""Independent sequential count, with no inclusion-exclusion."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools
import json
import time
from screen657 import OUT, Test


@lru_cache(None)
def finish(a,b,c,prev,right,was_right):
    # right is a distinguished rank excluded from a,b,c
    if a+2*b+3*c+right==0:
        return int(not was_right)
    n = 0
    if a:
        n += (a-(prev==1))*finish(a-1,b,c,0,right,False)
    if b:
        n += (b-(prev==2))*finish(a+1,b-1,c,1,right,False)
    if c:
        n += (c-(prev==3))*finish(a,b+1,c-1,2,right,False)
    if right and not was_right:
        n += finish(a,b,c,0,right-1,True)
    return n


def deal(pool, widths, seams):
    # Unplayed counts by original frequency, then seen ranks with 1 or 2
    # copies left. Track only necessary special ranks individually.
    left = seams[0][0]
    special = sorted((set(itertools.chain(*seams[1:])) | {seams[0][1]}) & pool.keys())
    ordinary = [v for v in pool if v not in special]
    f = Counter(pool[v] for v in ordinary)
    initial = tuple(pool[v] for v in special)
    state = (f[1],f[2],f[3],0,0)+initial
    block = special.index(left)+5 if left in special else pool[left]-1
    layer = {(state,block):1}
    peaks = []
    for pos in range(widths[0]):
        nxt = defaultdict(int)
        for (s,prev),n in layer.items():
            for j,m in enumerate(s):
                choices = m if j<5 else int(m>0)
                choices -= (j==prev)
                if choices<=0:
                    continue
                t = list(s)
                t[j] -= 1
                u = -1
                if j>=5:
                    if pos==widths[0]-1 and special[j-5]==seams[0][1]:
                        continue
                    u = j if t[j] else -1
                elif j in (1,2,4):
                    u = 4 if j==2 else 3
                    t[u] += 1
                nxt[tuple(t),u] += n*choices
        layer = nxt
        peaks.append(len(layer))
    # Compress after first span. For ordinary ranks use six bins:
    # remaining 1..3 copies, partitioned by whether seen on the first leg.
    mid = defaultdict(int)
    for (s,_),n in layer.items():
        seen = tuple(x<y for x,y in zip(s[5:],initial))
        size = len(ordinary)-sum(s[:3])+sum(seen)
        mid[size,seen,s[:5]+(0,)+s[5:]] += n
    for span in range(1,len(widths)-1):
        l,r = seams[span]
        start = special.index(l)+6 if l in special else -1
        layer = {(k,start):n for k,n in mid.items()}
        for pos in range(widths[span]):
            nxt = defaultdict(int)
            for ((size,seen,s),prev),n in layer.items():
                for j,m in enumerate(s):
                    if m==0:
                        continue
                    t = list(s)
                    t[j] -= 1
                    if j>=6:
                        if prev==j or (pos==widths[span]-1 and special[j-6]==r):
                            continue
                        u,choices = j,1
                    else:
                        choices = m-(prev==j)
                        if not choices:
                            continue
                        u = -1
                        if j%3:
                            u = j-1
                            t[u] += 1
                    nxt[(size,seen,tuple(t)),u] += n*choices
            layer = nxt
        mid = defaultdict(int)
        for (k,_),n in layer.items():
            mid[k] += n
    out = Counter()
    l,r = seams[-1]
    for (a,seen,s),n in mid.items():
        h = sum(s[3:6])+sum(y and m>0 for y,m in zip(seen,s[6:]))
        b = sum(s[:6])+sum(m>0 for m in s[6:])
        freq = [x+y for x,y in zip(s[:3],s[3:6])]
        rest = dict(zip(special,s[6:]))
        for v,m in rest.items():
            if m and v!=r:
                freq[m-1] += 1
        assert sum((i+1)*v for i,v in enumerate(freq))+rest.get(r,0)==widths[-1]
        z = finish(*freq,rest.get(l,0),rest.get(r,0),False)
        if z:
            out[h,a,b] += n*z
    return out, max(peaks)


def brute(x,widths,seams):
    hist = Counter()
    for perm in set(itertools.permutations(x)):
        pos,sets = 0,[]
        for w,(l,r) in zip(widths,seams):
            part = perm[pos:pos+w]
            if l==part[0] or r==part[-1] or any(a==b for a,b in zip(part,part[1:])):
                break
            sets.append(set(part))
            pos += w
        else:
            hist[len(sets[0]&sets[-1]),len(sets[0]),len(sets[-1])] += 1
    return hist


if __name__=='__main__':
    tic = time.monotonic()
    report = json.loads((OUT/'exact.json').read_text())
    out = {}
    for pool in ['0011223344','0011223456']:
        h,_ = deal(Counter(map(int,pool)),[5,5],[(0,1),(1,2)])
        tally = Counter()
        for (v,a,b),n in h.items():
            tally[str(v*v)] += n
        assert tally==next(c['hist'] for c in json.loads((OUT/'screen.json').read_text())['tiny']
                           if c['pool']==pool)
    tiny = []
    for w in ['00011223','00112233','01234567']:
        x = tuple(map(int,w))
        for seams in [[(0,1),(1,2),(2,0)],[(1,7),(4,1),(0,None)],[(2,3),(4,5),(6,7)]]:
            widths = [3,2,3]
            h = brute(x,widths,seams)
            assert h==deal(Counter(x),widths,seams)[0]
            tiny.append(sum(h.values()))
    out['tiny_three'] = tiny
    test = Test()
    for p in test.active:
        x = test.body[p]
        runs = test.runs[p]
        pool = Counter(v for a,b in runs for v in x[a:b])
        seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
        h,peak = deal(pool,[b-a for a,b in runs],seams)
        assert sorted([*k,n] for k,n in h.items())==report[p]['joint']
        out[p] = dict(peak=peak,bins=len(h),legal=sum(h.values()))
        print(p,peak,len(h),time.monotonic()-tic,flush=True)
    out['seconds'] = time.monotonic()-tic
    (OUT/'audit.json').write_text(json.dumps(out,indent=1)+'\n')
