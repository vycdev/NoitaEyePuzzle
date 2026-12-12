"""Finite replay checks for the split counter, including signatures >128 bits."""
from bound import subset
from support import *
from audit import project
from itertools import product

def main():
    start=time.monotonic()
    checks=words=0
    # All words over three labels up to length ten, up to renaming.
    for n in range(1,11):
        for s in product(range(3),repeat=n):
            if s[0] or any(a==b for a,b in zip(s,s[1:])): continue
            if 2 in s and (1 not in s or s.index(1)>s.index(2)): continue
            assert sweep(s)==quad(s)==project(s)
            words+=1
    tests=[]
    for i in range(96):
        r=rng('verify',i)
        s=[0]
        for j in range(4+i%9):
            s.append(r.choice([t for t in range(3+i%4) if t!=s[-1]]))
        tests.append(s)
    for order in [list(range(18)),[0,2,1]+list(range(3,18)),list(range(15))+[16,15,17]]:
        tests.append(list(range(18))+order)
    maximum=0
    for s in tests:
        c=Counter(quad(t) for t in trails(s))
        assert sum(c.values())==count(s)
        z=[v for i,v in enumerate(s) if i in (0,len(s)-1) or s.count(v)>1]
        if len(z)<3:continue
        for depth in sorted({(len(z)-1)//2,len(z)//2}):
            h,info=subset(s,depth,0)
            assert h==c
            maximum=max(maximum,info['groups'])
            checks+=1
    receipts=dict(words=words,graphs=len(tests),histograms=checks,largest_partition_count=maximum,
                  seconds=time.monotonic()-start)
    print(receipts)
    (OUT/'check.json').write_text(json.dumps(receipts,indent=1)+'\n')
if __name__=='__main__':main()
