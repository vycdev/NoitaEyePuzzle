"""When identical label support hides a phrase reset."""
from itertools import permutations
from statistics import mean
import time
from margins import inspect, metrics
from screen import rng, save
from replay import lengths


def sample(mode,w,i,full=False):
    arm = f'H-{mode}-{w}'
    g = rng(arm,i)
    base = g.sample(range(83),w)
    phase = g.randrange(32)
    rows = []
    for n in lengths:
        word = base if mode=='continuous' else g.sample(base if mode=='same' else range(83),w)
        row = []
        for j in range(n):
            pos = (j+phase)%32
            if pos<w:
                x = word[pos]
            else:
                x = g.randrange(83)
                while (row and x==row[-1]) or (pos==31 and x==word[0]):
                    x = g.randrange(83)
            row.append(x)
        assert all(x!=y for x,y in zip(row,row[1:]))
        rows.append(bytes(row if full else row[24:]))
        phase = (phase+n)%32
    return arm,rows


def overlap(a,b):
    return len(set(zip(a,a[1:]))&set(zip(b,b[1:])))


if __name__=='__main__':
    t = time.perf_counter()
    count = 0
    for w in range(1,9):
        a = bytes(range(w))
        for b in permutations(a):
            assert metrics(a,bytes(b))==(w//2,w)
            count += 1
    result = dict(exhaustive=count)
    for mode in ['continuous','same','new']:
        for w in [4,8,16,24,32]:
            records = []
            for i in range(24):
                arm,rows = sample(mode,w,i)
                _,hit,p = inspect(rows,arm,i)
                record = [hit,p]
                if w==32:
                    across = [overlap(a[-32:],b[:32]) for a,b in zip(rows,rows[1:])]
                    within = [overlap(s[k-32:k],s[k:k+32]) for s in rows for k in range(32,len(s)-31)]
                    assert set(within)=={31}
                    if mode!='new':
                        assert p[::2]==[1,1]
                    record.append(across)
                records.append(record)
            print(arm,sum(r[0] for r in records))
            if w==32:
                values = sum((r[2] for r in records),[])
                print(min(values),mean(values),max(values))
            result[arm] = records
    save('burst',result,t)
