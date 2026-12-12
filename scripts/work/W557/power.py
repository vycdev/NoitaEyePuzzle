"""Full-packet A/B controls, no Eye labels except head, alphabet and lengths."""
from prepare557 import D,O,read,lens,rng,tags,cls,V,legal
import hashlib
from time import perf_counter

def prefix(ws):
    prev=None
    for w in ws:
        for i,x in enumerate(w):
            t=(x,0 if x in V else cls(w[:i+1]))
            prev=t,int(prev==(t,0))
            yield prev

def main():
    start=perf_counter()
    runs=read()
    seq=[[list(tags(r)) for r in runs],[list(prefix(r)) for r in runs]]
    head=int((D/'book').read_text().splitlines()[0].split()[1])
    with (D/'power').open('w') as f,(D/'seeds').open('wb') as seeds,(O/'sample.tsv').open('w') as log:
        print('packet panel runo start n changed_tokens union_size',file=log)
        for k in range(1,25):
            g=rng('windows',k);keyg=rng('chart',k)
            while True:
                windows=[]
                for l in lens:
                    a=g.randrange(sum(len(z)-l+1 for z in seq[0]))
                    for r,z in enumerate(seq[0]):
                        if a+l<=len(z):break
                        a-=len(z)-l+1
                    windows.append((r,a,l))
                cases=[[s[r][a:a+l] for r,a,l in windows] for s in seq]
                ids=sorted({x for case in cases for q in case for x in q})
                if len(ids)<=83 and len({q[0] for case in cases for q in case})<83:break
            while True:
                table=dict(zip(ids,keyg.sample(range(83),len(ids))))
                if all(table[q[0]]!=head for case in cases for q in case):break
            for i,(r,a,l) in enumerate(windows):
                changed=sum(x!=y for x,y in zip(cases[0][i],cases[1][i]))
                print(k,i,r+1,a,l,changed,len(ids),file=log)
            for truth,case in enumerate(cases):
                for (r,a,l),q in zip(windows,case):
                    y=list(map(table.get,q))
                    assert legal(y,head)
                    print(r,a,l,*y,file=f)
                for j in range(1,1000):
                    seeds.write(hashlib.sha256(f'W557|powerN{truth}_{k}|{j}'.encode()).digest())
    print(perf_counter()-start)
if __name__=='__main__':main()
