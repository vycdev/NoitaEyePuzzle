"""Reference-field puzzle codes, unrelated to the late Klein action system.

The visible reference field is public packet framing, not hidden key material.
It repeats equality patterns by an explicit graph-colouring grammar. Remaining
cells carry unedited natural prose through seeded 27-of-83 stencils. The field
is consumed verbatim by a decoder; it is never fitted or counted as plaintext.
"""
from m113_1243_dcommon import *
from functools import lru_cache
PERSONAS=['dendrochronological frost-scar microscopist','superconducting vortex-pinning physicist','medieval quire-collation conservator','acoustic impedance inversion seismologist','fungal heterokaryon ecologist','origami crease-rigidity analyst','railway token-interlocking historian','ceramic glaze-crazing conservator']
SPECS=[
 ('REF_CHAIN',False,'Per-cell random reader with preceding-glyph feedback; explicit reference-field framing is the new twist on prior seeded readers.'),
 ('ROW_COMB',True,'Body row ordinal and within-row comb feed two hash lanes, with graph-reference redundancy outside the payload.'),
 ('PAIR_FOLD',False,'An invertible mod27 two-letter fold precedes a graph-reference stencil; explicit new framing of the prior digraph primitive.'),
 ('CHECKER_SYNDROME',True,'Two terminal payload cells carry unweighted and checker-weighted source syndromes; copy redundancy is carried separately.'),
 ('FOUR_MOMENTS',True,'Four independent terminal mod27 moments constrain the otherwise scrambled payload cells, without copied plaintext.'),
 ('LAG_DIFFERENCE',False,'First differences of natural source ranks drive a lagged reader; new reference-field composition of established feedback.'),
 ('TWO_RAIL_LATCH',True,'Alternating payload rails exchange their reader state only at body boundaries; neither rail is a deck action.'),
 ('TRIANGLE_QUAD',False,'Unitriangular three-letter mixing and a quadratic position clock; new reference-field framing of prior triangular mixes.'),
 ('WORD_FENCE',False,'A word-boundary flag selects successive readers; extension of lexical clocks with explicit public copy redundancy.'),
 ('CRC_ROW',True,'A CRC16 of decoded source and the body-row coordinate jointly select readers; four terminal base27 digits check the CRC.'),
 ('LENGTH_WEAVE',False,'Body lengths deterministically interleave the payload reading order; new reference-field variant of existing end/length clocks.'),
 ('REVERSE_END_CHECK',True,'Reverse chronological payload reading with a two-digit end syndrome, independent of the graph-reference symbols.'),
]
def designs():
    return [dict(name='X_'+n,index=i,recipe=i,persona=PERSONAS[i%8],new=new,description=desc,bits=16,count=1<<16,first=0,checks=checks(i),mechanical_plus_naming_bits=16,mechanical_naming_split='One joint integer seed; every reader and naming choice follows it. No independent output permutation, orientation, word key or source prior is fitted.',alias_rule='Mixed-radix partial Lehmer unranking at the first payload cell gives a distinct ordered 27-symbol reader for every integer key; all 27 first plaintext letters are legal. Thus all-text key aliases are trivial, proved for each public field; no plaintext-specific uniqueness claim.',copy_origin='Public reference-field graph replicates the equality partition of every actual S3 window, including overlaps, with separate glyph maps in each occurrence. These symbols are redundant framing, not assumed copied plaintext. No fixed per-body transport, clock reset, letter action, Klein bridge, TC/K0 or continuing-transport host.',prediction='Among the first 12 cells outside first49, S3 windows, entry cells and protected neighbours, each glyph must belong to its causal keyed 27-of-83 reader. Same visible reference field gives the same readers on Eye, parents and new shuffles. Terminal checks additionally constrain full decodes.',route='Complete integer enumeration; root stops after 12 payload cells and returns no text; full decoder visits all cells and every key, retaining every legal complete text.',root_cells=12,cap_seconds=180,gate_rule='Two development pilot successes, then at least3/4 held-back natural-prose plants >=98% correct with every residual certified by legal exact re-encryption; matched protected-shuffle and legal random-source nulls must yield no readable text. All outputs sealed and pushed before evaluator answers are read.',framing='Drop public c0, nine1027glyph bodies. Visible reference symbols are read verbatim and not plaintext. One natural prose character per other payload cell, less the declared terminal check cells. Reduced source capacity is explicit, not a1027-character recovery claim.')for i,(n,new,desc)in enumerate(SPECS)]
