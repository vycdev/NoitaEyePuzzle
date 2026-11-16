"""SHORTGAP1328: supplied-key puzzle plants and ciphertext return contrasts."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
          'RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random
import re, shutil, subprocess, time, unicodedata
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/sg1328'
R = ROOT/'results/shortgap_1328_20261116'
START = dt.datetime.fromisoformat('2026-11-16T16:36:33+00:00')
LIMIT = 9000
N, A = 83, 27
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),
         (9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for p in (G/'tmp',G/'cache',G/'packets',G/'metrics',R):p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')

def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def dump(name,x):write(R/(name+'.json'),x)
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,launch=False,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
             free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<LIMIT,'TWO_AND_HALF_HOUR_LIMIT'
    if launch:assert row['free_bytes']>=6*1024**3,'DISK_LAUNCH_FLOOR'
    return row
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body
           if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
    out=[0]*len(p)
    for a,b in enumerate(p):out[b]=a
    return out

defs(ROOT/'scripts/eg1279_priors.py',{'opening','lcp'},globals())
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
defs(ROOT/'scripts/eg1279_common.py',{'Union','partition'},globals())
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
defs(ROOT/'scripts/eg1279_generator.py',{'tree_source','source'},globals())

@__import__('functools').lru_cache(None)
def corpora(phase='fresh'):
    out=collections.defaultdict(list)
    for b in read(ROOT/('results/retwidth_1264_20261110/SOURCES1264.json' if phase=='dev' else 'results/eyegeom_1279_20261110/SOURCES.json'))['books']:
        p=ROOT/b['body']['path'];assert pin(p)==b['body']
        s=unicodedata.normalize('NFKD',p.read_text().lower())
        s=''.join(c for c in s if not unicodedata.combining(c))
        s=re.sub('[^a-z]+',' ',s).strip()
        out[b['language']].append((b['id'],[26 if c==' ' else ord(c)-97 for c in s]))
    assert len(out['en'])==len(out['fi'])==2
    return out

def layout(s):
    """Select the equivalent orientation allowing letter zero's identity row."""
    assert 1<=s<=41
    sign=1
    rs=[s*j%N for j in range(A)]
    if N-1 in rs:sign=-1;rs=[-s*j%N for j in range(A)]
    assert N-1 not in rs
    return rs,sign

def keyspace(rs):
    # Pure exact 1279/1262 samplers, with only the reader-bank argument changed.
    ns=dict(random=random,collections=collections,N=N,A=A,READERS=rs)
    defs(ROOT/'scripts/eg1279_priors.py',
         {'readers','banks','defect','endpoint','legal','pulls','uniform_key',
          'wide_local','wide_legal','wide_key','key'},ns)
    ns['banks']=lambda n=83,a=27:rs
    return ns

def encode(pt,q,U,rs):
    ct=[]
    for row in pt:
        d=q[:];out=[]
        for a in row:out.append(d[rs[a]]);d=[d[x] for x in U[a]]
        ct.append(out)
    return ct

def physical(pt,q,U,rs):
    pushes=[inverse(u) for u in U];out=[]
    for row in pt:
        sites=inverse(q);obs=[]
        for a in row:
            obs.append(sites.index(rs[a]));sites=[pushes[a][r] for r in sites]
        out.append(obs)
    return out

def roundtrip(ct,q,U,rs):
    lookup={r:a for a,r in enumerate(rs)};text=[]
    for row in ct:
        deck=q[:];pt=[]
        for g in row:
            r=deck.index(g);assert r in lookup
            a=lookup[r];pt.append(a);deck=[deck[x] for x in U[a]]
        text.append(pt)
    return text

