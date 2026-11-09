"""Header, framing, physical-row and ending puzzle mechanisms; no copy resets.

The source may contain tied letters. No emission map is lifted across a window,
and there is no passage-entry state, chart, cache or per-window parameter.
"""
from m110_1228_common import *
# Read-only extraction of the public atlas primitive; no old initialization.
defs(ROOT/'scripts/m108_1216_models.py',{'rotate7','atlas'},globals())
PERSONAS=['diplomatic records paleographer','teleprinter framing archivist',
          'textile selvedge conservator','ragged-page compositor',
          'double-entry checksum bookkeeper','chronometer gear cutter',
          'numerical interpolation historian','ephemeris table clerk']
SPECS=[
 ('FIELD_LATCH','FIELD',0,True,'1132-EYE-FORM / 1179 fixed padding','Field boundaries2,5,9,20,24,28,32,36,49 reset a two-letter register and atlas clock. Unlike lexical form guesses, no named header is assumed.'),
 ('HEADER_SYNDROME','HEADER',1,False,'1204-PFXSUM / 1209 PFXCOUNT7','Header field ordinal weights a running mod3 source sum; at49 it latches and offsets the two-letter context. Extension of prefix-derived schedules, with explicit public header fields.'),
 ('LENGTH_MIRROR','MIRROR',2,True,'1044-PRUEFER / 1044-ENDWEAVE','After49, time is (t-49)*(L-1-t) mod137. Length changes every emission stencil; it does not select a whole naming or a passage chart.'),
 ('LENGTH_EUCLID','EUCLID',1,True,'1044-CHANGE83 / 1044-ENDWEAVE','After49, the public length sets a mechanical beat via floor(83*(t-49)/L)+(L mod27)*(t-49), mod137. No copied-window reset.'),
 ('ROW_SEAM','SEAM',3,True,'A70 alternating physical rows / 998 GEO','Canonical trigram physical row and digit columns drive the post49 atlas clock; no base5 packing or row reversal is fitted.'),
 ('ROW_BRAID','BRAID',3,True,'A70 alternating rows / A71 cellular rows','Post49 row-crossing parity changes the two-letter context, while actual row/cell coordinates set the clock. It is a homophonic source encoder, not a digit path trial.'),
 ('TAIL_FLETCHER','FLETCHER',4,False,'1049-CHECKPAIR','Final two source ranks are mod27 unweighted and index-weighted checksums of the payload. This explicitly instantiates the deferred terminal-source checksum under the present two-letter host.'),
 ('TAIL_PALINDROME','PALINDROME',5,True,'1044-ROWREVERSE / 1049-ENDWORD','After49 the stencil clock is distance to the nearer end of the suffix and the memory orientation reverses in the second half; no final-deck reset or common terminator is assumed.'),
 ('LITERAL_HEADER_GRAY','FIELD',0,True,'1044 key naming menus / 1132 forms','A fixed Gray-sort glyph naming from public header lengths2,5,9,20,24; field-reset host. No text, seed, orientation or alphabet is fitted.'),
 ('LITERAL_MASK_FOLD','HEADER',0,False,'A70 fixed readings / 1204 prefix schedules','The public E1/W1 49mask supplies fixed cyclic weights for a stable-sort naming, under the header-syndrome host. Explicit fixed-key extension.'),
 ('LITERAL_LENGTH_NEWTON','EUCLID',6,True,'1044-PRUEFER / 1044-CHANGE83','A finite-difference polynomial of the nine lengths orders all83 sites. A fixed literal key, rather than fitting any polynomial coefficient or naming.'),
 ('LITERAL_END_CRT','PALINDROME',7,False,'1044-ENDWEAVE / 1049-ENDRESET','The nine public lengths give fixed residues at moduli2,3,5,7 for a lexicographic naming; the end-distance host reads every cell. Fixed recipe extension.'),
]
def designs():
    out=[]
    for i,(name,kind,persona,new,nearest,mechanism) in enumerate(SPECS):
        literal=name.startswith('LITERAL_')
        out.append(dict(name=name,kind=kind,index=i,persona=PERSONAS[persona],new=new,non_copy=True,
            nearest_row=nearest,mechanism=mechanism,route='c' if literal else 'a',
            atlas_index=10 if kind in ('FIELD','SEAM','BRAID','PALINDROME') else 2,
            keys=[0] if literal else list(range(16)),mechanical_count=1 if literal else 16,
            naming_count=1 if literal else math.factorial(83),
            paid_mechanical_bits=0 if literal else 4,paid_naming_bits=0 if literal else math.lgamma(84)/math.log(2),
            framing='Drop public c0; nine1027cell bodies in pinned order. One A27 source rank per body cell.',
            source_facts='83site atlas and shared bijection; no-doubles/near-flatness/opening tree/mask/18isomorphs are tested under unchanged1216 admission, not asserted by construction. S3 plaintext equalities are imposed in exact legal calls; no full transport map is inferred.',
            falsifier='Any root naming intersection/Hall/S3 constraint contradiction excludes this finite host; failed synthetic percentile/physical witness withholds admission only.',
            decode='Exact chronological inverse-name CSP with source equality, 27rank domains and two-letter state; no language objective. Complete leaves independently re-encrypt all1027cells.' if not literal else 'One deterministic complete quotient reading at orientation0 and the declared fixed naming; report illegal stencil sites; A27v3 scores full output; independent replay for every accepted candidate.',
            scope='Specified composition only. Public clocks, finite memory and checksums are established primitives. No novelty claim for their generic categories.'))
    return out
