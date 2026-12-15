"""Follow-up 4. Envelope for a clean copy. No minimum width or repeats."""
import time
from collections import defaultdict
from base import CELLS,EYE,L,practice,model,save


def aligned(assignment):
    u=dict(assignment)
    return (set(u)=={6,7,8} and u[7]-u[6]==3 and u[8]-u[6]==1)


def length(x,i,y,j):
    f,g={},{}
    k=0
    while i+k<len(x) and j+k<len(y):
        a,b=x[i+k],y[j+k]
        if f.setdefault(a,b)!=b or g.setdefault(b,a)!=a:
            break
        k+=1
    return k


def prefix_table(rows):
    table=defaultdict(list)
    for p,x in enumerate(rows):
        for i in range(21,len(x)):
            for q,y in enumerate(rows):
                if q==p:
                    continue
                for j in range(21,len(y)):
                    if j!=i:
                        table[p,i].append((length(x,i,y,j),q,j))
            table[p,i].sort(reverse=True)
    return table


def envelope(table,rows,m,cut,named):
    kmax=0
    top=set()
    count=0
    for p,x in enumerate(rows):
        if named and p not in EYE[:3]:
            continue
        for i in range(cut,len(x)-2*m):
            for r,c,j in table[p,i]:
                if r-m<max(1,min(kmax,35)):
                    break
                if j<cut or (named and c not in EYE[:3]):
                    continue
                for s,b,h in table[p,i+m]:
                    k=min(r,s)-m
                    if k<max(1,min(kmax,35)):
                        break
                    if b==c or h<cut or j==h-m:
                        continue
                    a=((p,i),(b,h-m),(c,j))
                    if named and not aligned(a):
                        continue
                    count+=k>=35
                    if k>kmax:
                        kmax=k
                        top.clear()
                    if k==kmax:
                        top.add(a)
    return kmax,top,count


def code(x):
    first={}
    return bytes(first.setdefault(v,i) for i,v in enumerate(x))


def direct(rows,m,k,cut,named):
    if not k:
        return set()
    left=defaultdict(list)
    right=defaultdict(list)
    for p,row in enumerate(rows):
        if named and p not in EYE[:3]:
            continue
        for i in range(cut,len(row)-m-k+1):
            segment=row[i:i+k+m]
            f=code(segment)
            left[f].append((p,i,code(segment[m:])))
            right[f].append((p,i-m,code(segment[:k])))
    out=set()
    for p,row in enumerate(rows):
        if named and p not in EYE[:3]:
            continue
        for i in range(cut,len(row)-2*m-k+1):
            for c,j,c1 in left[code(row[i:i+k+m])]:
                if p==c or i==j:
                    continue
                for b,h,c2 in right[code(row[i+m:i+2*m+k])]:
                    if b in (p,c) or h in (i,j) or c1!=c2:
                        continue
                    w=((p,i),(b,h),(c,j))
                    if not named or aligned(w):
                        out.add(w)
    return out


if __name__=='__main__':
    begin=time.monotonic()
    checked=0
    for cell in CELLS:
        for i in range(300):
            tx,org,key,_=practice(*cell,'uninterrupted',i)
            ct=model.encode(tx,key)
            a,b,c=org
            assert length(ct[a],org[a],ct[c],org[c])>=43
            assert length(ct[a],org[a]+8,ct[b],org[b]+8)>=43
            assert tuple(org.items()) in direct(ct,8,35,50,False)
            checked+=1
    table=prefix_table(L.EYES)
    records=[]
    for cut in (50,21):
        for named in (False,True):
            for m in range(9):
                k,z,n=envelope(table,L.EYES,m,cut,named)
                assert direct(L.EYES,m,k,cut,named)==z
                assert not direct(L.EYES,m,k+1,cut,named)
                assert len(direct(L.EYES,m,35,cut,named))==n
                records.append(dict(cut=cut,named=named,wing=m,max_shared=k,
                                    at_max=len(z),at_35=n,example=min(z) if z else None))
            print(cut,named,[(v['max_shared'],v['at_max'],v['at_35']) for v in records[-9:]])
    save('frontier',dict(records=records,checked=checked,seconds=round(time.monotonic()-begin,3)))
