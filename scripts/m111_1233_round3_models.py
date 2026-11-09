"""Full-orbit involutions and reversible variable endings, with identity bridges."""
from m111_1233_round2_models import *
NEW_PERSONAS=['inuit kayak seam pattern conservator','whale earwax lamina chemist','medieval marginal gloss collator','ceramic kiln atmosphere controller']
def designs3():
    out=[]
    for bridge in BRIDGES:
        for extra,kind in ((0,'ENDING1'),(5,'ENDING2'),(25,'WORD_EVENT')):
            i=len(out);out.append(dict(name='CHAIN_'+bridge+'_E'+str(extra)+'_'+kind,index=i,kind=kind,bridge=bridge,extra=extra,density=27,new=extra==0,persona=NEW_PERSONAS[i//3],route='b'if kind.startswith('ENDING')else'c',keys=list(range(16)),mechanical_bits=4,naming_bits=math.lgamma(84)/math.log(2),total_bits=4+math.lgamma(84)/math.log(2),mechanism='Three overlapping outside transpositions connect the complete83site action graph. Identity-word source bridges permit exact mask rejoins and the one literal span without clock resets. '+('The last '+kind[-1]+' letter(s) of every latent word change by a body-role/key shift; spaces and stems stay fixed.'if kind.startswith('ENDING')else'A word-event inner relabelling changes surface text while the copied inner action word repeats.'),copy_origin='Repeat the latent action word before outer right-composition. Independent occurrence transports are arbitrary noncommuting permutations; surface copies need not be literal.',source='The same disclosed artificial identity-word/latent-copy source grammar, with fresh public-book offsets. This is not unedited prose.',framing='No clock resets. Dropc0, nine1027cells. Inner layer identity before49; body roles fixed as in initial freeze.'))
    return out
@lru_cache(None)
def action3(extra,k,triples=False):
    out=[]
    for z in range(27):
        site=(z+k)%27;perm=list(range(83));cycles=[]
        def outside(x):return 27+(x+k)%56
        if z in (23,25):
            if triples:cycles.append([site,outside(z),outside(z+19)])
        else:
            cycles.append([site,outside(z)])
            used={outside(z)}
            for a,b in ((outside(z+1),outside(z+28)),(outside(z+2),outside(z+31)),(outside(z+3),outside(z+35))):
                assert a!=b and a not in used and b not in used;cycles.append([a,b]);used|={a,b}
            rem=[outside(z+j+3)for j in range(56)if outside(z+j+3)not in used]
            for j in range(min(extra,len(rem)//2)):cycles.append([rem[j],rem[-j-1]])
        for cy in cycles:
            for j,x in enumerate(cy):perm[x]=cy[(j+1)%len(cy)]
        assert sorted(perm)==list(range(83));out.append((site,tuple(perm),tuple(tuple(c)for c in cycles)))
    return tuple(out)
def transform3(d,k,z,lang='EN',inverse=False):
    if d['kind']=='WORD_EVENT':return transform(d,k,z,lang,inverse)
    n=int(d['kind'][-1]);out=[]
    for b,row in enumerate(z):
        rr=row.copy();shift=(k+1)*ROLES[b]%26
        if inverse:shift=-shift
        t=49
        while t<len(row):
            if row[t]==26:t+=1;continue
            end=t
            while end<len(row)and row[end]!=26:end+=1
            for j in range(max(t,end-n),end):rr[j]=(row[j]+shift)%26
            t=end
        out.append(rr)
    return out
def encode3(d,k,sig,z):
    aa=action3(d['extra'],k,d['bridge'].startswith('TRIPLE'));out=[]
    for row in z:
        h=list(sig);rr=[]
        for a in row:
            site,_,cycles=aa[a];rr.append(h[site])
            for cy in cycles:
                v=h[cy[0]]
                for x,y in zip(cy,cy[1:]):h[x]=h[y]
                h[cy[-1]]=v
        out.append(rr)
    return out
def replay3(d,k,sig,p,lang='EN'):
    z=transform3(d,k,p,lang,True);aa=action3(d['extra'],k,d['bridge'].startswith('TRIPLE'));out=[]
    for row in z:
        h=list(sig);rr=[]
        for a in row:
            site,perm,_=aa[a];rr.append(h[site]);h=[h[perm[x]]for x in range(83)]
        out.append(rr)
    return out
def source3(d,lang,seed,tied=True,iid=False):
    shadow=dict(d,kind='WORD_EVENT');p=source2(shadow,lang,seed,tied)
    if iid:
        owner,fixed,neq,issues=grammar(d['bridge'],tied);assert not issues;adj=collections.defaultdict(set);r=random.Random(seed)
        for a,b in neq:adj[a].add(b);adj[b].add(a)
        vals={x:r.choice([v for v in range(27)if v not in (23,25)])for x in set(owner.values())};vals.update(fixed)
        for x in sorted(adj):
            if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=r.choice([v for v in range(27)if v not in (23,25)and all(v!=vals[y]for y in adj[x])])
        assert all(vals[a]!=vals[b]for a,b in neq);p['latent']=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];p['source']=[dict(iid_structural_witness=True)]
    p['plaintext']=transform3(d,p['key'],p['latent'],lang);assert transform3(d,p['key'],p['plaintext'],lang,True)==p['latent'];return p
def variable_cells(d,z):
    if not d['kind'].startswith('ENDING'):return []
    out=[];n=int(d['kind'][-1])
    for b,row in enumerate(z):
        for t in range(49,len(row)):
            if row[t]!=26 and (t+1==len(row)or row[t+1]==26):out.extend([[b,j]for j in range(max(49,t-n+1),t+1)if row[j]!=26])
    return out
