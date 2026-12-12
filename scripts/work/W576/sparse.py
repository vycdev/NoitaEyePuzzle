"""Sharp bounds for sparse packets without enumerating their W3 trails."""
from distribution import *
from decimal import Decimal, localcontext

def extrema(h):
    total=sum(h.values())
    R=max(r for r,c in h)
    C=max(c for r,c in h)
    by_r=Counter()
    by_c=Counter()
    for (r,c),v in h.items():
        by_r[r]=max(v,by_r[r])
        by_c[c]=max(v,by_c[c])
    # Strictly increasing R,C. Best mass in closed rectangle up to (i,j).
    prev=[0]*(C+2)
    for i in range(R+1):
        curr=[0]
        for j in range(C+1):
            curr.append(max(prev[j+1],curr[j],prev[j]+h.get((i,j),0)))
        prev=curr
    chain=prev[-1]
    assert chain<=min(sum(by_c.values()),sum(by_r.values()))
    # Maximize R - t*C. Reduce to the undominated staircase.
    keep=[]
    for c in sorted(by_c):
        r=max(i for i,j in h if j==c)
        if not keep or r>keep[-1][0]:
            keep.append((r,c))
    faces=max(h[u] for u in keep)
    for i,(r,c) in enumerate(keep):
        for a,b in keep[:i]:
            dr,dc=r-a,c-b
            top=max(x*dc-y*dr for x,y in keep)
            if r*dc-c*dr==top:
                faces=max(faces,sum(h[x,y] for x,y in keep if x*dc-y*dr==top))
    assert faces<=chain
    zero_r=sum(m for (r,c),m in h.items() if not r)
    zero_c=sum(m for (r,c),m in h.items() if not c)
    assert (0,0) not in h
    return dict(total=total,bins=len(h),min_pairs=min(map(sum,h)),
                by_r=sum(by_r.values()),by_c=sum(by_c.values()),chain=chain,
                zero_r=zero_r,zero_c=zero_c,face=faces,
                atom=max(chain,zero_r,zero_c)/total,top=max(faces,zero_c)/total)

def power(k,delta):
    # Integral from zero to 1-delta of [1-(u+delta)^k] x beta density.
    with localcontext() as ctx:
        ctx.prec=70
        a=Decimal(1)-delta
        norm=190*math.comb(199,9)
        z=Decimal(0)
        for t in range(10):
            m=190+t
            piece=a**m/m
            for j in range(k+1):
                piece-=math.comb(k,j)*(delta**(k-j) if k>j else 1)*a**(m+j)/(m+j)
            z+=(-1)**t*math.comb(9,t)*piece
        return float(norm*z)

def main():
    start=time.monotonic()
    x,_,runs=old.load()
    ends=[next(iter(x[p][b:b+1]),None) for p,a,b in runs]
    draw=old.n_sampler(x,runs)
    data=json.loads((OUT/'controls.json').read_text())
    out=[]
    for i in range(24):
        seq=draw(rng('N',i))
        hs=[]
        for j,(s,end) in enumerate(zip(seq,ends)):
            if j==11:continue
            size=data['sparsepos'][i]['sizes'][j]
            if size<=5000:
                h=Counter(quadruples(t,end) for t in support.trails(s))
            else:
                h,info=native(s,end)
                assert info['groups']==info['total']
            assert sum(h.values())==size and quadruples(s,end) in h
            hs.append(h)
        joint_hist=convolve(hs)
        row=extrema(joint_hist)
        out.append(row)
        print(i,row['atom'],row['top'],time.monotonic()-start,flush=True)
    table={}
    d=max(Decimal(max(t['chain'],t['zero_r'],t['zero_c']))/t['total'] for t in out)
    for k in (1,2,4,8,16,32,64):
        hi=1-math.comb(199,10)/math.comb(199+k,10)
        assert abs(power(k,Decimal(0))-hi)<1e-14
        table[k]=[power(k,d),hi]
    print(table)
    save('sparse_bounds',dict(rows=out,power=table,seconds=time.monotonic()-start))

if __name__=='__main__':main()
