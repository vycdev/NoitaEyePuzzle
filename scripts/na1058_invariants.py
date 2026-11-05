"""Single framed-input invariant computation, certificates and frozen matched nulls."""
from na1058_nulls import *
def discover(cipher):
    lib=C.CDLL(str(G/'core.dylib'));lib.discover.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
    hs=(Hit*4096)();n=lib.discover(arr(sum(cipher,[])),hs,4096);assert 0<=n<4096
    rows=[]
    for h in hs[:n]:
        z={k:getattr(h,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']}
        z['arrows']=[(a,int(b)) for a,b in enumerate(h.f) if b>=0];rows.append(z)
    return rows
def special(h):return (h['i'],h['j'],h['s'],h['u'],h['n']) in [(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)]
def map_stats(f):
    f=dict(f);nodes=set(f)|set(f.values());seen=set();cycles=[];paths=[]
    for root in sorted(set(f)-set(f.values())):
        path=[root]
        while path[-1] in f:path.append(f[path[-1]])
        paths.append(path);seen.update(path)
    for root in sorted(nodes-seen):
        if root in seen:continue
        cycle=[root];x=f[root]
        while x!=root:cycle.append(x);x=f[x]
        cycles.append(cycle);seen.update(cycle)
    return dict(domain=len(f),fixed=[a for a,b in f.items() if a==b],
                closed_cycles=cycles,open_paths=paths)
def merged(hits):
    out=[];conflicts=[]
    for key,items in itertools.groupby(sorted(hits,key=lambda h:(h['i'],h['j'],h['d'],h['s'])),key=lambda h:(h['i'],h['j'],h['d'])):
        groups=[]
        for h in items:
            if groups and h['s']<=max(z['t'] for z in groups[-1]):groups[-1].append(h)
            else:groups.append([h])
        for group in groups:
            f={};inv={};bad=[]
            for h in group:
                for a,b in h['arrows']:
                    if a in f and f[a]!=b or b in inv and inv[b]!=a:bad.append([a,b])
                    f[a]=b;inv[b]=a
            z=dict(group[0]);z.update(s=min(h['s'] for h in group),t=max(h['t'] for h in group))
            z.update(u=z['s']+z['d'],v=z['t']+z['d'],n=z['t']-z['s'],arrows=sorted(f.items()),members=[hits.index(h) for h in group],consistent=not bad)
            if bad:conflicts.append(dict(pair=key,arrows=bad))
            out.append(z)
    return out,conflicts
def closures(hits):
    edges=[];adj=collections.defaultdict(list)
    for j,h in enumerate(hits):
        for rev in [False,True]:
            z=dict(a=h['j'] if rev else h['i'],b=h['i'] if rev else h['j'],
                   s=h['u'] if rev else h['s'],t=h['v'] if rev else h['t'],
                   d=-h['d'] if rev else h['d'],code=2*j+int(rev))
            adj[z['a']].append(z);edges.append(z)
    found=[]
    def walk(root,at,used,d,lo,hi,path):
        for e in adj[at]:
            if e['code']==(path[-1]^1):continue
            a=max(lo,e['s']-d);b=min(hi,e['t']-d)
            if a>=b:continue
            if e['b']==root:
                if len(path)+1<=8 and d+e['d']==0 and path[0]<(e['code']^1):
                    found.append(dict(root=root,edges=path+[e['code']],overlap=[a,b]))
            elif len(path)+1<8 and e['b']>root and e['b'] not in used:
                walk(root,e['b'],used|{e['b']},d+e['d'],a,b,path+[e['code']])
    for root in range(9):
        for e in adj[root]:
            if e['b']>root:walk(root,e['b'],{root,e['b']},e['d'],e['s'],e['t'],[e['code']])
    return dict(total=len(found),by_depth=dict(collections.Counter(len(x['edges']) for x in found)),cycles=found)
def facts(hits):
    maps=[dict(h['arrows']) for h in hits];nc=0;defined=0;witness=None
    for x in range(len(hits)):
        for y in range(x):
            if special(hits[x]) and special(hits[y]):continue
            f,g=maps[x],maps[y]
            for a in sorted(f.keys()&g.keys()):
                if g[a] in f and f[a] in g:
                    defined+=1
                    if f[g[a]]!=g[f[a]]:
                        nc+=1
                        if witness is None:witness=dict(maps=[y,x],label=a,orders=[f[g[a]],g[f[a]]])
    parent=list(range(83))
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for f in maps:
        for a,b in f.items():parent[root(b)]=root(a)
    cc=collections.defaultdict(list)
    for a in range(83):cc[root(a)].append(a)
    return dict(passages=len(hits),noncommuting=nc,defined_commutations=defined,noncommuting_witness=witness,
        union_components=sorted(cc.values(),key=lambda v:(-len(v),v)),
        maps=[dict(index=i,**map_stats(h['arrows'])) for i,h in enumerate(hits)],closures=closures(hits))
def words(hits,label):
    p=G/'inputs'/f'{label}_maps.txt'
    with p.open('w') as f:
        f.write(f'83 {len(hits)}\n')
        for h in hits:
            d=dict(h['arrows']);f.write(' '.join(str(d.get(x,-1)) for x in range(83))+'\n')
    result=subprocess.run([str(G/'words'),str(p)],capture_output=True,text=True,check=True,timeout=120)
    out=json.loads(result.stdout);write(G/'outputs'/f'{label}_words.json',out)
    return out
def evaluate(hits,label):
    f=facts(hits);m,bad=merged(hits);mf=facts(m) if not bad else None
    w=words(hits,label);mw=words(m,label+'_merged') if not bad else None
    affine_bad=bool(w['ordinary_certificate']['word'] or w['commutator_certificate']['word'])
    if mw:affine_bad|=bool(mw['ordinary_certificate']['word'] or mw['commutator_certificate']['word'])
    ds=[]
    for i,h in enumerate(hits):
        z=map_stats(h['arrows'])
        # Fixed+moved excludes rotation/identity; >1-arrow open path excludes reflection.
        if z['fixed'] and any(a!=b for a,b in h['arrows']) and any(len(p)>2 for p in z['open_paths']):ds.append(i)
    big=max(map(len,f['union_components']))
    return dict(raw=f,merged=mf,merged_conflicts=bad,words=w,merged_words=mw,
        tests=dict(affine_refuted=affine_bad,dihedral_refuted=bool(ds) or affine_bad,dihedral_bad_maps=ds,
                   orbit42_refuted=big>42,orbit78_refuted=big>78),merged_passages=m)
def main():
    clock('stage1_before_invariant_computation')
    freeze_path=R/'SCREEN_FREEZE1058_V2.json'
    if not freeze_path.exists():freeze_path=R/'SCREEN_FREEZE1058.json'
    freeze=read(freeze_path)
    for p in freeze['code']+[freeze['model'],freeze['detector']]:assert sha(ROOT/p['path'])==p['sha256']
    assert not (R/'EYE_STRUCTURE_ACCESS1058.json').exists(),'SINGLE_STAGE1_MEASUREMENT_ALREADY_STARTED'
    write(R/'EYE_STRUCTURE_ACCESS1058.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(freeze_path)))
    source=None
    for clone in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
        p=clone/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json'
        if p.exists():
            raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
            source=dict(path=str(p),sha256=PACKET_SHA,bytes=len(raw));break
    if source is None:
        p=ROOT/'data/derived/messages.json';raw=p.read_bytes()
        assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
        rows=json.loads(raw)['messages'];rows=rows if isinstance(rows,dict) else {r['name']:r for r in rows}
        ct=[rows[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
        raw=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
        source=dict(path=str(p),normalized_sha256=PACKET_SHA)
    cipher=json.loads(raw)['ciphertext'];assert list(map(len,cipher))==L
    (G/'inputs/eye_structure_packet.json').write_bytes(raw)
    hits=discover(cipher);write(R/'MAPS1058.json',hits)
    parent=evaluate(hits,'eye');parent['packet_facts']=dict(lengths=list(map(len,cipher)),characters=1027,
        labels=len(set(sum(cipher,[]))),adjacent_doubles=sum(a==b for row in cipher for a,b in zip(row,row[1:])))
    write(R/'INVARIANTS1058.json',parent)
    print('PARENT_TESTS',parent['tests'],flush=True)
    nullrows=[]
    for i in range(freeze['nulls']):
        clock('stage1_before_null',index=i)
        child,maps,cert=null(cipher,hits,1058100000+i)
        write(G/'inputs'/f'null_{i}.json',dict(ciphertext=child));write(R/f'NULL_CERT_{i}_1058.json',cert)
        # Frozen original coordinates carry conjugated maps, irrespective of newly detected accidental windows.
        z=evaluate(maps,f'null_{i}');z['certificate']=pin(R/f'NULL_CERT_{i}_1058.json')
        z['newly_detected_passages']=len(discover(child))
        nullrows.append(z)
    write(R/'NULL_SCREEN1058.json',dict(nulls=nullrows,comparison='Same frozen passage coordinates and group predicates; exact common conjugation of protected maps. Newly detected windows only counted descriptively.'))
    rows=[]
    for name in read(R/'MACHINES1058.json')['machines']:
        id=name['id'];test='dihedral_refuted' if id=='DTRI' else 'orbit42_refuted' if id=='S3C7C41' else 'orbit78_refuted' if id=='W13C5' else 'affine_refuted'
        reject=parent['tests'][test]
        rows.append(dict(model=id,predicate=test,eye_refuted=reject,null_refutations=sum(z['tests'][test] for z in nullrows),
                         status='SCREEN_OUT' if reject else 'UNRESOLVED_NO_REALISATION',whole_domain=name['whole_domain']))
    write(R/'SELECTION1058.json',dict(status='NO_QUALIFIER' if all(r['eye_refuted'] for r in rows) else 'UNRESOLVED',models=rows,kept=[],
        closure_scope='All keys and all labellings in each refuted group action, conditional on every frozen detected passage being a copied plaintext span with equal entering context. Not a source-free exclusion of the cipher machine.',
        null_interpretation='Isomorph-preserving nulls conjugate all frozen maps, so every labelling-invariant predicate must agree with its parent. This is an instrument fact, not independent significance or an Eye/null contrast.'))
    write(R/'EYE_STRUCTURE_ACCESS1058.json',dict(status='COMPLETE',source=source,packet_sha256=PACKET_SHA,
        framed_packet_reads=1,eye_key_fits=0,stage5_runs=0,freeze=pin(freeze_path)))
    clock('stage1_complete',status=read(R/'SELECTION1058.json')['status'],models=rows)
    checkpoint('complete frozen invariant screen and matched nulls')
if __name__=='__main__':main()
