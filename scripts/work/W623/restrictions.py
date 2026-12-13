"""Evaluator-only diagnostics. Never invoked by the selector."""
from draws import *


def admissible(plain,runos,band):
    # A head is possible iff disjoint intervals can be scheduled.
    ends=[]
    for body in plain:
        suffix=bytes(body[1:])
        loc=[]
        for n in band:
            row=runos[n]
            j=row.find(suffix,1)
            while j>=0:
                loc.append((row[j-1],n,j-1,j+len(suffix)))
                j=row.find(suffix,j+1)
        ends.append(loc)
    heads=set.intersection(*({p[0] for p in row} for row in ends))
    feasible=[]
    for h in sorted(heads):
        done={0:(0,0)}
        for mask in range(511):
            if mask not in done: continue
            for i,options in enumerate(ends):
                flag=1<<i
                if mask&flag: continue
                for a,n,u,v in options:
                    if a==h and (n,u)>=done[mask]:
                        done[mask|flag]=min(done.get(mask|flag,(1000,0)),(n,v))
        if 511 in done: feasible.append(h)
    return dict(possible=sorted(heads),disjoint=feasible)


def check(cases,books,fresh):
    out=[]
    for c in cases:
        row={}
        for pair in running.PAIRS:
            key=(*pair,0)
            alt=audit.invert(c['wire'],key)
            assert emit(alt,key)==c['wire']
            if max(map(max,alt))>=29:continue
            entries={}
            for language in ('EN','FI'):
                for band in FRESH if fresh else DEVELOPMENT:
                    entries[language+str(band.start)]=admissible(alt,books[language],band)
            row[str(pair)]=entries
        assert c['key'][2] in row[str(tuple(c['key'][:2]))][c['language']+str(c['band'][0])]['disjoint']
        out.append(row)
    return out


if __name__=='__main__':
    books,_,_=sources()
    cases=generate(books,'development',False)
    write(OUT/'restrictions.json',check(cases,books,False))
