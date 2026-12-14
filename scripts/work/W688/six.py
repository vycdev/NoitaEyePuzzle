"""Count six-card collisions between the old and new Poro PM integer calls."""
from bisect import bisect_right
from itertools import chain
import json
import time
from replay import A,P,ii,R,save,checked,digest,pick
from census import cut,other_cut


def bands(d,a,b,which):
    out=[]
    for t in range(6):
        i=82-t
        delta=(d*pow(A,t,P)+P//2)%P-P//2
        segment=[]
        for j in range(i+1):
            lo=max(which(i,j,a),which(i,j,b)-delta)
            hi=min(which(i,j+1,a),which(i,j+1,b)-delta)
            if lo<hi:
                segment.append((lo,hi))
        out.append(segment)
    return out


def projection(left,right):
    # Begin with a permitted interval at t and segment it whenever the
    # modular quotient changes. Return intersections with each allowed bin.
    ends=[b for a,b in right]
    for x,y in left:
        for q in range(x*A//P,(y-1)*A//P+1):
            lo=x*A-q*P
            hi=(y-1)*A-q*P
            for j in range(bisect_right(ends,lo),len(right)):
                l,r=right[j]
                if l>hi:
                    break
                u=max(x,(l+q*P+A-1)//A)
                v=min(y,(r+q*P+A-1)//A)
                if v>u:
                    yield u,v


def inverse_projection(left,right):
    # Start with post-step intervals. Multiples of A in [qP+l,qP+r)
    # admit exactly one predecessor. Intersect the two sorted lists online.
    j=0
    for q in range(A):
        for l,r in right:
            lo=(q*P+l-1)//A+1
            hi=(q*P+r-1)//A
            while j<len(left) and left[j][1]<=lo:
                j+=1
            if j==len(left):
                return
            k=j
            while k<len(left) and left[k][0]<=hi:
                a,b=left[k]
                if min(b-1,hi)>=max(a,lo):
                    yield max(a,lo),min(b-1,hi)+1
                k+=1


def cell(d,a,b):
    v=bands(d,a,b,cut)
    assert v==bands(d,a,b,other_cut)
    sizes=[sum(y-x for x,y in segment) for segment in v]
    t=min(range(5),key=lambda j:sizes[j]*sizes[j+1])
    ranges=list(projection(v[t],v[t+1]))
    assert ranges==list(inverse_projection(v[t],v[t+1]))
    bins=[list(chain.from_iterable(row)) for row in v]
    test=sorted(set(range(6))-{t,t+1},key=lambda k:sizes[k])
    coeff=[pow(A,k-t,P) for k in test]
    column=[bins[k] for k in test]
    advance=pow(A,-1-t,P)
    inv=ii.reverse(1)
    pairs=[]
    for lo,hi in ranges:
        for x in range(lo,hi):
            for m,edges in zip(coeff,column):
                if not bisect_right(edges,m*x%P)%2:
                    break
            else:
                first=x*advance%P
                second=(first+d*inv)%P
                pairs.append((first,second))
    # Independent verifier scans candidate runs backwards in integer steps.
    # Check each surviving law equality directly in the remaining four clocks,
    # including the signed difference as an ordinary unwrapped displacement.
    shifts=[(d*pow(A,k,P)+P//2)%P-P//2 for k in test]
    reference=[]
    for lo,hi in reversed(ranges):
        moves=[pow(A,k-t,P) for k in test]
        vals=[(hi-1)*m%P for m in moves]
        for x in range(hi-1,lo-1,-1):
            for n in range(4):
                z=vals[n]
                y=z+shifts[n]
                i=82-test[n]
                if not 0<y<P or pick(z,i,a)!=pick(y,i,b):
                    break
            else:
                s=x
                for _ in range(t):
                    s=ii.reverse(s)
                reference.append((ii.reverse(s),ii.reverse(s+d)))
            for n,m in enumerate(moves):
                z=vals[n]-m
                vals[n]=z+P if z<0 else z
    assert pairs==reference[::-1]
    cases=[]
    for u,w in pairs[:1]+pairs[1:][-1:]:
        assert u!=w and ii.advance(w)-ii.advance(u)==d
        data=[checked(s,83,9,l)['deck'][74:][::-1] for l,s in [(a,u),(b,w)]]
        assert data[0][:6]==data[1][:6] and data[0][6]!=data[1][6]
        cases.append(dict(start=[u,w],cards=data))
    return dict(d=d,laws=[a,b],support=sizes,clock=t+1,range_count=len(ranges),
                examined=sum(y-x for x,y in ranges),collision_count=len(pairs),
                witnesses=cases,sha256=digest(pairs))


if __name__=='__main__':
    a=time.monotonic()
    from ambiguity import backwards,limits
    ds=backwards(P,A,[b['spread'] for b in limits()[:6]])
    rows=[]
    for d in ds:
        for first,second in [('R','T'),('T','R')]:
            rows.append(cell(d,first,second))
            print(rows[-1],time.monotonic()-a,flush=True)
    save('six.json',dict(rows=rows,elapsed_s=time.monotonic()-a))
