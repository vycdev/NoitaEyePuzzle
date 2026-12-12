"""Exact deletion radius in the unrestricted interior-gap model."""
from gaps import *


def solve(runos,y):
    started=perf_counter()
    levels=[]
    for budget in range(len(y)):
        rows=[]
        total=0
        for r,x in enumerate(runos,1):
            for a,b,kinds,d,alt,*bits in search(x,y,7,budget):
                total+=1
                omitted=[j for j in range(a,b) if bits[(j-a)//24]>>((j-a)%24)&1]
                mask=bytes(bool(x[j]) for j in range(a,b) if j not in omitted)
                assert len(mask)==len(y) and len(omitted)==d<=budget and all(x[j] for j in omitted)
                if sum(mask)<4: continue
                assert d==budget and explicit(y,mask)==(True,bool(alt))
                rows.append([r,a,b,omitted,sum(mask),alt])
        levels.append(total)
        if rows:
            return dict(minimum=budget,count=len(rows),alternating=sum(row[-1] for row in rows),
                        retained=dict(sorted(Counter(row[-2] for row in rows).items())),
                        witness=rows[0],digest=sha256(repr(rows).encode()).hexdigest(),
                        all_including_sparse=levels,seconds=perf_counter()-started)
    raise RuntimeError('No qualifying excerpt')


def main(lang):
    t=perf_counter()
    runos=encoded(lang)
    _,packet,_=eyes()
    data={}
    for name,y in zip(PANELS,packet):
        data[name]=solve(runos,y)
        d=data[name]
        print(lang,name,d['minimum'],d['count'],d['alternating'],round(d['seconds'],3),flush=True)
        dump('omit-'+lang+'.json',dict(panels=data,seconds=perf_counter()-t))


if __name__=='__main__': main(sys.argv[1])