def plant(lang,law,seed,index,s=None,phase='fresh'):
    book,corpus=corpora(phase)[lang][index%2]
    pt,provenance=source(corpus,seed,'T')
    rng=random.Random(seed+17*10**12)
    generic=law=='GENERIC';reader_tries=1
    if generic:
        while True:
            rs=rng.sample(range(N),A)
            if (rs[0]-1)%N not in rs:break
            reader_tries+=1
        sign=None
    else:
        if s is None:s=rng.randrange(1,42)
        rs,sign=layout(s)
    ns=keyspace(rs);actual='L1249' if generic else law
    keyseed=seed+19*10**12;q,U,meta=ns['key'](actual,keyseed)
    T=[[(x-1)%N for x in row] for row in U]
    if actual=='L1249':
        assert ns['legal'](T)
        # The unchanged endpoint sampler permits extra identities in principle;
        # do not silently condition it further. This requested cohort must have one.
        assert sum(t==list(range(N)) for t in T)==1,'EXTRA_IDENTITY_DRAW'
    if actual.startswith('W'):assert ns['wide_legal'](T,N,A,int(actual[1:]))
    assert all(sorted(u)==list(range(N)) for u in U)
    assert all(U[a][r]!=rs[a] for a in range(A) for r in rs)
    ct=encode(pt,q,U,rs)
    assert list(map(len,ct))==L
    assert all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    # Known-key check for every generated puzzle, not an unknown-key decode.
    assert roundtrip(ct,q,U,rs)==pt
    return dict(ciphertext=ct,plaintext=pt,q=q,U=U,readers=rs,
                language=lang,law=law,seed=seed,key_seed=keyseed,book=book,
                spacing=s,orientation=sign,reader_attempts=reader_tries,
                key_metadata=meta,source=provenance)

GAPS=np.arange(2,83,dtype=int)
FORBIDDEN=np.array([[int(k not in {(s*d)%N for d in range(-26,27)})
                     for k in GAPS] for s in range(1,42)],dtype=np.int64)
assert all(82-len({(s*d)%N for d in range(-26,27)}-{0})==30 for s in range(1,42))
assert all(set(np.flatnonzero(FORBIDDEN[s-1])+2)==
           {k for k in range(2,83) if k not in {(s*d)%N for d in range(-26,27)}}
           for s in range(1,42))

def contrast(counts,opportunities,mask=FORBIDDEN):
    counts=np.asarray(counts,dtype=np.int64);opp=np.asarray(opportunities,dtype=np.int64)
    M=int(opp.sum());returns=int(counts.sum());m=mask@opp;observed=mask@counts
    share=m/M;expected=returns*share
    # Conditional hypergeometric variance. Pair dependencies are handled by the
    # empirical maxT calibration, not by a normal-tail approximation.
    variance=returns*share*(1-share)*(M-returns)/(M-1)
    sd=np.sqrt(variance)
    z=np.divide(expected-observed,sd,out=np.zeros_like(expected),where=sd>0)
    return dict(total_opportunities=M,total_returns=returns,
                overall_return_rate=returns/M,forbidden_opportunities=m.tolist(),
                forbidden_returns=observed.tolist(),expected=expected.tolist(),
                sd=sd.tolist(),z=z.tolist(),max_z=float(z.max()),
                top_spacing=int(np.argmax(z))+1)

def statistic(ct,hi=82):
    cuts=[max([0]+[lcp(ct[i],ct[j]) for i in range(j)]) for j in range(len(ct))]
    counts=[];opp=[]
    for k in range(2,hi+1):
        c=m=0
        for b,row in enumerate(ct):
            start=max(0,cuts[b]-k);stop=max(start,len(row)-k)
            a=np.asarray(row,dtype=np.int64)
            c+=int(np.count_nonzero(a[start:stop]==a[start+k:stop+k]));m+=stop-start
        counts.append(c);opp.append(m)
    return dict(gaps=list(range(2,hi+1)),counts=counts,opportunities=opp,cuts=cuts,
                **contrast(counts,opp,FORBIDDEN[:,:hi-1]))

def independent(ct,hi=82):
    # Explicit reset-history signatures, including nonreturns: no LCP cuts.
    seen=set();counts=[0]*(hi-1);opp=[0]*(hi-1)
    for row in ct:
        for end in range(2,len(row)):
            history=tuple(row[:end+1])
            for k in range(2,min(hi,end)+1):
                event=(k,history)
                if event in seen:continue
                seen.add(event);opp[k-2]+=1
                counts[k-2]+=int(row[end-k]==row[end])
    return dict(counts=counts,opportunities=opp,**contrast(counts,opp,FORBIDDEN[:,:hi-1]))

def pvalue(cal,score):return (1+sum(float(v)>=score for v in cal))/(len(cal)+1)