def checks(i):return 2 if i in(3,11)else 4 if i in(4,9)else 0
class DSU:
    def __init__(self):self.p={}
    def find(self,x):
        x=tuple(x);self.p.setdefault(x,x)
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
@lru_cache(None)
def skeleton():return read(G/'pins/SKELETON1225.json')
@lru_cache(None)
def forks():
    x=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');ns=x['names']
    return {(ns.index(q['a']),ns.index(q['b'])):q['length']for q in x['pairwise_common_prefix']}
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
ENTRY=[86,89,92,50,52,54,56,58,60]
PAIRS=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2))
CELLS=[(b,t)for b,n in enumerate(L)for t in range(n)]
@lru_cache(None)
def protected():
    s={(b,t)for b,n in enumerate(L)for t in range(49)}
    for w in skeleton()['windows']:
        for b,t,n in ((w['i'],w['start'],w['length']),(w['j'],w['other_start'],w['length'])):
            s.update((b,u)for u in range(max(0,t-1),min(L[b],t+n+1)))
    for b,t in enumerate(ENTRY):s.update((b,u)for u in range(t-1,t+2))
    return frozenset(s)
@lru_cache(None)
def data_cells(recipe):
    q=[c for c in CELLS if c not in protected()]
    if recipe==10:q=sorted(q,key=lambda c:(c[1]*137//L[c[0]],c[0],c[1]))
    if recipe==11:q=q[::-1]
    return tuple(q)
def rootR(ct):
    for(a,b),f in forks().items():
        for t in range(f):
            if ct[a][t]!=ct[b][t]:return dict(status='REJECTS',certificate=dict(law='COMMON_PREFIX',cells=[[a,t],[b,t]],glyphs=[ct[a][t],ct[b][t]]))
        if ct[a][f]==ct[b][f]:return dict(status='REJECTS',certificate=dict(law='FIRST_FORK',cell=[b,f],other=[a,f],glyph=ct[a][f]))
    for t,want in enumerate(MASK):
        if (ct[0][t]==ct[1][t])!=want:return dict(status='REJECTS',certificate=dict(law='MASK',cell=[1,t],other=[0,t],expected_equal=want,glyphs=[ct[0][t],ct[1][t]]))
    for b,row in enumerate(ct):
        for t in range(1,len(row)):
            if row[t]==row[t-1]:return dict(status='REJECTS',certificate=dict(law='NO_DOUBLES',cell=[b,t],other=[b,t-1],glyph=row[t]))
    for a,b in skeleton().get('mask_edges',[]):
        if ct[a[0]][a[1]]!=ct[b[0]][b[1]]:return dict(status='REJECTS',certificate=dict(law='EXPANDED_MASK',cells=[a,b]))
    return dict(status='SURVIVES',necessary_only=True)
def rootS3(ct):
    r=rootR(ct)
    if r['status']!='SURVIVES':return r
    for w in skeleton()['windows']:
        a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']]
        if pattern(a)!=pattern(b):
            u,v=next((u,v)for v in range(len(a))for u in range(v)if(a[u]==a[v])!=(b[u]==b[v]))
            return dict(status='REJECTS',certificate=dict(law='S3_PATTERN',window=w['clause'],offsets=[u,v],source=[a[u],a[v]],target=[b[u],b[v]],cell=[w['j'],w['other_start']+v]))
        if a==b:return dict(status='REJECTS',certificate=dict(law='WHOLE_SPAN_NONLITERAL',window=w['clause'],cell=[w['j'],w['other_start']]))
    for a,b in PAIRS:
        want=(a,b)==(5,7)
        if (ct[a][ENTRY[a]]==ct[b][ENTRY[b]])!=want:return dict(status='REJECTS',certificate=dict(law='ENTRY_COMPARISON',cells=[[a,ENTRY[a]],[b,ENTRY[b]]],expected_equal=want,cell=[b,ENTRY[b]]))
    return dict(status='SURVIVES',necessary_only=True)
def header(seed):
    """Fresh equality-graph reference field, not a fixed transport table.

    First draw source-class colours solely to select the equality partitions.
    Then discard source colours and independently colour the resulting glyph
    equality/disequality graph. Parallel window maps need not extend alike.
    """
    rng=random.Random(str(seed)+':public_reference')
    for attempt in range(500):
        src=DSU()
        for cl in skeleton()['classes']:
            for c in cl[1:]:src.join(cl[0],c)
        sn={c:src.find(c)for c in CELLS};sa=collections.defaultdict(set)
        for b,n in enumerate(L):
            for t in range(1,n):
                x,y=sn[b,t-1],sn[b,t]
                if x!=y:sa[x].add(y);sa[y].add(x)
        for(a,b),f in forks().items():sa[sn[a,f]].add(sn[b,f]);sa[sn[b,f]].add(sn[a,f])
        for t,e in enumerate(MASK):
            if not e:sa[sn[0,t]].add(sn[1,t]);sa[sn[1,t]].add(sn[0,t])
        sv={}
        for x in sorted(set(sn.values())):
            av=[v for v in range(83)if v not in {sv[y]for y in sa[x]if y in sv}];sv[x]=rng.choice(av)
        ds=DSU()
        for(a,b),f in forks().items():
            for t in range(f):ds.join((a,t),(b,t))
        for t,e in enumerate(MASK):
            if e:ds.join((0,t),(1,t))
        for a,b in skeleton().get('mask_edges',[]):ds.join(a,b)
        ds.join((5,54),(7,58));ineq=[]
        for w in skeleton()['windows']:
            for b,t in ((w['i'],w['start']),(w['j'],w['other_start'])):
                groups=collections.defaultdict(list)
                for u in range(w['length']):groups[sv[sn[b,t+u]]].append((b,t+u))
                reps=[]
                for cs in groups.values():
                    for c in cs[1:]:ds.join(cs[0],c)
                    reps.append(cs[0])
                ineq.extend(itertools.combinations(reps,2))
        for b,n in enumerate(L):
            ineq += [((b,t-1),(b,t))for t in range(1,n)if(b,t-1)in protected()and(b,t)in protected()]
        ineq += [((a,f),(b,f))for(a,b),f in forks().items()]
        ineq += [((0,t),(1,t))for t,e in enumerate(MASK)if not e]
        ineq += [((a,ENTRY[a]),(b,ENTRY[b]))for a,b in PAIRS if(a,b)!=(5,7)]
        for w in skeleton()['windows']:
            pair=next((((w['i'],w['start']+u),(w['j'],w['other_start']+u))for u in range(w['length'])if ds.find((w['i'],w['start']+u))!=ds.find((w['j'],w['other_start']+u))),None)
            if pair is None:break
            ineq.append(pair)
        else:
            own={c:ds.find(c)for c in protected()};adj=collections.defaultdict(set);bad=False
            for a,b in ineq:
                a,b=ds.find(a),ds.find(b)
                if a==b:bad=True;break
                adj[a].add(b);adj[b].add(a)
            if bad:continue
            vals={};counts=[0]*83
            for x in sorted(set(own.values()),key=lambda x:(-len(adj[x]),x)):
                used={vals[y]for y in adj[x]if y in vals};av=[v for v in range(83)if v not in used]
                if not av:bad=True;break
                low=min(counts[v]for v in av);v=rng.choice([v for v in av if counts[v]<=low+2]);vals[x]=v;counts[v]+=1
            if bad:continue
            ct=[[0]*n for n in L]
            for c,x in own.items():ct[c[0]][c[1]]=vals[x]
            return ct,dict(draws=attempt+1,protected=len(protected()),nonce='Visible reference-field glyphs only, no hidden per-window table or fitted randomness.',source_partition_seed=seed)
    raise RuntimeError('REFERENCE_FIELD_500_DRAW_LIMIT')
@lru_cache(None)
def hash_cells():
    s={(b,t)for b,n in enumerate(L)for t in range(49)}
    for w in skeleton()['windows']:
        s.update((w['i'],u)for u in range(w['start'],w['end']))
        s.update((w['j'],u)for u in range(w['other_start'],w['other_end']))
    return frozenset(s)
MASK64=(1<<64)-1
def mix(x):
    x=(x+0x9e3779b97f4a7c15)&MASK64;x=((x^(x>>30))*0xbf58476d1ce4e5b9)&MASK64;x=((x^(x>>27))*0x94d049bb133111eb)&MASK64
    return x^(x>>31)
def nonce(ct,recipe):
    h=mix(0x1243000000000000+recipe)
    for b,t in sorted(hash_cells()):h=mix(h^((b*137+t)*83+ct[b][t]))
    return h
def base_order(ct,recipe):
    h=nonce(ct,recipe);out=list(range(83));s=h
    for j in range(82,0,-1):s=mix(s);u=s%(j+1);out[j],out[u]=out[u],out[j]
    return h,out
def reader(recipe,key,h,base,i,b,t,a,z,known,ct):
    excluded={ct[b][v]for v in(t-1,t+1)if 0<=v<L[b]and(b,v)in known}
    if i==0:
        pool=[v for v in base if v not in excluded];out=[];rank=key
        for _ in range(27):u=rank%len(pool);rank//=len(pool);out.append(pool.pop(u))
        assert rank==0,'KEY_SPACE_EXCEEDS_FIRST_READER_INJECTIVITY'
        return out
    if recipe==0:q=a
    elif recipe==1:q=((t//9)<<48)^(a+3*z)^(b<<32)
    elif recipe==2:q=(a^(z<<1))
    elif recipe==3:q=a+z*(i+1)
    elif recipe==4:q=a*a+z+i*i*i
    elif recipe==5:q=a^(z>>7)
    elif recipe==6:q=a if i%2 else z
    elif recipe==7:q=a+(i+1)*(i+1)+27*z
    elif recipe==8:q=(a&1)*0x123456789abcdef+z
    elif recipe==9:q=(a&65535)^((t//9)<<32)^z
    elif recipe==10:q=L[b]*0x100000001+t*137+z
    else:q=a^z^(sum(L)-i)
    s=mix(h^mix(key+0x731)^mix(i+17*b+131*t)^mix(q&MASK64));pool=[v for v in range(83)if v not in excluded]
    for j in range(len(pool)-1,0,-1):s=mix(s);u=s%(j+1);pool[j],pool[u]=pool[u],pool[j]
    return pool[:27]
def update(recipe,a,z,p,g,i,b,t):
    if recipe==6:
        if i%2:a=mix(a^g^(p<<9))
        else:z=mix(z^g^(p<<9))
        if t==L[b]-1:a,z=z,a
        return a,z
    if recipe==8:return int(p==26),(z+1 if p!=26 else 0)&MASK64
    if recipe in(9,11):
        a^=p
        for _ in range(8):a=((a>>1)^ (0xA001 if a&1 else 0))&65535
        return a,(z+p*(i+1))&MASK64
    return mix(a^((p+1)*83+g+i)),mix(z+(p+1)*(i+1)+g)
def transform(p,recipe,inverse=False):
    out=list(p)
    if recipe==2:
        for i in range(0,len(p)-1,2):
            x,y=p[i:i+2];out[i:i+2]=[(2*x-y)%27,(y-x)%27]if inverse else[(x+y)%27,(x+2*y)%27]
    if recipe==7:
        for i in range(0,len(p)-2,3):
            x,y,z=p[i:i+3];out[i:i+3]=[(x-y+z)%27,(y-z)%27,z]if inverse else[(x+y)%27,(y+z)%27,z]
    if recipe==5:
        prev=0
        for i,v in enumerate(p):out[i]=(v+prev)%27 if inverse else(v-prev)%27;prev=out[i]if inverse else v
    return out
def checkdigits(p,recipe):
    if not checks(recipe):return []
    if recipe in(3,11):return [sum(p)%27,sum((i+1)*v for i,v in enumerate(p))%27]
    if recipe==4:return[sum(pow(i+1,j,27)*v for i,v in enumerate(p))%27 for j in range(4)]
    c=0xffff
    for v in p:
        c^=v
        for _ in range(8):c=(c>>1)^(0xa001 if c&1 else 0)
    return[(c//27**j)%27 for j in range(4)]
def encode(recipe,key,p,ct):
    ct=[r.copy()for r in ct];q=transform(p,recipe);q+=checkdigits(q,recipe);cells=data_cells(recipe);assert len(q)==len(cells)
    h,base=base_order(ct,recipe);a=h;z=mix(h);known=set(protected())
    for i,((b,t),v)in enumerate(zip(cells,q)):
        tab=reader(recipe,key,h,base,i,b,t,a,z,known,ct);g=tab[v];ct[b][t]=g;known.add((b,t));a,z=update(recipe,a,z,v,g,i,b,t)
    return ct
def decode(recipe,key,ct,limit=None):
    h,base=base_order(ct,recipe);a=h;z=mix(h);known=set(protected());q=[]
    for i,(b,t)in enumerate(data_cells(recipe)):
        if limit is not None and i==limit:return dict(status='ROOT_SURVIVES',key=key)
        tab=reader(recipe,key,h,base,i,b,t,a,z,known,ct);g=ct[b][t]
        if g not in tab:return dict(status='REJECTS',cell=[b,t],ordinal=i,law='READER_27_OF_83',key=key)
        v=tab.index(g);q.append(v);known.add((b,t));a,z=update(recipe,a,z,v,g,i,b,t)
    n=checks(recipe);payload=q[:-n]if n else q
    if n and q[-n:]!=checkdigits(payload,recipe):return dict(status='REJECTS',cell=list(data_cells(recipe)[-n]),law='TERMINAL_CHECK',key=key)
    return dict(status='LEGAL',key=key,plaintext=transform(payload,recipe,True))
def shuffle(ct,seed):
    r=random.Random(seed);q=[row.copy()for row in ct];moves=[]
    for _ in range(10000):
        b=r.randrange(9);av=[t for t in range(L[b])if(b,t)not in protected()]
        if len(av)<2:continue
        u,v=r.sample(av,2)
        if q[b][u]==q[b][v]:continue
        q[b][u],q[b][v]=q[b][v],q[b][u]
        if any(q[b][t]==q[b][t-1]for t in range(1,L[b])):q[b][u],q[b][v]=q[b][v],q[b][u]
        else:moves.append([b,u,v])
        if len(moves)>=64 and sum(x!=y for a,b in zip(ct,q)for x,y in zip(a,b))>=30:break
    assert sum(x!=y for a,b in zip(ct,q)for x,y in zip(a,b))>=30
    assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,q))
    assert all(ct[b][t]==q[b][t]for b,t in protected())
    return q,dict(seed=seed,moves=moves,changed=sum(x!=y for a,b in zip(ct,q)for x,y in zip(a,b)))

def actual_S3(ct):
    for w in read(G/'pins/ORIGINAL_S3.json')['windows']:
        a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']]
        if pattern(a)!=pattern(b)or a==b:return dict(status='REJECTS',window=w['clause'],pattern=pattern(a)==pattern(b),nonliteral=a!=b)
    return dict(status='SURVIVES')
