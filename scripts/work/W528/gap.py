"""Paired calibration of the 24-clock removal for a noisy periodic source."""
from collections import Counter
import math
import time
from burst import sample
from margins import inspect
from replay import lengths
from screen import save


if __name__=='__main__':
    t = time.perf_counter()
    records = []
    tab = Counter()
    for i in range(24,536):
        _,full = sample('continuous',8,i,True)
        s = b''.join(full)
        gap = [r[24:] for r in full]
        contiguous = []
        p = 24
        for n in lengths:
            contiguous.append(s[p:p+n-24])
            p += n-24
        assert gap[0]==contiguous[0]
        _,pos = sample('new',8,i)
        record = []
        for rows,name in [(gap,'I-pair'),(contiguous,'I-pair'),(pos,'I-new')]:
            _,hit,probs = inspect(rows,name,i)
            record.append([hit,probs])
        tab[''.join(str(int(r[0])) for r in record[:2])] += 1
        records.append(record)
    n = tab['01']+tab['10']
    pval = min(1,2*sum(math.comb(n,k) for k in range(min(tab['01'],tab['10'])+1))/2**n)
    stats = dict(table=tab,positive=sum(r[2][0] for r in records),p=pval)
    print(stats)
    save('gap',dict(stats,records=records),t)
