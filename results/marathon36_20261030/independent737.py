"""Separate label-location scatter codec and equality-position gap counter.

Does not import or call production action, composition, codec, or gap routines.
"""
def codec(k,word,decode=False):
    n=k['n'];A=k['A'];pos=[k['deck'].index(y) for y in range(n)]
    debt=0;pending=[];last=[0,0,0];prev=0;phase=0;q=k['q0'];out=[]
    def move_back(V,z):return V.index(z)
    def inverse_apply(V):
        nonlocal pos
        pos=[move_back(V,z) for z in pos]
    for item in word:
        id=k['id']
        def site(a):return phase*A+a if id=='THREE_BANK_TURNSTILE' else 2*a if id=='TWO_BANK_INVOLUTION' else a
        a=next(a for a in range(A) if pos[item]==site(a)) if decode else item
        out.append(a if decode else pos.index(site(a)))
        V=None;left=None;transport=True
        if id in ('FRAME_IDLE','FRAME_SUM'):
            debt=(debt+a)%3
            if a==0:V=k['T'][debt];debt=0
            if id=='FRAME_IDLE':transport=False
        elif id=='FRAME_PRODUCT':
            if a==0:
                # Q=P_oldest ... P_newest. Apply Q^-1 to locations by applying
                # inverse factors in their original chronological order.
                pos=[(z-k['c'])%n for z in pos]
                for letter in pending:inverse_apply(k['P'][letter])
                pending=[];continue
            pending.append(a)
        elif id=='SUFFIX_SHUTTER':
            if a==0:V=k['T'][(last[0]+2*last[1]+last[2]+a)%3]
            last=last[1:]+[a]
        elif id=='DESCENT_SHUTTER':
            if prev>a:V=k['pair'][prev][a]
            prev=a
        elif id=='CAGE_COMMUTATOR':
            # inverse([H,P])=P^-1 H^-1 P H, applied rightmost first.
            H=k['P'][prev];P=k['P'][a]
            pos=[(z-k['c'])%n for z in pos]
            pos=[H[z] for z in pos];pos=[P[z] for z in pos]
            pos=[H.index(z) for z in pos];pos=[P.index(z) for z in pos]
            prev=a;continue
        elif id=='TWO_BANK_INVOLUTION':
            pos=[z^1 if z<n-1 else z for z in pos]
            inverse_apply(k['P'][a]);continue
        elif id in ('LEFT_CYCLIC','LEFT_DIHEDRAL'):
            # Relabeling changes which old label's location is used.
            if id=='LEFT_CYCLIC':pos=[pos[(y-a-1)%n] for y in range(n)]
            else:pos=[pos[(a-y)%n] for y in range(n)]
            V=k['P'][a]
        elif id=='CONJUGATE_ONLY':
            pos=[(pos[(y-a-1)%n]+a+1)%n for y in range(n)];continue
        elif id=='CENTRAL_TRANSLATIONS':
            q=(q+k['c'])%n;pos=[(y-q)%n for y in range(n)];continue
        elif id=='THREE_BANK_TURNSTILE':phase=(phase+1)%3;continue
        else:raise AssertionError(id)
        if transport:pos=[(z-k['c'])%n for z in pos]
        if V is not None:inverse_apply(V)
    return out

def gaps(bodies):
    counts={g:0 for g in range(2,13)};opps={g:0 for g in counts}
    for body in bodies:
        positions={}
        for i,label in enumerate(body):positions.setdefault(label,[]).append(i)
        for ps in positions.values():
            for j,left in enumerate(ps):
                for right in ps[j+1:]:
                    gap=right-left
                    if gap in counts:counts[gap]+=1
        for g in counts:opps[g]+=max(0,len(body)-g)
    O=sum(counts[g] for g in (3,5,7,9,11));V=sum(counts[g] for g in (2,4,6,8,10,12))
    return dict(counts=list(counts.values()),opportunities=list(opps.values()),O=O,V=V,Omega=O/(O+V) if O+V else None)

def equality_kernel(xs,ys):
    return all((xs[i]==xs[j])==(ys[i]==ys[j]) for i in range(len(xs)) for j in range(i))