def fields():return (0,2,5,9,20,24,28,32,36,49)
def field(t):return max(j for j,x in enumerate(fields()) if x<=min(t,49))
def boundaries(d,b):return fields() if d['kind']=='FIELD' else (0,28,36)
def before(d,b,t,s):return 0 if t in boundaries(d,b) else s
def phase(d,b,t):
    kind=d['kind']
    if kind=='FIELD':return t-max(x for x in fields() if x<=t)
    if t<49:return t-max(x for x in (0,28,36) if x<=t)
    u=t-49;n=L[b]
    if kind=='MIRROR':return u*(n-1-t)%137
    if kind=='EUCLID':return (83*u//n+(n%27)*u)%137
    if kind in ('SEAM','BRAID'):
        coords=layout()[b][t];rows=[r for r,c in coords];cols=[c for r,c in coords]
        if kind=='SEAM':return (u+7*min(rows)+sum((j+1)*c for j,c in enumerate(cols)))%137
        return (u+9*(max(rows)-min(rows))+sum(rows)+cols[0]-cols[-1])%137
    if kind=='PALINDROME':return min(u,n-1-t)
    return u
@lru_cache(None)
def layout():
    # Only Stage2 and its later frozen calls may make this read. Synthetic
    # Stage1 does not invoke geometry before MARATHON1228 is pushed.
    p=G/'inputs/physical_layout.json'
    assert p.exists(),'LAYOUT_NOT_YET_ADMITTED'
    return read(p)['body_trigram_coordinates']
def context(d,b,t,s):
    h=s//9;p=s//3%3;r=s%3;q=(p+2*r+p*r)%3
    if d['kind']=='HEADER' and t>=49:q=(q+h)%3
    if d['kind']=='BRAID' and t>=49:
        co=layout()[b][t];q=(q+max(x[0] for x in co)-min(x[0] for x in co))%3
    if d['kind']=='PALINDROME' and t>=49 and t-49>L[b]-1-t:q=(-q)%3
    if d['kind']=='FIELD':q=(q+field(t))%3
    return q
def advance(d,b,t,s,a):
    h=s//9
    if d['kind']=='HEADER' and t<49:h=(h+(field(t)+1)*a)%3
    return 9*h+3*(a%3)+(s//3%3)
def emit(d,k,b,t,s,a):return atlas(d['atlas_index'],k,phase(d,b,t))[3*a+context(d,b,t,s)]
def encode(d,k,sigma,pt):
    assert sorted(sigma)==list(range(83));out=[]
    for b,row in enumerate(pt):
        s=0;rr=[]
        for t,a in enumerate(row):
            s=before(d,b,t,s);rr.append(sigma[emit(d,k,b,t,s,a)]);s=advance(d,b,t,s,a)
        out.append(rr)
    return out
def replay(d,k,sigma,pt):
    """Separate scalar state/slot replay; shares only the public full atlas."""
    out=[]
    for b,row in enumerate(pt):
        prev=older=h=0;rr=[]
        for t,a in enumerate(row):
            if t in boundaries(d,b):prev=older=h=0
            q=(prev+2*older+prev*older)%3
            if d['kind']=='HEADER' and t>=49:q=(q+h)%3
            if d['kind']=='BRAID' and t>=49:
                coords=layout()[b][t];q=(q+max(x[0] for x in coords)-min(x[0] for x in coords))%3
            if d['kind']=='PALINDROME' and t>=49 and t-49>L[b]-1-t:q=(-q)%3
            if d['kind']=='FIELD':q=(q+field(t))%3
            rr.append(sigma[atlas(d['atlas_index'],k,phase(d,b,t))[3*a+q]])
            if d['kind']=='HEADER' and t<49:h=(h+(field(t)+1)*a)%3
            older,prev=prev,a%3
        out.append(rr)
    return out
def fixed_sigma(d):
    name=d['name'];mask=[1]*24+[0]*4+[1]*4+[0]*4+[1]*13
    if name=='LITERAL_HEADER_GRAY':
        key=lambda z: (sum((z^(z>>1))*(f+1)**j for j,f in enumerate((2,5,9,20,24)))%89,z)
    elif name=='LITERAL_MASK_FOLD':
        key=lambda z: (sum((j+1)*mask[(z+j)%49] for j in range(49))%83,z)
    elif name=='LITERAL_LENGTH_NEWTON':
        levels=[L[:]]
        while len(levels[-1])>1:levels.append([b-a for a,b in zip(levels[-1],levels[-1][1:])])
        coeff=[r[0] for r in levels]
        key=lambda z:(sum(c*math.comb(z,j) for j,c in enumerate(coeff) if z>=j)%83,z)
    elif name=='LITERAL_END_CRT':key=lambda z:(tuple((z+L[j%9])%p for j,p in enumerate((2,3,5,7))),z)
    else:raise ValueError(name)
    return sorted(range(83),key=key)
def draw(seed,d):
    if d['route']=='c':return 0,fixed_sigma(d)
    rng=random.Random(seed);return rng.randrange(16),rng.sample(range(83),83)
def quotient_read(d,ct):
    sig=fixed_sigma(d);inv={g:z for z,g in enumerate(sig)};pt=[];bad=[]
    for b,row in enumerate(ct):
        s=0;rr=[]
        for t,g in enumerate(row):
            s=before(d,b,t,s);aa=atlas(d['atlas_index'],0,phase(d,b,t));slot=aa.index(inv[g]);a=min(26,slot//3)
            if slot>=81 or slot%3!=context(d,b,t,s):bad.append([b,t,g,slot])
            rr.append(a);s=advance(d,b,t,s,a)
        pt.append(rr)
    return pt,bad
