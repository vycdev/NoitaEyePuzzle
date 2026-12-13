"""Necessary inventory and exact unary-set bounds. No seed selection."""
from collections import defaultdict
from collections import Counter
import itertools
import time
from marker import A, MENU, books, circle, data, fifo, save

CLEAN = frozenset(range(30))
WIDE = frozenset(i for i,c in enumerate(A) if c.isalpha() or c in " .,!?:;'-")


def forms(row,d,f):
    # (slot or -1, coefficient, wire value, coefficient of wire translation)
    q = [(i,1,0,0) for i in range(7)]
    result = []
    for t,b in enumerate(row):
        slot,k,c,z = q[int(d[t%4])-1]
        term = (slot,-k,(b-c)%83,1-z)
        result.append(term)
        q = q[1:]+[term if f=='x' else (-1,0,b,1)]
    return result


def direct(row,d,f):
    for t in range(len(row)):
        a = b = 0
        sign = 1
        while t>=0:
            a += sign*row[t]
            b += sign
            t -= 8-int(d[t%4])
            sign *= -1
            if f=='y' and t>=0:
                yield -1,0,(a-row[t])%83,b-1
                break
        else:
            yield t+7,sign,a%83,b


def inventory(seq):
    groups,anchors,seen = defaultdict(set),{},defaultdict(set)
    for i,k,c,z in seq:
        h = i,k,z
        groups[h].add(c)
        seen[h].add((c-anchors.setdefault(h,c))%83)
    assert all(len(group)==len(seen[h]) for h,group in groups.items())
    return max(map(len,groups.values()))


def miss(seq,pal,mod=83):
    # Count hits by inverse translation. Fixed cells have their own tally.
    counts = defaultdict(lambda:[0]*mod)
    fixed = 0
    for i,k,c,_ in seq:
        if not k:
            fixed += int(c in pal)
        else:
            for a in pal:
                counts[i][(k*(a-c))%mod] += 1
    answer = len(seq)-fixed-sum(map(max,counts.values()))
    by_slot = defaultdict(Counter)
    for i,k,c,_ in seq:
        by_slot[i][k,c] += 1
    verify = sum(min(sum(n for (k,c),n in group.items() if (c+k*u)%mod not in pal)
                     for u in range(mod)) for group in by_slot.values())
    assert answer==verify
    return answer


def span(seq,pal,mod=83):
    masks = []
    for i,k,c,_ in seq:
        mask = sum(1<<u for u in range(mod) if (k*u+c)%mod in pal)
        masks.append((i,mask))
    longest = 0
    for j in range(len(seq)):
        slots = [-1]*8
        for t in range(j,len(seq)):
            i,mask = masks[t]
            slots[i] &= mask
            if not slots[i]:
                break
            longest = max(longest,t-j+1)
    last = [[-1]*mod for _ in range(8)]
    low = [-1]*8
    test = 0
    for t,(i,k,c,_) in enumerate(seq):
        for u in range(mod):
            if (k*u+c)%mod not in pal:
                last[i][u] = t
        low[i] = min(last[i])
        test = max(test,t-max(low))
    assert longest==test
    return longest


def tests():
    for t in range(13):
        assert span([(-1,0,b,0) for b in [0]*t+[31]+[2]*t],CLEAN)==t
    for i in range(40):
        seq = [(t%3,(-1)**t,(i*7+t*t+3*t*i)%5,0) for t in range(12)]
        seq.insert(i%11,(-1,0,i%5,0))
        pal = set(range(1+i%4))
        costs,best = [],0
        for seed in itertools.product(range(5),repeat=3):
            mask = ''.join('+' if (k*seed[p]+c)%5 in pal else '-' for p,k,c,_ in seq)
            costs.append(mask.count('-'))
            best = max(best,max(map(len,mask.split('-'))))
        assert min(costs)==miss(seq,pal,5) and best==span(seq,pal,5)
    for _,texts in books():
        for m in MENU[:48]:
            src = list(map(A.index,texts[0][:135]))
            wire = circle(m,src,True)[0]
            seq = forms(wire,m[2],m[1])
            assert inventory(seq)<=len(set(src)) and not miss(seq,CLEAN)
            assert span(seq,CLEAN)==135


def main():
    start = time.perf_counter()
    tests()
    w = data()[2]
    inv = []
    for m in MENU:
        p = [fifo(m,b) for b in w]
        inv.append([len(set(itertools.chain(*p))),*[len(set(b)) for b in p]])
    save('literal_inventory.json',inv)
    print('literal min joint and single',min(r[0] for r in inv),min(min(r[1:]) for r in inv))
    rows = []
    for _,f,d in MENU[:48]:
        seqs = [forms(b,d,f) for b in w]
        assert seqs==[list(direct(b,d,f)) for b in w]
        joint = sum(seqs,[])
        entry = [f,d,[inventory(joint),*map(inventory,seqs)]]
        for pal in (CLEAN,WIDE):
            entry.append([miss(joint,pal),[miss(seq,pal) for seq in seqs],
                          [span(seq,pal) for seq in seqs]])
        rows.append(entry)
    save('inventory.json',rows)
    for f in 'yx':
        g = [r for r in rows if r[0]==f]
        print(f,'printed',g[0])
        print('min lower shared, single, hardest single',
              min(r[2][0] for r in g),min(min(r[2][1:]) for r in g),min(max(r[2][1:]) for r in g))
        for i in (3,4):
            print(i,'min miss shared, separate, longest',min(r[i][0] for r in g),
                  min(sum(r[i][1]) for r in g),max(max(r[i][2]) for r in g))
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
