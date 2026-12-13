import itertools
import json
import time
from marker import A, MENU, OUT, TMP, books, data, fifo, save
from inventory import CLEAN,WIDE
import subprocess
from functools import lru_cache


def job(m,pal,b,mod=83):
    return ' '.join(map(str,[len(b),mod,len(pal),m[1],m[2],*[ord(c)%mod for c in m[0]],*b,*sorted(pal)]))


def solve(jobs):
    raw = subprocess.check_output([str(TMP/'edits')],input='\n'.join(jobs)+'\n',text=True)
    records = [list(map(int,r.split())) for r in raw.splitlines()]
    assert len(records)==len(jobs)
    return records


def oracle(m,b):
    # Z/2, alphabet {0}. Enumerate all startup states at a free boundary.
    seed = tuple(ord(c)%2 for c in m[0])
    @lru_cache(None)
    def intact(i,h,known):
        best = 0
        for seq in ([seed] if known else itertools.product(range(2),repeat=7)):
            q = list(seq)
            j = i
            while j<len(b):
                key = q[int(m[2][(h+j-i)%4])-1]
                if key!=b[j]:
                    break
                q.pop(0)
                q.append(0 if m[1]=='x' else key)
                j += 1
            best = max(best,j-i)
        return best
    @lru_cache(None)
    def fit(i,h,remaining,known):
        if i+intact(i,h,known)==len(b):
            return True
        if not remaining:
            return False
        return any(fit(i+l+di,(h+l+dh)%4,remaining-1,False)
                   for l in range(1+intact(i,h,known)) for di,dh in [(0,1),(1,0),(1,1)])
    cost = next(k for k in range(len(b)+1) if fit(0,0,k,True))
    longest = max(l+dh+intact(i+l+di,(h+l+dh)%4,False) for i in range(len(b))
                  for h in range(4) for l in range(intact(i,h,False)+1)
                  for di,dh in [(0,1),(1,0),(1,1)] if i+l+di<=len(b))
    return [cost,longest]


def main():
    start = time.perf_counter()
    jobs,expected = [],[]
    for i,m in enumerate(MENU[:48]):
        b = [(t*t//3+i*t+t//2)%2 for t in range(11)]
        jobs.append(job(m,{0},b,2))
        expected.append(oracle(m,b))
    assert solve(jobs)==expected
    for _,texts in books():
        plants = [fifo(m,list(map(A.index,texts[i%50][:135])),True) for i,m in enumerate(MENU)]
        assert solve([job(m,CLEAN,b) for m,b in zip(MENU,plants)])==[[0,136]]*96
    packet = data()[2]
    for name,pal in [('clean',CLEAN),('wide',WIDE)]:
        results = solve([job(m,pal,b) for m in MENU for b in packet])
        rows = [results[i:i+9] for i in range(0,len(results),9)]
        repairs = json.loads((OUT/('repair_'+name+'.json')).read_text())
        assert all(a[0]<=b[0] for x,y in zip(rows,repairs) for a,b in zip(x,y))
        save('edits_'+name+'.json',rows)
        for f in 'yx':
            g = [r for m,r in zip(MENU,rows) if m[1]==f]
            print(name,f,min(sum(a for a,b in r) for r in g),min(a for r in g for a,b in r),
                  max(b for r in g for a,b in r),time.perf_counter()-start,flush=True)


if __name__=='__main__':
    main()
