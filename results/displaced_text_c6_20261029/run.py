"""Step99 synthetic-only controller. One awaited single-thread Node child at most."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import datetime as dt, hashlib, json, math, random, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy import stats
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
START=dt.datetime.fromisoformat('2026-10-29T11:46:56+00:00')
EYES=dict(b=110.9041095890411,C6=32.5091324,S2=66,drop_E1W1=48)
def now():return dt.datetime.now(dt.timezone.utc)
def raw(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    assert '/scratch/' not in str(p) and not any(t in str(p) for t in ('EYE_REPEAT_MAP','EYE_INPUT','/finite_m_redteam_20261029/','/marathon9_20261029/'))
    assert not str(p).endswith(('/data/derived/messages.json','/MAPS.json','/Eye.json'))
    b=p.read_bytes();z=dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    with (GEN/'READ_LOG.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    return b
def pin(p):
    b=raw(p);p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(n):return json.loads(raw(OUT/n))
def save(n,x):(OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def load(p):return [json.loads(x) for x in raw(p).splitlines()]
def clock(stage,**extra):
    b=read('CLOCK_BASE.json');s=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    z=dict(stage=stage,utc=now().isoformat(),charged_seconds=s,remaining_seconds=10800-s,**extra)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True);assert s<10800,'hard three-hour cap';return s
def balanced(base,n):
    en=[];fi=[]
    while len(en)<n//2 or len(fi)<n//2:
        v=en if base%9<3 else fi
        if len(v)<n//2:v.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def freeze():
    assert not (OUT/'PROTOCOL.json').exists();clock('Stage0 before freeze')
    old=ROOT/'results/c6_cause_20261029/PROTOCOL.json';p96=json.loads(raw(old));assert pin(old)['sha256']=='24716b014c1a4f0371e6211672a89740f8c291154c166a73236dc2e9db228d6e'
    # Pin the complete inherited dependency and public-book allowlist unchanged.
    pins=[]
    for x in p96['pins']:
        if Path(x['path']).is_absolute():continue
        a=pin(x['path']);assert a==x,x['path'];pins.append(a)
    paths=['results/c6_cause_20261029/PROTOCOL.json','results/c6_cause_20261029/PROTOCOL.sha256','results/c6_cause_20261029/GENERATED_MANIFEST.json',
     'results/b_s2_source_sweep_20261029/GENERATED_MANIFEST.json','results/b_s2_source_sweep_20261029/PROTOCOL.json',
     'results/finite_m_refine_20261029/GENERATED_MANIFEST.json','results/finite_m_refine_20261029/PROTOCOL.json',
     'results/displaced_text_c6_20261029/run.py','results/displaced_text_c6_20261029/worker.cjs']
    seen={x['path'] for x in pins};pins += [pin(x) for x in paths if x not in seen]
    p=dict(task='step99 lane1 displaced shared text',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      names=p96['names'],lengths=p96['lengths'],open=p96['open'],N=p96['N'],bins=83,framing=p96['framing'],b=p96['b'],components=p96['components'],
      C6=p96['C6'],C6_implementation='Unedited step96 Base.measure imports byte-identical step93 C6 code/mask; b is card-v2 scalar; no new Eye calculation.',
      S2=p96['S2'],drop_E1W1='Unedited step90/88 Q.measure.drop_E1W1: remove pair bodies0/1 only; published value48.',published_Eye_only=EYES,
      source='Unedited step76 totalEye(trial,.6), SAMPLER.diff pinned; step90/92 m-deck factory unchanged. One key shared across nine messages, reset at each message; exact opening tree always required.',
      arms={
       'P2':'Unedited step96 A2 independentContinuation via Base.packet(A2); preserve prefix through fork, independent distinct same-book offsets plus12% independent substitutions. Reapply every totalEye(trial,.6) copy event with identical tokens, original positions and rates.',
       'P3':'A2 text plus one displaced cross-message copied segment per message. Target is the per-trial A0 union of overwritten character positions/1027 (overlaps count once). Split that integer equally over nine recipients, distribute remainder by uniform random permutation. For each recipient choose start uniformly from [open[i]+33,length[i]-quota], preserving all32 positions after every shared-prefix first mismatch. After all receiving intervals are fixed, select uniformly among all legal (other donor message,source start) pairs in the A2 post-fork suffix, with |receiver_start-source_start|>=8 and no overlap with that donor\'s receiving interval. This guarantees the donor segment survives in final plaintext. Original lengths fixed; splice means replace, as in the sampler. Copy fraction exactly equals same-trial A0, stronger than +/-10% relative. No metric or geometry reroll; impossible geometry stops without replacement.',
       'P4':'Preserve A2 prefix through the required distinct fork. Choose one uniform3000-character window of the trial book. Draw a uniform nine-element spaced subset of [0,3000-max_suffix_length], pairwise difference>=50, by compressed subset sampling then expanding49*i; randomly assign to bodies. Read each natural suffix at its assigned offset, then retain baseline12% independent substitutions. No copy events. All suffixes entirely inside the window; no rejection.'},
      rejection='Only doubles or exact opening-tree violations may reject; wrappers make none by construction and STOP on a failed structural assertion rather than score-selected replacement. Report wrapper rejection counts separately from unchanged factory per-letter no-double rejections.',
      namespaces=dict(base=99000000,pilot=99000000,main=99100000,arms_step=10000,validation=2026102999),
      allocation='Pilot64/arm m8,32EN32FI. Main192/arm/m,96EN96FI; m8,m12 only,1152 main. Pilot/main disjoint. Same trial/source/key paired across m within an arm, different namespaces across arms. All9books. First balanced increasing trial ids, interleaved EN/FI, no outcome-based inclusion.',
      saved_inputs=dict(step96='local generated/main_m8_packets.jsonl and pilot_m8_packets.jsonl, authenticate against step96 manifest; main A0/A2 references192 each, first4each C6 oracle exact',
       step97=str(LANE2/'results/b_s2_source_sweep_20261029/generated/main_m{8,12,16,20}_{B,C,D,E}_packets.jsonl')+' and matching _scores.jsonl;256each',
       step94=str(LANE2/'results/finite_m_refine_20261029/generated/main_packets.jsonl')+' and main_scores.jsonl, select m12 armA256',
       fallback='Authenticate each saved file against its committed manifest; absent or bad packet files supply no C6 and are never regenerated. Authenticated scores may supply b/S2 and corner only; C6-dependent summaries missing. Oracle mismatch or unavailable exact8 oracle packets stops new plants.'),
      intervals='Median averages middle pair; central95 inclusive one-based ranks7/250(n256),5/188(n192),2/63(n64).',
      rank='min(1,2*min((1+#<=published Eye)/(n+1),(1+#>=published Eye)/(n+1))); inclusive add-one two-sided; containment inclusive endpoints.',
      corner='b>=110.904 AND S2<=66; triple adds C6>=32.509, using requested rounded corner thresholds. Eye ranks/containment use full published constants.',
      pilot='64 m8/arm vs fixed step96 A2 main192: one-sided asymptotic Mann-Whitney C6 higher, continuity/tie correction; Holm3. PROCEED iff some adjusted p<.01 AND saved step96 pilot64 A0 vs A2 one-sided higher p<.01. Else NO DECOUPLER(pilot) and skip main. No fresh positive-control plants.',
      main='Fresh192 per m8/m12 x P2/P3/P4, disjoint from pilot. Compute C6,b,S2,drop_E1W1; medians/central95, published Eye verdicts/ranks, corners and Spearman(C6,S2) every cell.',
      reading='P3/P4 only: DECOUPLER if some cell triple>=5/192 AND b-corner>=10/192 AND66 inside S2central95 AND32.509 inside C6central95. NO DECOUPLER if every P3/P4 cell triple<=2/192. WEAK otherwise. Pilot stop takes precedence.',
      attribution='m8 gap=median(step96 mainA0)-median(step96 mainA2). P1=step97B only if source code proves A with copies disabled and same12% substitutions/continuation. Keeps iff median>=A2+50%gap. P2 fresh main same rule. COPIES=P2only; CONTINUATION=P1only; EITHER=both; JOINT=neither. Undefined if main skipped, P1 not equivalent or gap<=0.',
      validation='Every fresh packet exact recorded-key roundtrip,zero adjacent doubles,exact36pair plaintext/ciphertext tree. P2 original events exact; P3 donor+receiver final segments equal,placed>=open+33,|offset|>=8,fraction ratio within[.9,1.1]; P4 window/spacing,zeroevents. Independent NumPy C6,b,S2/drop on20 seeded-random fresh packets;16 complete packet byte replays(seed2026102999),all fresh independent Python physical roundtrip. Count all structural rejections.',
      resources='One Python controller plus one awaited node --single-threaded --v8-pool-size=1; numerical/UV pools1; task-local generated temp/cache only. No subagents, m16/m20 fresh, action-shape variants or closures.',
      input_scope='Synthetic arrays only. No Eye read/hash/computation/fit or private fixture, scratch traversal, historical Eye answer, game/save/login/download/install/contact/post/settings/process/power/event-log access. Other clones read-only. No writes step98/95.',pins=pins)
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 frozen checkpoint')
def verify():
    p=read('PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==raw(OUT/'PROTOCOL.sha256').decode().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p
def node(mode,jobs,name):
    remaining=10800-clock(name+' before worker')-600;assert remaining>0
    src=GEN/(name+'_jobs.json');src.write_text(json.dumps(jobs));dst=GEN/(name+'_packets.jsonl')
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(name+'.log')).open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remaining)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=remaining,check=True)
    return load(dst)
def authenticated(path,manifest):
    path=Path(path)
    if not path.exists():return dict(path=str(path),status='MISSING')
    a=pin(path);files=json.loads(raw(manifest))['files'];x=next(x for x in files if Path(x['path']).name==path.name)
    return dict(**a,status='PASS' if (a['bytes'],a['sha256'])==(x['bytes'],x['sha256']) else 'BAD_HASH',expected=x)
def dist(xs,eye=None):
    x=sorted(v for v in xs if v is not None);n=len(x)
    if not n:return dict(n=0,median=None,central95=None)
    lo,hi=math.ceil(.025*n),math.ceil(.975*n);z=dict(n=n,median=float(np.median(x)),central95=[x[lo-1],x[hi-1]],inclusive_ranks=[lo,hi])
    if eye is not None:
        le=sum(v<=eye for v in x);ge=sum(v>=eye for v in x)
        z['Eye']=dict(value=eye,le=le,ge=ge,rank=min(1,2*min((1+le)/(n+1),(1+ge)/(n+1))),inside=x[lo-1]<=eye<=x[hi-1])
    return z
def summary(rows):
    out={k:dist([r['values'].get(k) for r in rows],EYES[k]) for k in EYES}
    valid=[r for r in rows if r['values'].get('C6') is not None and r['values'].get('S2') is not None]
    out['Spearman_C6_S2']=float(stats.spearmanr([r['values']['C6'] for r in valid],[r['values']['S2'] for r in valid]).statistic) if len(valid)>1 else None
    out['b_corner']=sum(r['values'].get('b',-math.inf)>=110.904 and r['values'].get('S2',math.inf)<=66 for r in rows)
    out['triple_corner']=sum(r['values']['b']>=110.904 and r['values']['C6']>=32.509 and r['values']['S2']<=66 for r in valid) if valid else None
    out['n']=len(rows);return out
def mw(x,y):
    z=stats.mannwhitneyu(x,y,alternative='greater',method='asymptotic',use_continuity=True);return dict(U=float(z.statistic),p=float(z.pvalue))
def holm(d):
    running=0
    for i,k in enumerate(sorted(d,key=lambda k:d[k]['p'])):running=max(running,(len(d)-i)*d[k]['p']);d[k]['holm_p']=min(1,running)
    return d
def references():
    verify();clock('Stage1 before saved references')
    mf=ROOT/'results/c6_cause_20261029/GENERATED_MANIFEST.json';f=ROOT/'results/c6_cause_20261029/generated/main_m8_packets.jsonl';auth=authenticated(f,mf);assert auth['status']=='PASS'
    old=load(f);jobs=[]
    for a in ('A0','A2'):
        for r in [x for x in old if x['arm']==a][:4]:jobs.append(dict(id='oracle_'+a,trial=r['trial'],arm=a,m=8,S=r['S'],expected=r['values']))
    out=node('measure',jobs,'oracles');assert len(out)==8
    source=raw(ROOT/'scripts/post_divergence_returns_20261029.cjs').decode();sampler=raw(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs').decode()
    assert "if(arm==='A')p=W.totalEye(trial,.6);" in source and "else if(arm==='B')p={...P.source(trial,0),alphabet:B.load()[trial%9].alphabet};" in source
    assert 'const p=P.source(trial,0)' in sampler and 'for(const e of events)pt[e.body].splice(e.at,L,...tokens);' in sampler
    save('ORACLES.json',dict(verdict='PASS',exact_C6=8,authenticated_file=auth,checks=out,arm_B_equals_copies_off=True,
      proof='Step90 calls unedited step88 source. B is P.source(trial,0). A is totalEye(trial,.6), whose p is the identical P.source(trial,0); it copies p.pt, overwrites only its recorded copy intervals, and otherwise changes no tokens. P.source0 retains baseline12% substitutions and shared continuation. Therefore B is exactly A with all optional AND four forced copy events disabled. forceZero in totalEye only disables optional events and is not B. Label B=P1.'))
    cells={};auths=[auth];meas=[];membership={}
    for a in ('A0','A2'):
        key='96_m8_'+a;rows=[r for r in old if r['arm']==a];assert len(rows)==192
        membership[key]=rows
    for m in (8,12,16,20):
        for a in 'BCDE':
            key=f'97_m{m}_{a}';base=LANE2/'results/b_s2_source_sweep_20261029';file=base/f'generated/main_m{m}_{a}_packets.jsonl';man=ROOT/'results/b_s2_source_sweep_20261029/GENERATED_MANIFEST.json';z=authenticated(file,man);auths.append(z)
            if z['status']=='PASS':membership[key]=load(file)
            else:
                sf=base/f'generated/main_m{m}_{a}_scores.jsonl';z=authenticated(sf,man);auths.append(z)
                membership[key]=load(sf) if z['status']=='PASS' else []
    base=LANE2/'results/finite_m_refine_20261029';man=ROOT/'results/finite_m_refine_20261029/GENERATED_MANIFEST.json';file=base/'generated/main_packets.jsonl';z=authenticated(file,man);auths.append(z)
    if z['status']=='PASS':membership['94_m12_A']=[r for r in load(file) if r.get('law')=='m12']
    else:
        file=base/'generated/main_scores.jsonl';z=authenticated(file,man);auths.append(z);membership['94_m12_A']=[r for r in load(file) if r.get('law')=='m12'] if z['status']=='PASS' else []
    for key,rows in membership.items():
        for i,r in enumerate(rows):
            if 'S' in r:meas.append(dict(id=key,trial=r['trial'],arm=r.get('arm','A'),m=r.get('m'),S=r['S'],expected={k:v for k,v in r.get('values',{}).items() if k in EYES}))
    measured=node('measure',meas,'saved_references')
    for key,rows in membership.items():
        got=[r for r in measured if r['id']==key]
        if got:assert len(got)==len(rows);cells[key]=summary(got)
        else:
            # Historical scorers put b in scalar.b and S2 in values.S2.
            normalized=[dict(values=dict(b=r.get('scalar',{}).get('b'),S2=r.get('values',{}).get('S2'))) for r in rows]
            cells[key]=summary(normalized) if normalized else dict(n=0,missing=True)
    pilotfile=ROOT/'results/c6_cause_20261029/generated/pilot_m8_packets.jsonl';z=authenticated(pilotfile,mf);auths.append(z);assert z['status']=='PASS';pil=load(pilotfile)
    pos=mw([r['values']['C6'] for r in pil if r['arm']=='A0'],[r['values']['C6'] for r in pil if r['arm']=='A2'])
    save('SAVED_REFERENCE.json',dict(cells=cells,authenticated=auths,arm_B_is_P1=True,positive_control=pos,positive_control_n=[64,64],packet_C6_recomputations=len(measured)))
    clock('Stage1 saved references checkpoint',oracle_pass=8,cells=len(cells),positive_control_p=pos['p'])
def pilot():
    verify();clock('Stage2 before pilot');assert read('ORACLES.json')['verdict']=='PASS';ref=read('SAVED_REFERENCE.json')
    if ref['positive_control']['p']>=.01:
        save('PILOT.json',dict(pass_gate=False,reading='NO DECOUPLER (pilot)',reason='positive control fails',positive_control=ref['positive_control']));return
    jobs=[dict(stage='pilot',arm=a,m=8,trial=t,index=i) for j,a in enumerate(('P2','P3','P4')) for i,t in enumerate(balanced(99000000+10000*j,64))]
    rows=node('batch',jobs,'pilot_m8');base=[r['values']['C6'] for r in load(ROOT/'results/c6_cause_20261029/generated/main_m8_packets.jsonl') if r['arm']=='A2']
    cohorts={a:summary([r for r in rows if r['arm']==a]) for a in ('P2','P3','P4')};tests=holm({a:mw([r['values']['C6'] for r in rows if r['arm']==a],base) for a in cohorts});passed=any(z['holm_p']<.01 for z in tests.values())
    save('PILOT.json',dict(pass_gate=passed,reading='PROCEED' if passed else 'NO DECOUPLER (pilot)',cohorts=cohorts,tests=tests,positive_control=ref['positive_control'],baseline_n=len(base),structural_rejections=sum(r['structural_rejections'] for r in rows)))
    clock('Stage2 pilot checkpoint',pass_gate=passed)
def main():
    verify();clock('Stage3 before main')
    if not read('PILOT.json')['pass_gate']:
        save('MAIN.json',dict(status='NOT_RUN',reading='NO DECOUPLER (pilot)',attribution='UNDEFINED: binding pilot stop'));clock('Stage3 skipped checkpoint');return
    rows=[]
    for m in (8,12):
        jobs=[dict(stage='main',arm=a,m=m,trial=t,index=i) for j,a in enumerate(('P2','P3','P4')) for i,t in enumerate(balanced(99100000+10000*j,192))]
        rows+=node('batch',jobs,f'main_m{m}')
    cells={f'm{m}_{a}':summary([r for r in rows if r['m']==m and r['arm']==a]) for m in (8,12) for a in ('P2','P3','P4')}
    selected=[v for k,v in cells.items() if not k.endswith('P2')]
    dec=[k for k,v in cells.items() if not k.endswith('P2') and v['triple_corner']>=5 and v['b_corner']>=10 and v['S2']['central95'][0]<=66<=v['S2']['central95'][1] and v['C6']['central95'][0]<=32.509<=v['C6']['central95'][1]]
    reading='DECOUPLER' if dec else 'NO DECOUPLER' if all(v['triple_corner']<=2 for v in selected) else 'WEAK'
    r=read('SAVED_REFERENCE.json')['cells'];a0=r['96_m8_A0']['C6']['median'];a2=r['96_m8_A2']['C6']['median'];gap=a0-a2;threshold=a2+.5*gap
    p1=r['97_m8_B']['C6']['median'];p2=cells['m8_P2']['C6']['median'];keeps=dict(P1=p1>=threshold,P2=p2>=threshold)
    attribution=('EITHER' if keeps['P1'] else 'COPIES') if keeps['P2'] else ('CONTINUATION' if keeps['P1'] else 'JOINT')
    save('MAIN.json',dict(status='COMPLETE',cells=cells,reading=reading,decoupler_cells=dec,attribution=dict(reading=attribution,gap=gap,threshold=threshold,A0=a0,A2=a2,P1=p1,P2=p2,keeps=keeps),structural_rejections=sum(r['structural_rejections'] for r in rows)))
    clock('Stage3 main checkpoint',packets=len(rows),reading=reading,attribution=attribution)
def tree(S):
    result=[]
    for i,s in enumerate(S):
        for t in S[i+1:]:
            d=0
            while d<min(len(s),len(t)) and s[d]==t[d]:d+=1
            result.append(d)
    return result
def validate():
    p=verify();clock('Stage4 before validation');rows=load(GEN/'pilot_m8_packets.jsonl') if (GEN/'pilot_m8_packets.jsonl').exists() else []
    for m in (8,12):
        if (GEN/f'main_m{m}_packets.jsonl').exists():rows+=load(GEN/f'main_m{m}_packets.jsonl')
    expected=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
    characters=0;fractions={};key_rejects=0
    for r in rows:
        assert tree(r['S'])==tree(r['pt'])==expected
        assert [len(s) for s in r['S']]==p['lengths']
        k=r['key'];assert all(sorted(a)==list(range(83)) for a in k['actions']);assert sorted(k['deck'])==list(range(83));key_rejects+=sum(x-1 for x in k['attempts'])
        for pt,ct in zip(r['pt'],r['S']):
            deck=np.array(k['deck']);actions=np.array(k['actions']);readbank=np.array(k['read']);out=[];decoded=[]
            for a,y in zip(pt,ct):
                bank=deck[readbank];out.append(int(bank[a]));matches=np.flatnonzero(bank==y);assert len(matches)==1;decoded.append(int(matches[0]));deck=deck[actions[a]]
            assert out==ct and decoded==pt and all(x!=y for x,y in zip(ct,ct[1:]));characters+=len(pt)
        if r['arm']=='P3':
            assert .9<=r['copy_fraction']/r['baseline_copy_fraction']<=1.1
            for e in r['events']:
                i=e['body'];j=e['source_body'];a=e['at'];s=e['source_at'];n=len(e['tokens']);assert i!=j and a>=p['open'][i]+33 and abs(a-s)>=8 and s>p['open'][j]
                assert r['pt'][i][a:a+n]==r['pt'][j][s:s+n]==e['tokens']
        if r['arm']=='P4':
            assert not r['events']
            offsets=r['window_offsets'];assert all(abs(a-b)>=50 for i,a in enumerate(offsets) for b in offsets[i+1:]);assert all(0<=o and o+len(r['pt'][i])-p['open'][i]-1<=3000 for i,o in enumerate(offsets))
        key=f"{r['stage']}_m{r['m']}_{r['arm']}";fractions.setdefault(key,[]).append((r['copy_fraction'],r['baseline_copy_fraction']))
    rng=random.Random(2026102999);selected=rng.sample(rows,min(20,len(rows)));errors=[]
    for r in selected:
        c=np.array([np.bincount(s[o:],minlength=83) for s,o in zip(r['S'],p['open'])],dtype=float);n=c.sum(axis=1);N=n.sum();d=c-n[:,None]/83
        C6=83*(d.sum(axis=0)@d.sum(axis=0)-np.sum(d*d))/N;b=(83*np.sum(c.sum(axis=0)**2)-N*N)/N
        s2=0;drop=0
        for i,s in enumerate(r['S']):
            for j in range(i+1,9):
                t=r['S'][j];h=0
                while h<min(len(s),len(t)) and s[h]==t[h]:h+=1
                if h==0 or h==min(len(s),len(t)):continue
                value=int(np.sum(np.array(s[h+1:h+33])==np.array(t[h+1:h+33])));s2+=value
                if (i,j)!=(0,1):drop+=value
        errors += [abs(C6-r['values']['C6']),abs(b-r['values']['b'])];assert s2==r['values']['S2'] and drop==r['values']['drop_E1W1']
    assert max(errors,default=0)<1e-9
    chosen=rng.sample(rows,min(16,len(rows)));jobs=[{k:r[k] for k in ('stage','arm','m','trial','index')} for r in chosen];replay=node('batch',jobs,'byte_replay')
    original=(''.join(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n' for r in chosen)).encode();actual=raw(GEN/'byte_replay_packets.jsonl');assert original==actual
    report={key:dict(n=len(v),copy_fraction=dist([a for a,b in v]),A0_fraction=dist([b for a,b in v]),aggregate_ratio=sum(a for a,b in v)/sum(b for a,b in v)) for key,v in fractions.items()}
    save('VALIDATION.json',dict(verdict='PASS',packets=len(rows),characters=characters,all_recorded_key_physical_roundtrip=True,zero_doubles=True,exact_opening_tree=True,structural_rejections=sum(r['structural_rejections'] for r in rows),factory_extra_no_double_proposals=key_rejects,
      P3_all_placement_and_final_donor_equalities=True,P4_all_window_spacing=True,copy_fractions=report,independent_numpy_packets=len(selected),maximum_C6_b_absolute_error=max(errors,default=0),S2_drop_exact=True,
      byte_replay=dict(packets=len(replay),bytes=len(actual),sha256=hashlib.sha256(actual).hexdigest(),exact=True)))
    clock('Stage4 validation checkpoint',packets=len(rows),characters=characters)
def manifest():
    clock('manifest before');files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file() and p.name!='READ_LOG.jsonl'];save('GENERATED_MANIFEST.json',dict(files=files,excluded='Append-only READ_LOG is consolidated into PROVENANCE; no cache/temp payloads created.'))
    logs=load(GEN/'READ_LOG.jsonl');files={ (x['path'],x['sha256']):x for x in logs }
    for p in GEN.glob('*.IO.json'):
        for x in json.loads(raw(p))['files']:files[(x['path'],x['sha256'])]=x
    for x in read('SETUP_READS.json'):files[(x['path'],x['sha256'])]=x
    save('PROVENANCE.json',dict(research_file_reads=list(sorted(files.values(),key=lambda x:(x['path'],x['sha256']))),Eye_reads_hashes_computations=0,other_clones_read_only=True))
    clock('manifest checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
