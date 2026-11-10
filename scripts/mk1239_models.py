"""Twelve completely specified short namings on the corrected Klein host."""
from mk1239_common import *
PERSONAS=['phononic band-gap tile assembler','lacrimal film optical metrologist','glacial erratic provenance mapper','coelacanth scale annulus analyst','tide-pool salinity microprobe maker','bacteriophage capsid seam cartographer','prehistoric flint refit conservator','cephalopod chromatophore wave modeller']
RECIPES=[('AFFINE83',6806,False,'Affine mod83 naming; extension on corrected copy-making host.'),('QUADRATIC_RANK',6806,False,'Stable quadratic-residue ranking with exact site-index tie break; extension.'),('FOURPILE_RESIDUE',6806,False,'Four-pile residue deal, stable duplicate removal and full leftover fill; extension.'),('SPLITMIX_FY20',1048576,False,'Seeded SplitMix64 Fisher-Yates naming; extension on corrected S3 host.'),('CRT711_SEAM',65536,True,'Two-residue seam ordering (mod7,mod11), with keyed mod83 tertiary phase.'),('MORSE_REVERSE',65536,True,'Thue-Morse parity of key-xor expanded site, then reversed seven-bit coordinate ordering.'),('CUBIC_CHIRP83',6889,True,'Two-parameter cubic-chirp residue ordering, with a site-index tie break.'),('LFSR23_ORBIT',65536,True,'Twenty-three-bit feedback-orbit priority ordering initialized by a paid16bit seed.'),('EUCLID_TWO_RHYTHMS',6724,True,'Joint two balanced83step rhythm bits and keyed phase determine output order.'),('FIBONACCI_REFITS',65536,True,'Fixed83step Fibonacci refit sequence swaps sites selected by the paid16bit offset bits.'),('RATIONAL_GRAINS',65536,True,'Two rational residue grains mod257 and263 form a lexicographic output order.'),('FOLDING_SELVES',65536,True,'Seven keyed fold/deal stages with paid cuts and direction bits.')]
def designs():
    return [dict(name=n,index=i,recipe=i,count=count,first=0,law=0,kind='ENDING1',new=new,persona=PERSONAS[i%8],mechanical_bits=0,naming_bits_upper=math.log2(count),total_bits_upper=math.log2(count),description=desc,copy_origin='Inherited corrected1233: emit H[z], then H<-H composed with A[z]. Equal inner action words give a fixed bijection throughout actual S3 windows. Neutral prefix-product equality explains the one literal anchor; no resets, entrance charts, old aligned copies, or free naming.',gate_source='Unedited normalized natural prose, independently sampled bodies, to prove recovery on the full cipher domain. Synthetic admission alone uses disclosed ties and neutral-word source edits. Search is the same exhaustive physical decoder for every input and never assumes copies.',alias_rule='Complete parameter enumeration. Distinct permutation aliases are counted exactly in development; paid bits use the conservative parameter-count upper bound, never omit hidden naming entropy.',cost_rule='Measured full-key physical membership scan, <=2700 seconds/packet on at most2workers. Reject above44paidbits or above cost budget; no Eye access.',complete_search='Every integer key in [first,first+count), no score pruning. Invert exact chronological deck and reject only a non-reader site. Return every physical full-packet candidate; report source-root consistency separately.') for i,(n,count,new,desc) in enumerate(RECIPES)]
def render(d,z,inverse=False):return transform3(d,0,z,'EN',inverse)
@lru_cache(None)
def bookdata(role,lang):
    return [(b['book'],(ROOT/b['body']['path']).read_text()) for b in read(R/'SOURCES1239.json')['books'] if b['role']==role and b['language']==lang]
