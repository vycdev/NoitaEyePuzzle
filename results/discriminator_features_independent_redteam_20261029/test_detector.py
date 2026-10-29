"""Exhaustive small-string independent maximality oracle."""
from itertools import product
from detector import windows

def valid(a,b,l,r,off):
    pairs=list(zip(a[l:r],b[l+off:r+off]))
    return len({x for x,y in pairs})==len(set(pairs))==len({y for x,y in pairs})

def brute(a,b):
    out=[]
    for off in range(-len(a)+1,len(b)):
        lo=max(0,-off); hi=min(len(a),len(b)-off)
        for l in range(lo,hi):
            for r in range(l+1,hi+1):
                if not valid(a,b,l,r,off): continue
                if l>lo and valid(a,b,l-1,r,off): continue
                if r<hi and valid(a,b,l,r+1,off): continue
                if 4*sum(a[t]==b[t+off] for t in range(l,r))<=r-l:
                    out.append((l,r,l+off,r+off))
    return sorted(out)

def main():
    n=0
    for na in range(1,6):
        for nb in range(1,6):
            for a in product(range(2),repeat=na):
                for b in product(range(2),repeat=nb):
                    actual=sorted(windows(a,b,minlen=1,minimum_repeat=0))
                    assert actual==brute(a,b),(a,b,actual,brute(a,b))
                    n+=1
    print('exhaustive ordered string pairs:',n)
if __name__=='__main__':main()
