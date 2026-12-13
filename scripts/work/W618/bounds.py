"""Reproduce the two inventory maxima without enumerating every placement."""
from test import *
from collections import Counter
import bisect

def main():
    t=time.monotonic()
    runs=books()
    _,qs=base.eyes()
    ref=json.loads((O/'relax.json').read_text())
    for l in range(2):
        maxima=[[0,0] for _ in qs]
        for run in runs[l*50:l*50+50]:
            text=''.join(run)
            ends=list(itertools.accumulate(map(len,run)))
            for p,q in enumerate(qs):
                # For a fixed first line, latest possible start maximizes the inventory.
                a=0
                for end in ends:
                    s=min(end-1,len(text)-len(q))
                    if s<a:break
                    b=ends[bisect.bisect_left(ends,s+len(q))]
                    hist=Counter(text[a:b])
                    mx=maxima[p]
                    mx[0]=max(mx[0],len(hist)*2-sum(v==1 for v in hist.values()))
                    mx[1]=max(mx[1],len(hist)*2)
                    a=end
        for p,(m,n) in enumerate(maxima):
            x=ref[l*9+p]
            assert m==x['two'][0] and n==x['loose'][0] and n<len(set(qs[p]))
        print(maxima)
    print(time.monotonic()-t)
if __name__=='__main__':main()
