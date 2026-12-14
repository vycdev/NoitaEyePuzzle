from verify import *

data=inputs()['M']
p,a,x=next(r for r in data if r[0]==5)
selected=read('instants')
items=[(a+i,a+j,v) for i,j,v in arcs(x)]
core=[items[int(i)] for i in selected['signs']]
assert len(core)==10
projections=[]
for t in (70,73):
    live=sorted((i,j,v) for i,j,v in core if i<=t<j)
    ends=[j for i,j,v in live]
    assert ends==([91,85,110,113,98,72,75,106,82] if t==70 else [91,85,110,113,98,75,106,82,103])
    assert [v for i,j,v in live if j in (91,85,98)]==[42,9,67]
    inc=[]
    dec=[]
    for i,j,k in itertools.combinations(ends,3):
        if i<j<k:inc.append((i,j,k))
        if i>j>k:dec.append((i,j,k))
    counts=Counter()
    for assignment in itertools.product('SQ',repeat=len(ends)):
        z=dict(zip(ends,assignment))
        if any(all(z[j]=='S' for j in c) for c in inc):continue
        if any(all(z[j]=='Q' for j in c) for c in dec):continue
        counts[z[91]+z[85]+z[98]]+=1
    print(t,live,len(inc),len(dec),counts)
    projections.append(set(counts))
assert projections[0]=={'SSS','SQS','QSS'} and projections[1] and projections[0].isdisjoint(projections[1])
