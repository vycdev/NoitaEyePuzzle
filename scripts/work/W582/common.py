"""Pure image-set bounds. No decoding or selection of a map."""
from audit import *
from domain import cases,block


def overlap(sets):
    # For each multiplicity, retain only the union of intersections.
    union = [0]*(len(sets)+1)
    union[0] = -1
    for j,u in enumerate(sets):
        for i in range(j+1,0,-1):
            union[i] |= union[i-1]&u
    return next(i for i in range(len(sets),-1,-1) if union[i])


def main():
    start = time.perf_counter()
    palettes = {"FIspace":range(30),"L":[i for i,c in enumerate(A) if c==" " or c.isalpha()],
                "all":range(83)}
    schedules = [(o,m,key) for n,o,m,key in cases() if n==83]
    # Group flags mark membership only, indices are never scored individually.
    flags = {name:sum(1<<j for j,(_,m,_) in enumerate(schedules) if m in masks)
             for name,masks in [("N",[0]),("T",[15]),("G",[0,15]),("X",range(16))]}
    assert [bin(v).count("1") for v in flags.values()]==[24,24,48,384]
    bound = {}
    for pal,alphabet in palettes.items():
        support = [0]*6889
        check = [0]*6889
        for j,(o,m,key) in enumerate(schedules):
            flag = 1<<j
            known = []
            for x,y in itertools.product(alphabet,repeat=2):
                u,v = block(x,y,key,83)
                support[83*u+v] |= flag
                if x==0 and y<9:known.append(83*u+v)
                a,b = x,y
                for l in range(4):
                    r,c = KEYS[ord(o[l])-65]
                    if m>>l&1:r,c=c,r
                    a,b = b,(a+b*b+2*b*r+r*r+c)%83
                check[83*a+b] |= flag
            assert overlap([support[i] for i in known])==9
        assert support==check
        if pal=="all":
            assert set(support)=={flags["X"]}
            continue
        xs = inputs()
        options = [[[support[83*a+b] for a,b in zip(w[s::2],w[s+1::2])]
                    for s in [0,1]] for w in xs]
        # Cache by membership tuple. A second route adds bit columns as packed
        # base-16 integers, no carry between columns at at most nine panels.
        def pack(x):
            z = 0
            while x:
                u = x&-x
                z |= 1<<(4*(u.bit_length()-1))
                x ^= u
            return z
        packed = {v:pack(v) for v in set(support)}
        costs = {}
        for label,flag in flags.items():
            cache = {}
            filt = 15*pack(flag)
            masks = []
            for mask in range(512):
                rows = [t[mask>>j&1] for j,t in enumerate(options)]
                charge = []
                for group in itertools.zip_longest(*rows):
                    vals = tuple(v for v in group if v is not None)
                    if vals not in cache:
                        keep = overlap([v&flag for v in vals])
                        number = sum(packed[v] for v in vals)&filt
                        assert keep==int(max(format(number,'x')),16)
                        cache[vals] = len(vals)-keep
                    charge.append(cache[vals])
                masks.append([sum(charge),sum(v>0 for v in charge)])
            costs[label] = masks
            print(pal,label,masks[0],masks[-1],min(masks),len(cache))
        bound[pal] = costs
    bound["seconds"] = time.perf_counter()-start
    print(bound["seconds"])
    (OUT/"common.json").write_text(json.dumps(bound)+"\n")


if __name__=="__main__":
    main()
