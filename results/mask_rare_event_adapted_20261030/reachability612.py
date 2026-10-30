"""Nonbinding existence witness: legal independent decks can realize T1.
This is not a draw from the frozen key prior and earns no expected-rate credit.
"""
from fractions import Fraction
from bridge612 import *
from scipy.optimize import linear_sum_assignment

def distribution(book,context,exclude=None):
    for order in (3,2,1,0):
        ctx=context%(book.A**order);cf=book.cdfs[order][ctx].astype(np.int64);counts=np.diff(cf,prepend=0)
        if exclude is not None:counts[exclude]=0
        if counts.sum():return counts
    raise ValueError('empty source')

def run():
    clock('legal_reachability_start');bs=audit();r=rng('reachability',612099000)
    for attempt in range(256):
        if time.time()-START['epoch']>2000:break
        book=bs[attempt%len(bs)];seed=612099000+attempt;op,_=book.opening(seed);left=family(make_core(seed,book.A),'K0');right=family(make_core(seed+1000,book.A),'K0');cx=cy=book.context(op);a=[];b=[];p=Fraction(1)
        for t in range(25):
            x=int(book.draw(np.array([cx]),r)[0]);edited=t<4 or 8<=t<12;y=int(book.draw(np.array([cy]),r,np.array([x]))[0]) if edited else x
            q=distribution(book,cx);p*=Fraction(int(q[x]),int(q.sum()))
            if edited:
                q=distribution(book,cy,x);p*=Fraction(int(q[y]),int(q.sum()))
            a.append(x);b.append(y);cx=(cx%(book.A**2))*book.A+x;cy=(cy%(book.A**2))*book.A+y
        identity=np.arange(83,dtype=np.uint8);li=codec({**left,'deck':identity},[*op,*a])[24:];ri=codec({**right,'deck':identity},[*op,*b])[24:]
        want=[not(t<4 or 8<=t<12) for t in range(25)];mapping={};rev={};bad=False
        for x,y,e in zip(li,ri,want):
            if e:
                if (y in mapping and mapping[y]!=x) or (x in rev and rev[x]!=y):bad=True;break
                mapping[y]=x;rev[x]=y
        if bad:continue
        cost=np.zeros((83,83),dtype=float)
        for x,y,e in zip(li,ri,want):
            if not e:cost[y,int(left['deck'][x])]=1e6
        for y,x in mapping.items():
            f=int(left['deck'][x]);cost[y,:]=1e6;cost[y,f]=0
        rows,faces=linear_sum_assignment(cost)
        if cost[rows,faces].sum()>0:continue
        right['deck']=faces.astype(np.uint8)
        l=independent_codec(left,[*op,*a]);rr=independent_codec(right,[*op,*b]);eq=[x==y for x,y in zip(l[24:],rr[24:])]
        assert eq==want and codec(left,[*op,*a])==l and codec(right,[*op,*b])==rr
        # CORE8 no-double property is independent of face labels; arbitrary initial
        # deck permutations are legal under the uniform-deck model.
        for k in (left,right):assert all(not np.any(u[k['read']]==k['read'][i]) for i,u in enumerate(k['actions']))
        save(G/'legal_reachability_witness.json',dict(left_key=left,right_key=right,opening=op,left=a,right=b,left_cipher=l,right_cipher=rr,source_mass_numerator=str(p.numerator),source_mass_denominator=str(p.denominator)))
        out=dict(found=True,attempt=attempt,book=book.meta['book'],seed=seed,deck_size=83,equal_constraints=17,distinct_matched_positions=len(mapping),source_mass=float(p),source_log10_mass=math.log10(p.numerator)-math.log10(p.denominator),independent_inverse_encoder_verified=True,zero_doubles=all(x!=y for x,y in zip(l,l[1:])) and all(x!=y for x,y in zip(rr,rr[1:])),qualification='Explicit legal-key existence construction with assigned independent right deck, not a fresh prior draw or probability estimate; no retirement, gate or family-cell credit.')
        save(P/'LEGAL_REACHABILITY.json',out);clock('legal_reachability_complete',**out);return
    save(P/'LEGAL_REACHABILITY.json',dict(found=False,qualification='Bounded existence search failure is not impossibility.'));clock('legal_reachability_complete',found=False)
if __name__=='__main__':run()
