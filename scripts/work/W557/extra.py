"""Re-encode the text hits from printed words without the compiled matcher."""
from prepare557 import D,O,read,tags
from itertools import accumulate
from time import perf_counter

def canon(q):
    d={}
    return [d.setdefault(x,len(d)) for x in q]

def main():
    start=perf_counter()
    runs=read();words=list(accumulate([0]+[len(r) for r in runs]))
    data=[list(map(int,x.split())) for x in (D/'power').read_text().splitlines()]
    plain=list(map(''.join,runs))
    with (D/'classes').open('rb') as classes,(O/'extra.tsv').open('w') as f:
        print('packet panel blind source_r source_a hit_r hit_a n same_letters same_tokens',file=f)
        count=0
        for line in (D/'Tfound').read_text().splitlines():
            k,t,m,p,r,a=map(int,line.split())
            orig,loc,n,*q=data[k*9+p]
            classes.seek(t*words[-1]+words[r])
            c=classes.read(len(runs[r])) if not m else [0]*len(runs[r])
            z=list(tags(runs[r],c))[a:a+n]
            assert canon(z)==canon(q)
            count+=1
            if t or (r==orig and a==loc and not m):continue
            u=list(tags(runs[orig]))[loc:loc+n]
            same=plain[orig][loc:loc+n]==plain[r][a:a+n]
            print(k//2+1,p,m,orig+1,loc,r+1,a,n,int(same),int(u==z),file=f)
    print(count,perf_counter()-start)
if __name__=='__main__':main()
