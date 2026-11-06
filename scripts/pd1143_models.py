"""Paid phase palettes for the Noita puzzle; no fitted single affine naming.

Each dial is an independent F83 offset. All P dials affect the first complete
packet, not a PRNG expansion or unused tail padding. Public copy alignment is
an explicit, strong prior taken from already published passage geometry.
"""
from pd1143_common import *
PERSONAS=[
 'dendroclimatology blue-intensity densitometrist',
 'ammonite suture fractal digitizer',
 'acoustic levitation nodal-trap engineer',
 'xylem embolism microtomography segmenter',
 'pollen exine aperture taxonomist']
NAMES=['DENSITY_QUAD','DENSITY_CARRY','DENSITY_MIRROR','SUTURE_CUBE',
 'SUTURE_EUCLID','SUTURE_FOLD','NODE_BEAT','NODE_CHIRP','NODE_RETURN',
 'XYLEM_BRANCH','XYLEM_INTERLEAVE','XYLEM_RECOVER','EXINE_DIVISOR',
 'EXINE_LACUNA','EXINE_APERTURE','EXINE_RETURN']
ALIGN=[54,57,60,50,52,54,56,58,60]
def descriptor(i):
    return dict(id=NAMES[i],index=i,period=49+i,mode=i%4,persona=PERSONAS[min(4,i//3)],bank_recipe=i,new_complete_rule=True)
DESIGNS=[descriptor(i) for i in [8,9,10,11,12,14,15]]
@lru_cache(None)
def bank(recipe,n=83,A=27):
    # Five explicit arithmetic orderings. Retain the first A distinct sites;
    # tie-break by site. These are public recipes, never paid key entropy.
    def score(x):
        j=recipe+1
        if recipe%5==0:return ((x*x+j*x+7*(x%5))%n,(x*j)%n,x)
        if recipe%5==1:return ((x*x*x+j*x*x+11*(x%7))%n,x)
        if recipe%5==2:return (((x^(x>>1))*(j+2)+x*x)%n,x)
        if recipe%5==3:return ((x*x+3*j*(x//3)+5*(x%3)**2)%n,x)
        return ((sum(x%d for d in [2,3,5,7])*(j+1)+x*x*x)%n,x)
    return tuple(sorted(range(n),key=score)[:A])
@lru_cache(None)
def chart(b,n=83):
    if b==0:return tuple(range(n))
    e=next(x for x in range(2*b+1,4*n) if math.gcd(x,n-1)==1)
    p=tuple((pow((x+3*b)%n,e,n)+b*b)%n for x in range(n))
    assert len(set(p))==n
    return p
def phase(d,b,t):
    P=d['period']
    if t<49:return t%P
    q,r=divmod(t-ALIGN[b],P)
    mode=d['mode']
    if mode==0:return r
    if mode==1:return (r+q)%P
    if mode==2:return r if q%2==0 else P-1-r
    return (r+q*(q+1)//2)%P
def glyph(d,key,b,t,a,n=83,A=27):
    z=(bank(d['bank_recipe'],n,A)[a]+key[phase(d,b,t)])%n
    return z if t<49 else chart(b,n)[z]
def encode(d,key,pt,n=83,A=27):
    return [[glyph(d,key,b,t,a,n,A) for t,a in enumerate(row)] for b,row in enumerate(pt)]
def literal(d,key,pt,n=83,A=27):
    # Independent list-rotation and chart inversion representation. No glyph()
    # call, inverse-domain lookup or modular subtraction is shared with solve.
    B=list(bank(d['bank_recipe'],n,A));ans=[]
    for b,row in enumerate(pt):
        out=[]
        for t,a in enumerate(row):
            dial=key[phase(d,b,t)];wheel=list(range(n));wheel=wheel[dial:]+wheel[:dial]
            z=wheel[B[a]]
            if t>=49:
                C=list(chart(b,n));z=C[z]
            out.append(z)
        ans.append(out)
    return ans
def key_draw(d,seed,n=83):
    rng=random.Random(seed)
    return [rng.randrange(n) for _ in range(d['period'])]
@lru_cache(None)
def offset_domains(recipe,n=83,A=27):
    B=bank(recipe,n,A)
    return tuple(frozenset((z-x)%n for x in B) for z in range(n))
def constraints(d,ct,n=83,A=27):
    D=offset_domains(d['bank_recipe'],n,A);rows=[]
    for b,row in enumerate(ct):
        inv={v:i for i,v in enumerate(chart(b,n))}
        for t,g in enumerate(row):
            z=g if t<49 else inv[g]
            rows.append((phase(d,b,t),D[z],dict(body=b,clock=t,glyph=g)))
    return rows
def solve(d,ct,n=83,A=27):
    dom=[set(range(n)) for _ in range(d['period'])]
    for p,allowed,cell in constraints(d,ct,n,A):
        dom[p].intersection_update(allowed)
        if not dom[p]:return dict(status='UNSAT',empty_phase=p,key_count=0,domains=[sorted(s) for s in dom])
    key=[min(s) for s in dom];lookup={v:a for a,v in enumerate(bank(d['bank_recipe'],n,A))};pt=[]
    for b,row in enumerate(ct):
        inv={v:i for i,v in enumerate(chart(b,n))};out=[]
        for t,g in enumerate(row):
            z=g if t<49 else inv[g];out.append(lookup[(z-key[phase(d,b,t)])%n])
        pt.append(out)
    return dict(status='SAT',key_count=math.prod(map(len,dom)),domains=[sorted(s) for s in dom],key=key,plaintext=pt,unique=all(len(s)==1 for s in dom))
def first_death(d,row,n=83,A=27,fixed=None):
    dom=[set(range(n)) for _ in range(d['period'])];iv={v:i for i,v in enumerate(chart(0,n))};D=offset_domains(d['bank_recipe'],n,A)
    for t,g in enumerate(row):
        z=g if t<49 else iv[g];p=phase(d,0,t);dom[p].intersection_update(D[z])
        if not dom[p]:return t+1
    return None
def core(d,ct,n=83,A=27):
    cons=constraints(d,ct,n,A);by=collections.defaultdict(list)
    for p,allowed,cell in cons:by[p].append((allowed,cell))
    for p,cells in by.items():
        def domain(rows):
            s=set(range(n))
            for allowed,_ in rows:s.intersection_update(allowed)
            return s
        if domain(cells):continue
        kept=list(cells)
        for atom in list(cells):
            trial=[v for v in kept if v is not atom]
            if not domain(trial):kept=trial
        assert not domain(kept)
        deletions=[]
        for atom in kept:
            trial=[v for v in kept if v is not atom];dd=domain(trial);assert dd
            k=min(dd);B=list(bank(d['bank_recipe'],n,A));w=[]
            for _,cell in trial:
                b,t,g=cell['body'],cell['clock'],cell['glyph'];inv={v:i for i,v in enumerate(chart(b,n))};z=g if t<49 else inv[g];a=B.index((z-k)%n)
                # Independent forward literal atom check for each deletion.
                wheel=list(range(n));wheel=wheel[k:]+wheel[:k];y=wheel[B[a]]
                if t>=49:y=chart(b,n)[y]
                assert y==g
                w.append(dict(**cell,source_rank=a))
            deletions.append(dict(deleted=atom[1],phase_offset=k,witness_atoms=w))
        # All other dials are unconstrained by these atoms, so each deletion
        # extends to a whole legal key and arbitrary intervening source text.
        return dict(status='CHECKED_DELETION_MINIMAL',phase=p,atoms=[x[1] for x in kept],domains=[sorted(x[0]) for x in kept],all83offsets_excluded=True,deletions=deletions,scope='Entire83^P key space; unobserved cells are existentially free, no source-copy premise.')
    raise ValueError('NO_UNSAT_CORE')
