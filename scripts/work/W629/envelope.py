"""Prefix envelope across all within-slot word permutations."""
from itertools import product, permutations
from collections import Counter
import json,time
from replay import data, OUT
from screen import c


def patterns(k):
    allowed=set()
    for i,j,f,g in product(range(5),repeat=4):
        if i==f: continue
        a,b=list(range(5)),list(range(5,10))
        w=list(range(10,17))
        b[j]=a[i]
        w[g+2]=a[f]
        code=tuple(c.code(a+w[:k]+b+w[:k]))
        allowed.add(code)
        if (i,j,f,g)==(1,0,0,1): printed=code
    return allowed,printed


def classify(a,b,w,k):
    if len(set(a))!=5 or len(set(b))!=5 or len(set(a+b))!=9: return False,False
    if len(set(b+w))!=5+k or set(a)&set(w[:2]): return False,False
    z=set(a)&set(w)
    if len(z)>1 or (k==7 and not z): return False,False
    exact=a[1]==b[0] and (a[0]==w[3] if k>=4 else not z)
    return True,exact


def eligible(row,k):
    for i in range(len(row)-4-k):
        yield i,row[i:i+5],row[i+5:i+5+k]


def scan(x,k):
    allowed,printed=patterns(k)
    cases=Counter()
    witness={}
    profiles=Counter()
    for p,q in permutations(x,2):
        for i,a,w in eligible(x[p],k):
            for j,b,v in eligible(x[q],k):
                if v!=w: continue
                if k==7 and len(set(w))==7:
                    profiles[(sum(r==s for r,s in zip(a,b)),len(set(a)&set(b)),
                              len(set(a)),len(set(b)))]+=1
                any_order,exact=classify(a,b,w,k)
                code=tuple(c.code(a+w+b+v))
                assert (code in allowed)==any_order and (code==printed)==exact
                for label,valid in [('any',any_order),('printed',exact)]:
                    if valid:
                        for tag in ['independent']+(['equal'] if i==j else []):
                            key=tag+'_'+label
                            cases[key]+=1
                            witness.setdefault(key,[p,i+1,q,j+1])
    return dict(counts=cases,examples=witness,profiles=[[*key,n] for key,n in sorted(profiles.items())])


def main():
    start=time.monotonic()
    x=data()
    ans=[scan(x,k) for k in range(8)]
    assert sum(z[-1] for z in ans[7]['profiles'])==124
    print([a['counts'] for a in ans],ans[7]['profiles'])
    seconds=time.monotonic()-start
    print(seconds)
    (OUT/'envelope.json').write_text(json.dumps(dict(prefix=ans,seconds=seconds),indent=1)+'\n')


if __name__=='__main__': main()
