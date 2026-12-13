import itertools
import time
import sys
from marker import A, LENGTHS, TMP, books, data, save


def tiny():
    # Small analogue, length two queue, modulus five, source 0,1.
    for y in itertools.product(range(5),repeat=6):
        domains = [{0,1},{0,1}]
        exact = set(itertools.product(range(2),repeat=2))
        for t in range(2,len(y)):
            children = set()
            for u in exact:
                for h in (*u,*y[t-2:t]):
                    x = (y[t]-h)%5
                    if x<2:
                        children.add((u[1],x))
            exact = children
            allowed = {x for x in range(2) if (y[t]-x)%5 in
                       domains[-1]|domains[-2]|set(y[t-2:t])}
            assert {b for a,b in exact}<=allowed
            domains.append(allowed)


def request(w,positive):
    return ' '.join(map(str,[len(w),positive,*itertools.chain.from_iterable([len(b),*b] for b in w)]))


def main():
    start = time.perf_counter()
    tiny()
    jobs = []
    for _,texts in books():
        w = []
        for i,(s,n) in enumerate(zip(texts,LENGTHS)):
            q = [ord(c)%83 for c in 'testme_']
            p = []
            for t,ch in enumerate(s[:n-1]):
                x = A.index(ch)
                y = (x+q[(x+t+i)%7])%83
                q = q[1:]+[x if (x+y)%2 else y]
                p.append(y)
            w.append(p)
        jobs.append(request(w,1))
    jobs.append(request(data()[2],0))
    import subprocess
    if "--consistent" in sys.argv:
        raw = subprocess.check_output([str(TMP/"consistent")],input="\n".join(jobs)+"\n",text=True)
        save("consistent.json",list(map(int,raw.split())))
        print(raw,time.perf_counter()-start)
        return
    raw = subprocess.check_output([str(TMP/'variable')],input='\n'.join(jobs)+'\n',text=True)
    records = [list(map(int,r.split())) for r in raw.splitlines()]
    assert len(records)==84 and all(r[1:4]==[1,1,1] for r in records[:2])
    table = records[2:]
    assert all(r[1]+sum(r[4:])==83**2 for r in table)
    save('variable.json',table)
    print(table[0],list(map(sum,zip(*table))),time.perf_counter()-start)


if __name__=='__main__':
    main()
