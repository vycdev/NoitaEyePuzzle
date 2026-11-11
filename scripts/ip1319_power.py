"""Ciphertext-only phase-return statistic; no hidden coordinates or key fitted."""
from ip1319_common import *
import numpy as np
L=[98,102,117,101,136,123,118,119,113];N=83;A=27;READERS=[3*j for j in range(A)]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
defs(ROOT/'scripts/eg1279_priors.py',{'opening','lcp','encode','physical','persistent_decode','endpoint'},globals())
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
defs(ROOT/'scripts/eg1279_common.py',{'Union','partition'},globals())
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
defs(ROOT/'scripts/eg1279_generator.py',{'tree_source','source'},globals())
GAPS=list(range(4,41,3))
def statistic(ct):
    # Collapse repeated reset-prefix observations using ciphertext alone.
    cuts=[max([0]+[lcp(ct[i],ct[j]) for i in range(j)]) for j in range(9)]
    counts={d:sum(row[t]==row[t+d] for j,row in enumerate(ct) for t in range(max(0,cuts[j]-d),len(row)-d)) for d in GAPS}
    return dict(score=-sum(counts.values()),forbidden_returns=sum(counts.values()),by_gap=counts,cuts=cuts)
def base_key(seed):
    # Same Stirling endpoint sampler as the practice generator, conditioned on
    # nonidentity. Row0 is unpinned only in the requested zero-identity control.
    rng=random.Random(seed);dp=[[0,0,0] for _ in range(N)];dp[0][0]=1
    for j in range(1,N):dp[j]=[dp[j-1][d]+(j*dp[j-1][d-1] if d else 0) for d in range(3)]
    T=[]
    for a in range(A):
        while True:
            d=2;tape=[]
            for j in range(N-1,0,-1):
                if d and rng.randrange(dp[j][d])<j*dp[j-1][d-1]:tape.append((rng.randrange(j),j));d-=1
            assert not d
            row=endpoint(tape[::-1],N)
            if all((row[r]+1)%N!=READERS[a] for r in READERS):break
        T.append(row)
    q=list(range(N));rng.shuffle(q);order=list(range(1,A));rng.shuffle(order)
    return q,T,[0]+order
def run():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS'
    source_receipt=read(ROOT/'results/eyegeom_1279_20261110/SOURCES.json');sources=collections.defaultdict(list)
    for b in source_receipt['books']:
        p=ROOT/b['body']['path'];assert pin(p)==b['body'];s=unicodedata.normalize('NFKD',p.read_text().lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s).strip()
        sources[b['language']].append((b['id'],[26 if c==' ' else ord(c)-97 for c in s]))
    dump('POWER_PROTOCOL',dict(frozen_utc=utc(),statistic='negative count of within-body equal-glyph returns at gaps4,7,...,40; collapse common reset-prefix occurrences using ciphertext LCP cuts; score9>score1 is correct, ties fail',gap_derivation='With no perturbation along the relevant card path, equality requires d = 3*(a-b) mod83. For1<=d<83, d=1 mod3 is impossible with readers0,3,...,78. More advance-only rows should reduce these forbidden returns. Small nonidentity moves can also miss the tracked path, limiting power.',identities=[0,1,4,9],paired_sets=10,languages=['en','fi'],source='unchanged1279 tree_source/source, T q=.75, full-copy projection and two S3 edits, two committed books/language alternating',seeds='source131900000+1000*language_index+pair; key=source_seed+10000000',paired='same plaintext, q and nonidentity rows across four counts; nested uniformly shuffled identity-letter subset, row0 retained whenever count>=1',zero_control='Total identity count0 is impossible under the pinned practice T[0]=identity model. Only this arm unpins row0, retains legal even defect2/no-double moves. It supplies no pinned-model count0 claim.',power='at least8/10 strict score9>score1 in EACH language; fixed statistic, no secondary rescue; read Eye ciphertext only after pass',eye='one measurement if powered; central90% linear-interpolated matched intervals by count and language; take union of supported sampled counts; no interpolation to untested counts, source conditional, no hard key constraint',code_pins=[pin(ROOT/p) for p in ['scripts/ip1319_power.py','scripts/eg1279_generator.py','scripts/eg1279_priors.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json']]))
    records=[];seals=[]
    for li,language in enumerate(('en','fi')):
        for i in range(10):
            seed=131900000+1000*li+i;book,corpus=sources[language][i%2];pt,provenance=source(corpus,seed,'T');q,base,order=base_key(seed+10000000)
            for k in (0,1,4,9):
                T=[row[:] for row in base]
                for j in order[:k]:T[j]=list(range(N))
                U=[[(v+1)%N for v in row] for row in T];ct=encode(pt,q,U)
                assert physical(pt,q,U)==ct and persistent_decode(ct,q,U)==pt
                assert sum(row==list(range(N)) for row in T)==k
                if k:assert legal(dict(q=q,T=T),N,A)
                assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
                dest=G/'outputs'/f'power_{language}_{i}_{k}.json';write(dest,dict(ciphertext=ct,plaintext=pt,q=q,T=T,source=provenance))
                seals.append(pin(dest));records.append(dict(language=language,pair=i,seed=seed,book=book,identities=k,**statistic(ct)))
    powers=[];intervals=[]
    for language in ('en','fi'):
        rr=[r for r in records if r['language']==language];pairs=[]
        for i in range(10):
            a=next(r for r in rr if r['pair']==i and r['identities']==1);b=next(r for r in rr if r['pair']==i and r['identities']==9)
            pairs.append(dict(pair=i,score1=a['score'],score9=b['score'],correct=b['score']>a['score']))
        powers.append(dict(language=language,correct=sum(x['correct'] for x in pairs),total=10,pairs=pairs))
        for k in (0,1,4,9):
            vals=[r['score'] for r in rr if r['identities']==k]
            intervals.append(dict(language=language,identities=k,central90=[float(x) for x in np.quantile(vals,[.05,.95])],scores=vals))
    powered=all(p['correct']>=8 for p in powers);eye_result=None
    if powered:
        clock('stage1_eye_once')
        x=read(ROOT/'data/derived/messages.json')['messages'];ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')];assert list(map(len,ct))==L
        v=statistic(ct);support=[x for x in intervals if x['central90'][0]<=v['score']<=x['central90'][1]]
        counts=sorted({x['identities'] for x in support});eye_result=dict(**v,supported_sampled_counts=counts,range=[min(counts),max(counts)] if counts else None,coverage=support)
    dump('POWER',dict(powered=powered,power=powers,intervals=intervals,records=records,eye=eye_result,bulk=seals,status='POWERED_CONDITIONAL' if powered else 'no Eye identity-count fact; not identifiable at this size',no_key_fitted=True,no_eye_read=not powered))
    checkpoint('stage1_complete',powered=powered,power=[p['correct'] for p in powers])
if __name__=='__main__':run()
