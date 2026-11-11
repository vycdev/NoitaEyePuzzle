"""Fresh supplied-key plants for the frozen PHASEFIT compatibility instrument."""
from pf1295_common import *
from pf1295_run import guard, rank, GRID, disposition, label, IX, ARMS, OLD

DP=[[0,0,0] for _ in range(N)];DP[0][0]=1
for j in range(1,N):DP[j]=[DP[j-1][d]+(j*DP[j-1][d-1] if d else 0) for d in range(3)]
GEOM=geometry()
def geometry():return GEOM
# Rebind only the synthetic source's geometry cache; algorithm is unchanged.
source.__globals__['geometry']=geometry

def seed(ai,stage,gi,i):return 1295000000000+ai*100000000+stage*10000000+gi*10000+i
def narrow(rng):
    p=list(range(N));d=0 if rng.randrange(DP[-1][0]+DP[-1][2])<DP[-1][0] else 2;tape=[]
    for j in range(N-1,0,-1):
        if d and rng.randrange(DP[j][d])<j*DP[j-1][d-1]:tape.append((rng.randrange(j),j));d-=1
    assert d==0
    for u,v in tape[::-1]:p[u],p[v]=p[v],p[u]
    return p
def derangement(rng,s):
    sites=sorted(rng.sample(range(N),s));images=sites[:]
    for _ in range(10000):
        rng.shuffle(images)
        if all(x!=y for x,y in zip(sites,images)):break
    else:raise RuntimeError('DERANGEMENT_DRAW_LIMIT')
    p=list(range(N))
    for x,y in zip(sites,images):p[x]=y
    return p
def independent_bank(rng):
    # Uniform rooted cyclic independent set; each unordered set has27 roots.
    bars=sorted(rng.sample(range(55),26));bounds=[-1]+bars+[55]
    gaps=[2+bounds[i+1]-bounds[i]-1 for i in range(27)]
    assert sum(gaps)==83 and min(gaps)>=2
    rs=[rng.randrange(N)]
    for gap in gaps[:-1]:rs.append((rs[-1]+gap)%N)
    rng.shuffle(rs);return rs

def key_for(c,s):
    # Preserve the exact old draw sequence in the two pilot targets where possible.
    if c==dict(layout='regular',width=3,advance='one'):
        return draw_key(s,'L1249')
    rng=random.Random(s+700000000000000);layout,w,adv=c['layout'],c['width'],c['advance']
    bank_tries=0
    while True:
        bank_tries+=1;assert bank_tries<1000000,'BANK_DRAW_LIMIT'
        shift=1 if adv=='one' else rng.randrange(1,N) if adv=='constant' else 0
        rs=[3*j for j in range(A)] if layout=='regular' else list(range(A)) if layout=='cluster' else independent_bank(rng) if w==0 else rng.sample(range(N),A)
        if shift and (rs[0]-shift)%N in rs:continue
        if w==0 and any((r+shift)%N in rs for r in rs):continue
        break
    T=[];attempts=[]
    for a in range(A):
        for tries in range(1,1000001):
            p=list(range(N)) if w==0 or (a==0 and shift) else narrow(rng) if w==3 else derangement(rng,w)
            if all((p[r]+shift)%N!=rs[a] for r in rs):break
        else:raise RuntimeError('ROW_DRAW_LIMIT')
        T.append(p);attempts.append(tries)
    key=dict(q=rng.sample(range(N),N),T=T)
    moves=[[(x+shift)%N for x in p] for p in T]
    assert len(set(rs))==A and all(sorted(u)==list(range(N)) for u in moves)
    assert all(moves[a][r]!=rs[a] for a in range(A) for r in rs)
    return key,rs,moves,dict(advance=shift,reader_attempts=bank_tries,row_attempts=attempts)

def vector(ct):
    glyphs=np.array([ct[b][t] for b,t in CELLS]);out=[]
    for w in (24,48):
        use=TIMES<w;t=TIMES[use];y=glyphs[use];ng=np.bincount(y,minlength=N);have=ng>0
        exposure=np.bincount(t%3,minlength=3)/len(t)
        obs=np.bincount(y*3+t%3,minlength=N*3).reshape(N,3);ex=ng[:,None]*exposure
        out.append(float(np.sum((obs[have]-ex[have])**2/ex[have])))
        if w==48:
            obs=np.bincount(y*N+t%N,minlength=N*N).reshape(N,N)
            mu=np.fft.rfft(np.bincount(t%N,minlength=N)/len(t))[28]
            z=np.fft.rfft(obs,axis=1)[:,28]-ng*mu
            power=float(np.sum(abs(z[have])**2/ng[have])/(1-abs(mu)**2))
    return np.array([power,*out])

