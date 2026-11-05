from fm1077_common import *
"""Frozen small-key nonabelian puzzle proposals; no input loader."""
P=83
PRIMITIVE=next(g for g in range(2,P) if len({pow(g,i,P) for i in range(82)})==82)
IDS=['AQ82','AT82','ABIT82','AQ41','DTRI','S3C7C41','W13C5']
READERS=[83*a//27 for a in range(27)]
DOMAIN=82**3*83
def compose(f,g): return tuple(f[g[x]] for x in range(83))
def power(f,n):
    r=tuple(range(83))
    while n:
        if n&1:r=compose(r,f)
        f=compose(f,f);n//=2
    return r
def affine(m,t):return tuple((m*x+t)%83 for x in range(83))
def update(name,key,a,b):
    k,u,v,q=key
    if name=='AQ82': e=u*(a+1)+v*b*b; h=u*b+v*b*b
    elif name=='AT82': e=u*(a+1)+v*b*(b+1)//2; h=u*b*(b+1)//2+v*(b%3)
    elif name=='ABIT82': e=u if b%2==0 else v; h=(v if b%2==0 else u)*b
    elif name=='AQ41': e=2*(u*(a+1)+v*b*b); h=u*b+v*b*b
    elif name=='DTRI': e=41*((a+b+u)%2); h=u*b*(b+1)//2+v*(b%3)
    else:
        # Canonical regular S3 coordinates (i,j): (i,j)*(r,s)=(i+(-1)^j*r,j+s).
        blocks=7 if name=='S3C7C41' else 13
        n=6*blocks; tail=83-n
        shift=(k*(a+1)+u*b)%blocks
        r=(v*(a+1)+u*b*b)%3;s=(a+b+v)%2
        active=(a+b+u)%blocks
        out=[]
        for x in range(83):
            if x>=n: out.append(n+(x-n+k*(a+1)+v*b)%tail);continue
            block,site=divmod(x,6);i,j=divmod(site,2)
            rr,ss=(r,s) if name=='S3C7C41' or block==active else (0,0)
            out.append(6*((block+shift)%blocks)+2*((i+(-1)**j*rr)%3)+(j+ss)%2)
        return tuple(out)
    return affine(pow(PRIMITIVE,e%82,83), k*(1+(a+h)%82)%83)
def initial(name,key):
    # One paid reset field; all states stay in the indicated fixed group.
    q=key[3]
    if name in IDS[:5]:return affine(1,q)
    blocks=7 if name=='S3C7C41' else 13
    n=6*blocks;out=[]
    for x in range(83):
        if x>=n:out.append(n+(x-n+q)%(83-n));continue
        block,site=divmod(x,6);i,j=divmod(site,2)
        out.append(6*((block+q)%blocks)+2*((i+(-1)**j*(q%3))%3)+(j+q)%2)
    return tuple(out)
def encode(name,key,rows):
    out=[]
    for row in rows:
        g=initial(name,key);b=0;body=[]
        for a in row:
            body.append(g[READERS[a]])
            g=compose(g,update(name,key,a,b));b=a
        out.append(body)
    return out
def no_double_key(name,key):
    # Every next plaintext letter is allowed; this restriction is never silently relaxed.
    return all(READERS[a] not in {update(name,key,a,b)[r] for r in READERS}
               for a in range(27) for b in range(27))
def catalogue():
    formulas={
      'AQ82':('AGL(1,83)','e=u(a+1)+v*b^2; h=u*b+v*b^2','NEW exact finite recipe; QROW/IM16-AC3 and511 affine registers are prior'),
      'AT82':('AGL(1,83)','e=u(a+1)+v*b(b+1)/2; h=u*b(b+1)/2+v*(b mod3)','NEW exact finite recipe; TRIROW/IM16 affine context are prior'),
      'ABIT82':('AGL(1,83)','if b even e=u,h=v*b; otherwise e=v,h=u*b','NEW exact finite recipe; context latches/two-mode affine are prior'),
      'AQ41':('C83:C41','e=2[u(a+1)+v*b^2]; h=u*b+v*b^2','NEW exact finite recipe;511 subgroup is prior'),
      'DTRI':('D83','e=41*((a+b+u) mod2); h=u*b(b+1)/2+v*(b mod3)','EXTENSION of511 global dihedral/IM16-DC3; no new group credit'),
      'S3C7C41':('S3 x C7 x C41 on42+41','regular S3 on each of7 blocks of6, common block rotation, independent41-cycle; see executable update','NEW exact finite recipe; IM12-O5 regular42+41 bundle is nearest prior; no new abstract group credit'),
      'W13C5':('S3 wr C13 x C5 on78+5','one context-selected regularS3 block, common13-block rotation, independent5-cycle; see executable update','NEW exact finite recipe; IM15 chambers/IM16-NS sectors are prior')}
    return [dict(id=n,group=formulas[n][0],formula=formulas[n][1],novelty=formulas[n][2],
                 whole_domain=DOMAIN,bits=math.log2(DOMAIN),canonical_labels=True,free_naming=False,
                 domain_note='Nominal fully paid key tuples; no-double legality may reduce this domain. No quotient multiplicity is hidden.') for n in IDS]