def s3_statistic(ct):
    # Same whole-interval translation rule as RETCOPY1263, extended to gap82.
    # Use actual-return induced graphs: absent vertices cannot bridge returns.
    windows=geometry()['S3']['windows'];cc=[];oo=[];heterogeneous=0
    for k in range(2,83):
        events=[(b,t) for b,row in enumerate(ct) for t in range(len(row)-k)]
        idx={e:i for i,e in enumerate(events)};all_u=Union(len(events));ret_u=Union(len(events))
        actual={idx[b,t] for b,t in events if ct[b][t]==ct[b][t+k]}
        maps=[dict(i=i,s=0,j=j,t=0,n=d) for i,j,d in PAIRS]+windows
        for w in maps:
            for h in range(max(0,w['n']-k)):
                x=idx[w['i'],w['s']+h];y=idx[w['j'],w['t']+h]
                all_u.join(x,y)
                if x in actual and y in actual:ret_u.join(x,y)
                elif (x in actual)!=(y in actual):heterogeneous+=1
        cc.append(len({ret_u.find(i) for i in actual}))
        oo.append(len({all_u.find(i) for i in range(len(events))}))
    return dict(counts=cc,opportunities=oo,heterogeneous_map_edges=heterogeneous,
                **contrast(cc,oo),descriptive_only=True,
                caveat='All18 S3 candidate windows, whole-interval actual-event components as1263; inconsistent copy premises are not authenticated. No new p-values or hard constraints.')

# Eight predeclared short-gap options. No choice is made from Eye data.
OPTIONS = [(hi, weighted) for hi in (8,12,16,24) for weighted in (False,True)]
SURVIVAL_P = 4/83
LAWS = ('L1249','W4','W8','C0nd','GENERIC')

def option_name(hi, weighted):return f'G{hi}_'+('survival' if weighted else 'unit')

def testable(hi):
    return [s for s in range(1,42) if FORBIDDEN[s-1,:hi-1].any()]

def short_contrast(counts,opportunities,hi,weighted=False):
    c=np.asarray(counts[:hi-1],dtype=float)
    m=np.asarray(opportunities[:hi-1],dtype=float)
    f=FORBIDDEN[:,:hi-1]
    w=(1-SURVIVAL_P)**np.arange(2,hi+1) if weighted else np.ones(hi-1)
    M=float(m.sum());returns=float(c.sum());wm=m*w
    share=(f@wm)/wm.sum();observed=f@(w*c)
    expected=float((w*c).sum())*share
    # Conditional random placement of R returns among M opportunities.
    # Contrasts w*(F-share) have zero opportunity-weighted sum. This variance
    # reduces algebraically to the historical hypergeometric variance at w=1.
    variance=returns*(M-returns)/(M*(M-1))*(((f-share[:,None])*w)**2@m)
    if not weighted:
        # Preserve bit-for-bit historical arithmetic for the required G82 replay.
        old=contrast(c.astype(np.int64),m.astype(np.int64),f)
        expected=np.asarray(old['expected']);variance=np.asarray(old['sd'])**2
    sd=np.asarray(old['sd']) if not weighted else np.sqrt(variance)
    z=np.divide(expected-observed,sd,out=np.zeros(41),where=sd>0)
    return dict(G=hi,weighting='survival' if weighted else 'unit',
        gaps=list(range(2,hi+1)),counts=c.astype(int).tolist(),
        opportunities=m.astype(int).tolist(),testable=testable(hi),
        forbidden_returns=(f@c).astype(int).tolist(),
        weighted_forbidden_returns=observed.tolist(),expected=expected.tolist(),
        sd=sd.tolist(),raw_z=z.tolist())

def vector(ct):
    v=statistic(ct,24)
    return dict(counts=v['counts'],opportunities=v['opportunities'],cuts=v['cuts'])

def scored(v,hi,weighted,lang,centers):
    q=short_contrast(v['counts'],v['opportunities'],hi,weighted)
    # Subtract the spacing-specific expected no-double depletion measured only
    # on Stage0 C0nd development books. The fresh conditioned maxT bank handles
    # all remaining scales, dependencies, and ties; no normal tails are used.
    center=np.asarray(centers[lang][option_name(hi,weighted)])
    z=np.asarray(q['raw_z'])-center
    ts=q['testable'];top=max(ts,key=lambda s:(z[s-1],-s))
    q.update(z=z.tolist(),max_z=float(z[top-1]),top_spacing=top,
             unique_top=bool(sum(z[s-1]==z[top-1] for s in ts)==1))
    return q

def seed_for(phase,li,law,i):
    return 1328000000000+phase*10**9+li*10**8+LAWS.index(law)*10**6+i
