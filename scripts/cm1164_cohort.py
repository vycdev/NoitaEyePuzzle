"""Four frozen synthetic designs on the unchanged 1065 joined-prose geometry."""
from cm1164_measure import *
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext','encode'},globals())
defs(ROOT/'scripts/rt1052_physical.py',{'keyspace','encrypt','decode_legal'},globals())
from functools import lru_cache
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
defs(ROOT/'scripts/m82_1061_models.py',{'action'},globals())
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def keydraw(family,seed,index):
    r=random.Random(seed);reset=list(range(83));r.shuffle(reset);bank=[3*a for a in range(27)]
    if family=='C1':
        shifts=[r.choice([s for s in range(83) if bank[a] not in {(x+s)%83 for x in bank}]) for a in range(27)]
        actions=[[(x+s)%83 for x in range(83)] for s in shifts]
        return dict(family=family,reset=reset,bank=bank,actions=actions,shifts=shifts)
    if family=='C2':
        pairs=[(u,v) for u in range(1,83) for v in range(1,83) if u!=v and pow(u,41,83)==pow(v,41,83)]
        return dict(family=family,keys=[[*r.choice(pairs),r.randrange(83)] for _ in range(17)])
    if family=='N1':return dict(family=family,w=[r.randrange(27),r.randrange(27),0,0],q=reset)
    kind='RAIL3' if index%2==0 else 'SD_SWAP';k=[r.randrange(27),r.randrange(25 if kind=='RAIL3' else 27),r.randrange(83)]
    return dict(family=family,kind=kind,recipe_key=k,reset=reset,bank=bank,actions=[action(kind,k,a) for a in range(27)])
def emit(k,pt):
    if k['family']=='N1':return encrypt(k['w'],k['q'],pt,27)
    if k['family']=='C2':
        out=[]
        for b,row in enumerate(pt):
            cr=[]
            for t,a in enumerate(row):
                j=(t if t<49 else t-ALIGN[b])%17;u,v,w=k['keys'][j];x=pow(a+1,5,83);z=((u if pow(x,41,83) in (0,1) else v)*x+w)%83
                cr.append(z if t<49 else (z+7*b)%83)
            out.append(cr)
        return out
    return encode(k['actions'],k['bank'],k['reset'],pt)[0]
def independent_emit(k,pt):
    if k['family']=='N1':
        ct=emit(k,pt);assert decode_legal(k['w'],k['q'],ct,[[] for _ in ct],27)==pt;return ct
    if k['family']=='C2':
        out=[];residues={x*x%83 for x in range(83)}
        for b,row in enumerate(pt):
            cr=[]
            for t,a in enumerate(row):
                phase=(t if t<49 else t-ALIGN[b])%17;u,v,w=k['keys'][phase];x=pow(a+1,5,83);z=((u if x in residues else v)*x+w+ (7*b if t>=49 else 0))%83;cr.append(z)
            out.append(cr)
        return out
    # Track card positions, independently of the deck-pull emitter.
    iv=[]
    for ac in k['actions']:
        inv=[0]*83
        for x,y in enumerate(ac):inv[y]=x
        iv.append(inv)
    out=[]
    for row in pt:
        positions=[0]*83
        for x,g in enumerate(k['reset']):positions[g]=x
        cr=[]
        for a in row:
            cr.append(positions.index(k['bank'][a]));positions=[iv[a][x] for x in positions]
        out.append(cr)
    return out
def packet(family,index):
    fi=['C1','C2','N1','N2'].index(family);seed=1164200000+8*fi+index
    book=read(R/'SOURCES1164.json')['books'][index];corpus=(ROOT/book['normalized']['path']).read_text()
    pt,windows=plaintext(seed,corpus);key=keydraw(family,seed+100000,index);ct=emit(key,pt);assert ct==independent_emit(key,pt)
    assert list(map(len,ct))==L and all(lcp(pt[i],pt[j])==opening(i,j) for i,j in itertools.combinations(range(9),2))
    assert all(pt[i][s:s+n]==pt[j][u:u+n] for i,s,j,u,n in COPIES)
    return dict(family=family,index=index,seed=seed,key_seed=seed+100000,book=book['book'],key=key,plaintext=pt,ciphertext=ct,windows=windows)
def run(family,index):
    x=packet(family,index);ms,detail=measure(x['ciphertext']);p=G/f'cohort/{family}_{index}.json';write(p,x|dict(measures=ms,detector=detail))
    # Known copy-core maps are independent controls, not the ciphertext-only trim rule.
    true=[]
    for i,s,j,u,n in COPIES:
        f=dict(zip(x['ciphertext'][i][s:s+n],x['ciphertext'][j][u:u+n]))
        pairs=list(zip(x['ciphertext'][i][s:s+n],x['ciphertext'][j][u:u+n]));assert all(f[a]==b for a,b in pairs) and len(f)==len(set(f.values()))
        true.append(dict(arrows=list(map(list,f.items()))))
    z=COUNT_NS['count'](true)
    if family in ('C1','C2'):assert z['failures']==0
    out={k:x[k] for k in ('family','index','seed','key_seed','book')}|dict(metrics=ms,artifact=pin(p),true_core_failed=z['failures'],true_core_defined=z['comparisons'],source_redraws_on_detector_outcome=0)
    write(G/f'cohort/{family}_{index}_row.json',out);print(json.dumps(out),flush=True);return out
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
