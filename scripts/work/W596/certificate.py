"""Small continuation obstruction on body coordinates, including collisions."""
import time,json
from collections import Counter
from screen import inputs,OUT,pairs_ok,names


def verify(x):
    hist = Counter()
    triples = []
    for i in range(1,len(x)-2):
        for j in range(i+3,len(x)-6):
            o = x[i]==x[j+4]
            s = x[i+2]==x[j+6]
            u = x[j+1]==x[j+5]
            hist[o+2*s+4*u]+=1
            if o and s and u:
                tests = {}
                for t in ('THEGODS','THE_GODS'):
                    p=i-len(t)+3
                    tests[t] = ('margin' if p<1 else 'pass' if pairs_ok(t+'CURIOUS',x[p:i+3]+x[j:j+7])
                                else 'binding')
                    assert tests[t]!='pass'
                triples.append([i,j,tests])
    sums = [sum(n for v,n in hist.items() if v&m==m) for m in range(8)]
    # At CURIOUS end e, admissible ending S of GODS lies at most at e-7.
    counts = [Counter() for _ in range(4)]
    check = [0]*8
    for e in range(10,len(x)):
        for mask in range(4):
            def key(t):
                return (x[t-2] if mask&1 else None,x[t] if mask&2 else None)
            counts[mask][key(e-7)]+=1
            matched=counts[mask][key(e)]
            check[mask]+=matched
            if x[e-5]==x[e-1]:
                check[mask+4]+=matched
    assert check==sums
    return dict(counts=sums,full=triples)


def main():
    start=time.monotonic()
    t=(66,1,2,3,4,5,6,7,1,5,3)
    for k,j in enumerate((1,3,5)):
        assert verify(t)['counts'][7]==1
        z=list(t)
        z[j]=8
        assert verify(tuple(z))['counts'][7]==0 and verify(tuple(z))['counts'][7^(1<<k)]==1
    out={name:verify(x) for name,x in zip(names,inputs())}
    out['total']=[sum(z['counts'][k] for z in out.values()) for k in range(8)]
    out['elapsed']=time.monotonic()-start
    print(out)
    (OUT/'certificate.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