def batch(corpus,ai,gi,stage,count,c):
    lang,model=ARMS[ai];tag=f's{stage}_{lang}_{model}_{label(c)}';dest=G/(tag+'.npy')
    assert not dest.exists(),'NO_OVERWRITE_FROZEN_PLANT_BATCH'
    rows=[];support=[];adv=[];maxtries=0;packets=[]
    for i in range(count):
        s=seed(ai,stage,gi,i);book,body=corpus[lang][i%len(corpus[lang])]
        pt,provenance=source(body,s,model)
        if c['layout']=='C0nd':key,rs,moves,meta=draw_key(s+10**13,'C0nd')
        else:key,rs,moves,meta=key_for(c,s+10**13)
        ct=encode(pt,key,rs,moves)
        assert decode(ct,key,rs,moves)==pt
        assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
        assert all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
        v=vector(ct);rows.append(v)
        weights=collections.Counter(sum(pt,[]));support.append(sum(weights[a]*sum(j!=x for j,x in enumerate(key['T'][a])) for a in range(A))/sum(L)/N)
        adv.append(meta.get('advance',1));maxtries=max(maxtries,max(meta['row_attempts']))
        if i in (0,count-1):
            assert np.max(abs(v-statistics(ct)[IX]))<1e-10
            p=G/(tag+f'_packet{i}.json');write(p,dict(seed=s,book=book,ciphertext=ct,plaintext=pt,key=key,readers=rs,moves=moves,metadata=meta,source=provenance));packets.append(pin(p))
    rows=np.asarray(rows);np.save(dest,rows)
    meta=dict(batch=tag,plants=count,statistics=pin(dest),sample_packets=packets,maximum_row_attempts=maxtries,mean_disturbance=float(np.mean(support)),advances=dict(collections.Counter(adv)),roundtrip_characters=count*sum(L))
    write(G/(tag+'_meta.json'),meta);return rows,meta

def precheck():
    assert read(R/'STAGE0.json')['passed']
    for p in read(R/'PROTOCOL.json')['code_pins']:assert pin(ROOT/p['path'])==p
    # Fast vector exactly matches full frozen statistics on independent glyphs.
    rng=random.Random(1295999900000)
    for _ in range(5):
        ct=[[rng.randrange(N) for _ in range(n)] for n in L]
        assert np.max(abs(vector(ct)-statistics(ct)[IX]))<1e-10
    # Three original laws and generic W8 re-encrypt through independent location tracking.
    for gi,c in enumerate(GRID):
        if disposition(c)!='run':continue
        key,rs,moves,meta=key_for(c,1295999000000+gi)
        assert all(moves[a][r]!=rs[a] for a in range(A) for r in rs)
        shift=meta.get('advance',1)
        if c['width']==3:assert all(base['defect'](p) in (0,2) for p in key['T'])
        elif c['width']>0:assert all(sum(j!=x for j,x in enumerate(p))==c['width'] for a,p in enumerate(key['T']) if not (shift and a==0))
    # Exact combinatorial-bank invariant.
    for _ in range(100):
        bank=independent_bank(rng);assert len(set(bank))==27 and not set(bank)&{(r+1)%N for r in bank}

def pilot():
    guard('stage1_pilot_before');precheck();corpus=corpora();metas=[];refs={}
    for ai,(lang,model) in enumerate(ARMS):
        for gi,c in enumerate(GRID):
            if disposition(c)!='run':continue
            guard('pilot_'+lang+'_'+model+'_'+label(c))
            rows,meta=batch(corpus,ai,gi,1,40,c);metas.append(meta);refs[(ai,label(c))]=rows
    targets=[dict(layout='regular',width=3,advance='one'),dict(layout='random',width=8,advance='one')]
    result=[]
    for ai,(lang,model) in enumerate(ARMS):
        for target in targets:
            gi=GRID.index(target);guard('heldout_'+lang+'_'+model+'_'+label(target))
            rows,meta=batch(corpus,ai,gi,2,40,target);metas.append(meta)
            for cell in targets:
                rr=[rank(refs[(ai,label(cell))],x) for x in rows]
                accepted=sum(v['accept'] for v in rr);own=cell==target
                result.append(dict(arm=f'{lang}_{model}',heldout_law=label(target),reference_law=label(cell),own=own,accepted=accepted,rejected=40-accepted,required_accepted=36 if own else None,required_rejected=None if own else 20,passed=accepted>=36 if own else 40-accepted>=20,ranks=rr))
    passed=all(r['passed'] for r in result)
    dump('STAGE1',dict(passed=passed,outcome='powered' if passed else 'too weak',comparisons=result,batches=metas,total_plants=sum(m['plants'] for m in metas),full_eye_comparison_authorized=passed,eye_vector_compared=False))
    guard('stage1_complete');print(json.dumps(dict(passed=passed,comparisons=[{k:v for k,v in r.items() if k!='ranks'} for r in result]),indent=2))

def main():
    guard('stage2_before');precheck();assert read(R/'STAGE1.json')['passed'],'PILOT_TOO_WEAK_STOP'
    assert not (R/'EYE_COMPATIBILITY.json').exists(),'ONE_COMPARISON_ONLY'
    corpus=corpora();refs={};metas=[]
    for ai,(lang,model) in enumerate(ARMS):
        for gi,c in enumerate(GRID):
            if disposition(c)!='run':continue
            guard('main_'+lang+'_'+model+'_'+label(c));rows,meta=batch(corpus,ai,gi,3,200,c)
            refs[(ai,label(c))]=rows;metas.append(meta)
        c=dict(layout='C0nd',width=83,advance='one')
        rows,meta=batch(corpus,ai,99,4,200,c);refs[(ai,'C0nd')]=rows;metas.append(meta)
    guard('stage2_all_plants_complete_before_one_rank_pass')
    x=np.array(read(R/'STAGE0.json')['eye_vector']);comparisons=[]
    for (ai,name),ref in refs.items():
        lang,model=ARMS[ai];comparisons.append(dict(arm=f'{lang}_{model}',cell=name,**rank(ref,x)))
    dump('EYE_COMPATIBILITY',dict(comparisons=comparisons,eye_vector=x.tolist(),reference_plants_per_cell_arm=200,batches=metas,source_conditional=True,key_fit=False,decoder=False))
    guard('stage2_complete')

if __name__=='__main__':{'pilot':pilot,'main':main}[sys.argv[1]]()
