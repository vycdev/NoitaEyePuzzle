"""Simultaneous membership tests with one bit per signed phrase phase."""
import itertools
import json
import time
from test import ABC,A,B,MENU,OUT,walk,scatter,verse
from bounds import SETS
from replay import inputs,inverse

KEYS = [tuple(sign*ABC.index(w[(p+direction*t)%len(w)]) for t in range(len(w)))
        for w in [A,B] for sign in [1,-1] for direction in [1,-1] for p in range(len(w))]
assert len(KEYS)==168
ALL = (1<<168)-1

def masks(n):
    ok = [{k:((x-k)%83 in SETS[54]) for k in range(-28,29)} for x in range(83)]
    return [[sum(1<<j for j,k in enumerate(KEYS) if ok[x][k[t%len(k)]])
             for x in range(83)] for t in range(n)]

def high(bits):
    # Max of bit-sliced nonnegative counters, eliminating lower choices by high bit first.
    alive = ALL
    result = 0
    for b in reversed(bits):
        result *= 2
        if alive & b:
            result += 1
            alive &= b
    return result

def scan(seq,table):
    count = [0]*len(seq).bit_length()
    flags = []
    for x,r in zip(seq,table):
        carry = r[x]
        flags.append(carry)
        i = 0
        while carry:
            prev = count[i]
            count[i] ^= carry
            carry &= prev
            i += 1
    best = 0
    for start in range(len(seq)):
        if start+best>=len(seq):
            break
        alive = ALL
        j = start
        while j<len(seq) and alive & flags[j]:
            alive &= flags[j]
            j += 1
        best = max(best,j-start)
    return len(seq)-high(count),best

def scalar(seq):
    low,longest = len(seq),0
    for k in KEYS:
        loss = run = 0
        for x,y in zip(seq,itertools.cycle(k)):
            if (x-y)%83 in SETS[54]:
                run += 1
                longest = max(longest,run)
            else:
                run = 0
                loss += 1
        low = min(low,loss)
    return low,longest

def panel(row,table,tiny=False):
    n = len(row)
    data = {}
    for d in range(n):
        order = walk(n,d)
        inv = inverse(n,d)
        assert [inv[x] for x in order]==list(range(n))
        for b in range(n):
            ort = [(i+b)%n for i in order]
            rev = inv[-b:]+inv[:-b]
            if tiny:
                assert rev==[ort.index(t) for t in range(n)]
            for direction,route in enumerate((ort,rev)):
                seq = [row[i] for i in route]
                a,h = scan(seq,table)
                if tiny or (b==0 and d in (20,22,n-20,n-22)):
                    assert (a,h)==scalar(seq)
                labels = ['inverse' if direction else 'forward']
                if not direction and b==0 and d in (20,22,n-20,n-22):
                    labels.append(str(d if d<=22 else d-n))
                for label in labels:
                    prev = data.get(label,(n,0))
                    data[label] = (min(a,prev[0]),max(h,prev[1]))
    return data

def main():
    start = time.perf_counter()
    rows,_ = inputs()
    table = masks(max(map(len,rows)))
    for n in range(2,10):
        panel([(j*31+n*17)%83 for j in range(n)],table,True)
    for lang in ['EN','FI']:
        s = verse(lang)
        for args in MENU.values():
            j = 0
            for row in rows:
                n = len(row)
                enc = scatter(s[j:j+n],*args)
                j += n
                assert scan([enc[i] for i in walk(n,args[0])],table)==(0,n)
    out = []
    for r in rows:
        result = panel(r,table)
        out.append(result)
        print(len(r),result,flush=True)
    stats = dict(scores=out,cells=sum(336*len(r)**2 for r in rows),seconds=time.perf_counter()-start)
    (OUT/'routes.json').write_text(json.dumps(stats,indent=1)+'\n')
    print(stats['seconds'])

if __name__=='__main__':
    main()
