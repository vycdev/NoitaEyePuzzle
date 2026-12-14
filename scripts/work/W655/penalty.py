from draws import *
from trails import KEYS
from certificate import arguments,likelihood
from collections import Counter
import math
import sys
import time

start=time.process_time()
books,counts,_=sources()
stats=list(arguments(books))
if sys.argv[1]=='prepare':
    with (BULK/'penalty-input').open('w') as f:
        for l,size,freq,ctx in stats:
            for band in DEVELOPMENT:
                largest=0
                for r in band:
                    b=books[l][r]
                    total=[0]
                    for i in range(len(b)-3):
                        q=b[i:i+4]
                        # Integer ceiling plus one micro-unit guard per term.
                        total.append(total[-1]+1+math.ceil(1e6*math.log((size+ctx[q[:3]])/(1+freq[q]))))
                    for n in LENGTHS:
                        largest=max(largest,max(v-u for u,v in zip(total,total[n-3:])))
                need=(largest+10000)//20723265+1
                print(l,band,largest,need)
                for r in band:
                    print(l,r,need,''.join(chr(v+65) for v in books[l][r]),file=f)
    sys.exit()

exception=[]
minimum=[]
checks=0
for line in (BULK/'penalty-output').read_text().splitlines():
    fields=line.split()
    if fields[0]=='total':
        assert int(fields[1])==checks==450412788 and int(fields[2])==len(exception)
        break
    mode,l=fields[:2]
    r,i,k,j,bad,last=map(int,fields[2:])
    if mode=='minimum':
        assert last==(len(books[l][r])-97)*1806
        checks+=last
        minimum.append(fields)
        if i<0:
            assert bad==8
            continue
    x=books[l][r][i:i+136]
    wire=audit.forward([x],(*KEYS[k],x[0]))
    y=bytes(audit.invert(wire,(*KEYS[j],0))[0])
    assert emit([list(y)],(*KEYS[j],0))==wire
    assert sum(c>=29 for c in y[1:98])==bad
    if mode=='minimum':continue
    assert sum(max(y[t-3:t+1])>=29 for t in range(3,98))==last
    best_gap=None
    for n in LENGTHS:
        if n>len(x):continue
        a,b=likelihood([x[:n]],stats[int(l=='FI')])
        for table in stats:
            c,d=likelihood([y[1:n]],table)
            for h in range(29):
                e,f=likelihood([bytes([h])+y[1:4]],table)
                num,den=a*d*f,b*c*e
                assert num*1000>den*1011  # 1.011 > exp(0.01)
                diff=math.log(num)-math.log(den)
                best_gap=min(best_gap,diff) if best_gap is not None else diff
    exception.append([fields,best_gap])
else:
    raise RuntimeError('incomplete')
write(OUT/'penalty.json',dict(minimum=minimum,exceptions=exception,checks=checks,cpu=time.process_time()-start))
print(checks,len(exception),min(int(a[6]) for a in minimum))