def natural(role,lang,seed,book_index=None):
    r=random.Random(str(seed)+':prose');data=bookdata(role,lang);rows=[];prov=[]
    for n in L:
        bid,s=data[book_index%len(data)] if book_index is not None else r.choice(data)
        # Start inside the prose body, away from page headings. No edits after sampling.
        off=r.randrange(max(100,len(s)//20),len(s)-n);rows.append([ABC.index(c) for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off))
    return rows,prov
def source(d,seed,lang='EN',iid=False):
    base,prov=natural('development',lang,seed);owner,fixed,neq,issues=late_grammar(True);assert not issues;r=random.Random(str(seed)+':classes');vals={x:r.randrange(27) if iid else base[x[0]][x[1]] for x in set(owner.values())};vals.update(fixed);adj=collections.defaultdict(set)
    for a,b in neq:adj[a].add(b);adj[b].add(a)
    for x in sorted(adj):
        if x not in fixed and any(vals[x]==vals[y] for y in adj[x]):vals[x]=r.choice([v for v in range(27) if all(v!=vals[y] for y in adj[x])])
    assert all(vals[a]!=vals[b] for a,b in neq);z=[[vals[owner[b,t]] for t in range(n)] for b,n in enumerate(L)]
    return dict(latent=z,plaintext=render(d,z),source=prov,seed=seed,prior='Disclosed artificial copy ties, mask and neutral prefix products on natural base windows; not unedited prose.')
def encode(d,sigma,p):return bridge_encode(d,sigma,render(d,p,True))
def independent_decode(d,sigma,ct):
    out=[];aa=bridge_actions(d['law'])
    for row in ct:
        h=list(sigma);zz=[]
        for c in row:
            hits=[z for z in range(27) if h[z]==c]
            if not hits:return None
            z=hits[0];zz.append(z);h=[h[aa[z][1][x]] for x in range(83)]
        out.append(zz)
    return render(d,out)
@lru_cache(None)
def tablebytes(name):return (G/'outputs'/(name+'.namings.bin')).read_bytes()
def sigma(d,k):
    if (G/'outputs'/(d['name']+'.namings.bin')).exists():return list(tablebytes(d['name'])[83*k:83*(k+1)])
    path=G/'tmp'/('sigma_'+str(d['recipe'])+'_'+str(k)+'.bin');subprocess.run([str(G/'decoder'),'table',str(d['recipe']),str(k),'1',str(path)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);s=list(path.read_bytes());path.unlink();return s
def ctfile(path,ct):path.write_text('9\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row)) for row in ct)+'\n')
def scan(d,ct,label,count=None,first=None):
    clock('scan:'+label);disk('before:'+label);inp=G/'inputs'/(label+'.txt');out=G/'outputs'/(label+'.txt');ctfile(inp,ct);n=d['count'] if count is None else count;a=d['first'] if first is None else first;t=time.monotonic()
    with out.with_suffix('.stderr').open('w') as log:
        p=subprocess.Popen([str(G/'decoder'),'scan',str(d['recipe']),str(a),str(n),str(out),str(d['law']),str(inp)],stderr=log)
        try:
            while True:
                try:p.wait(timeout=30);break
                except subprocess.TimeoutExpired:
                    clock('worker:'+label)
                    if time.monotonic()-t>2700 or clock('cap:'+label)>14000:raise RuntimeError('UNPOWERED_BY_COST')
                    if int((time.monotonic()-t)//30)%20==0:disk('running:'+label,False)
        finally:
            if p.poll() is None:p.terminate();p.wait()
    assert p.returncode==0;seconds=time.monotonic()-t;meta=dict(label=label,first=a,count=n,seconds=seconds,output=pin(out),stderr=out.with_suffix('.stderr').read_text(),input=pin(inp));event('SCANS1239',meta);return meta
def candidates(d,meta):
    out=[];seen={}
    for line in (ROOT/meta['output']['path']).read_text().splitlines():
        a=list(map(int,line.split()));off=1;z=[]
        for n in L:z.append(a[off:off+n]);off+=n
        assert off==len(a);token=bytes(sum(z,[]))
        if token in seen:out[seen[token]]['keys'].append(a[0])
        else:seen[token]=len(out);out.append(dict(key=a[0],keys=[a[0]],plaintext=render(d,z)))
    return out
