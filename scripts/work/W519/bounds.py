"""Order-free support test. Only histograms enter the Eye calculation."""
from collections import Counter
import itertools as it
import json
from time import perf_counter

from trial import OUT, CLOCK, read, book, SIZES, encode


def hall(row, shifts, width, offset=0, mod=83):
    # All pairs of intervals touch, in an unwrapped lift. Subsets of shifts
    # reduce to inclusive intervals of shift values, then fold around mod.
    keys = sorted(set(shifts))
    assert len(shifts)==len(row) and keys[-1]-keys[0]<=width<=mod
    counts = Counter(shifts)
    values = Counter(row)
    pref = list(it.accumulate((values[i%mod] for i in range(2*mod)),initial=0))
    worst = (0,None,None)
    for i,a in enumerate(keys):
        demand = 0
        left = (offset+a)%mod
        for b in keys[i:]:
            demand += counts[b]
            room = pref[left+min(mod,b-a+width)]-pref[left]
            if demand-room>worst[0]:
                worst = demand-room,a,b
    return worst


def matching(row, shifts, width, offset=0, mod=83):
    # Cardinality only, using individual repeated vertices.
    adj = {v:[i for i,y in enumerate(row) if (y-v-offset)%mod<width] for v in set(shifts)}
    owners = [None]*len(row)
    def augment(v,seen):
        for i in adj[v]:
            if owners[i] is None:
                owners[i] = v
                return True
        for i in adj[v]:
            if i not in seen:
                seen.add(i)
                if augment(owners[i],seen):
                    owners[i] = v
                    return True
        return False
    return sum(not augment(s,set()) for s in shifts)


def clock(n,sign,rot):
    return [sign*(ord(CLOCK[(i+rot)%len(CLOCK)])-65) for i in range(n)]


def check():
    checked = 0
    for row in it.combinations_with_replacement(range(5),4):
        for shifts in it.combinations_with_replacement(range(3),4):
            for width in range(2,6):
                for off in [0,4]:
                    a = hall(row,shifts,width,off,5)[0]
                    b = matching(row,shifts,width,off,5)
                    c = min(sum((x-y-off)%5>=width for x,y in zip(row,p)) for p in it.permutations(shifts))
                    assert a==b==c
                    checked += 1
    for lang in ['EN','FI']:
        s = book(lang)
        for n in SIZES:
            p,s = s[:n],s[n:]
            row = encode(p,'LZBD')
            h = clock(n,1,0)
            assert hall(row,h,30)[0]==matching(row,h,30)==0
            row[:7] = [82]*7
            assert hall(row,h,30)[0]==matching(row,h,30)==7
    return checked


def width(rows,signs,rotations,origins):
    # For each common offset/sign permit each panel its own rotation.
    # Return only extrema of deficiency. Certify the boundary independently.
    def scan(w,verify=False):
        best = sum(map(len,rows))
        for sign,origin in it.product(signs,origins):
            total = 0
            for row in rows:
                loss = len(row)
                for r in rotations:
                    shifts = clock(len(row),sign,r)
                    d = hall(row,shifts,w,origin)[0]
                    if verify:
                        # Independent rejection by missing support where possible.
                        if not any(all((v-origin-s)%83>=w for s in set(shifts)) for v in set(row)):
                            assert d==matching(row,shifts,w,origin)
                        else:
                            assert d>0
                    loss = min(loss,d)
                    if loss==0:
                        break
                total += loss
                if total>=best or (verify and total):
                    break
            best = min(total,best)
            if not best:
                return 0
        return best
    low,high = 24,83
    assert scan(low)>0
    while low+1<high:
        mid = (low+high)//2
        if scan(mid)>0:
            low = mid
        else:
            high = mid
    assert scan(low,True)>0 and scan(high,True)==0
    return dict(width=high,loss_one_short=scan(low),loss30=scan(30))


def main():
    start = perf_counter()
    out = dict(tiny=check())
    rows = [sorted(x) for x in read()[2]]
    fixed,free,miss = [],[],[]
    for row in rows:
        n = len(row)
        f = clock(n,1,0)
        miss.append(sum(y>53 for y in row))
        fixed.append(hall(row,f,30))
        assert fixed[-1][0]>=miss[-1]
        opts = []
        for sign,r in it.product([1,-1],range(30)):
            shifts = clock(n,sign,r)
            assert sorted(shifts)==sorted(clock(n,sign,r)[::-1])
            d = hall(row,shifts,30)[0]
            assert d==matching(row,shifts,30)
            opts.append(d)
        free.append(min(opts))
    out.update(fixed=fixed,independent_sign_phase=free,unreachable=miss)
    print(out,flush=True)
    for label,signs,rot,origins in [
            ('literal',[1],[0],[0]),('free_origin',[1],[0],range(83)),
            ('free_origin_sign_phase',[1,-1],range(30),range(83))]:
        out[label] = width(rows,signs,rot,origins)
        print(label,out[label],flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
