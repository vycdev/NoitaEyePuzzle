from test import *
from collections import Counter

def counts(name):
    histogram=Counter()
    r=0
    with (B/(name+'.out')).open() as f:
        for line in f:
            rid,p,s=map(int,line.split())
            assert rid==r
            if p==-1:r+=1
            else:histogram[r//50,p]+=1
    assert r==100
    return histogram
a=counts('classes')
b=counts('classgrid')
stats=[dict(lang=['EN','FI'][l],panel=base.names[p],pairs=a[l,p],grid=b[l,p])
       for l in range(2) for p in range(9)]
print(sum(a.values()),sum(b.values()))
(O/'classes.json').write_text(json.dumps(stats,indent=2)+'\n')
