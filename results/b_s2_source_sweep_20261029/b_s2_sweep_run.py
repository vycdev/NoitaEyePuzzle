"""Step97 source-law sweep. Supplied-key synthetic packets, no Eye adapter."""
import os
for _k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import collections, datetime as dt, hashlib, json, math, random, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
GEN=OUT/'generated'
MAIN=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=dt.datetime.fromisoformat('2026-10-29T11:27:57+00:00')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT; C.GEN=GEN
save=C.save
clock=C.checkpoint

def read(n):return json.loads((OUT/n).read_text())
def rows(f):return [json.loads(s) for s in Path(f).open()]
def pin(f):
    f=Path(f);f=f if f.is_absolute() else ROOT/f
    return dict(path=str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
def filefor(rel):
    return ROOT/rel if (ROOT/rel).exists() else MAIN/rel
def balanced(base,n):
    en,fi=[],[]
    while len(en)<n//2 or len(fi)<n//2:
        a=en if base%9<3 else fi
        if len(a)<n//2:a.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    p=read('PROTOCOL.json')
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p

def node(mode,src,dst):
    remain=10800-clock(mode+' before worker')-600
    assert remain>0
    env=C.env();env['NOITA_DATA_ROOT']=str(MAIN)
    with (GEN/'logs'/(dst.name+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'b_s2_sweep_worker.cjs'),mode,str(src),str(dst),str(time.time()+remain)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=remain)

def dist(xs,eye):
    n=len(xs);assert all(x is not None for x in xs)
    lo,hi=[C.quantile(xs,q) for q in [.025,.975]]
    le=sum(x<=eye for x in xs);ge=sum(x>=eye for x in xs)
    return dict(n=n,median=C.quantile(xs,.5),central95=[lo,hi],ranks=[math.ceil(.025*n),math.ceil(.975*n)],eye=eye,inside=lo<=eye<=hi,le=le,ge=ge,lower_add_one=(1+le)/(n+1),upper_add_one=(1+ge)/(n+1))
def cp(k,n):
    from scipy.stats import beta
    return dict(k=k,n=n,fraction=k/n,clopper_pearson95=[0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))])
def mw(a,b,direction='greater'):
    from scipy.stats import mannwhitneyu
    t=mannwhitneyu(a,b,alternative=direction,method='asymptotic',use_continuity=True)
    return dict(U=float(t.statistic),p=float(t.pvalue),alternative=direction,method='asymptotic,tie-corrected,continuity')
def independent(q):
    import numpy as np
    S=[np.asarray(s,dtype=np.int64) for s in q['S']]
    def chi(v,bins):
        c=np.bincount(v,minlength=bins).astype(float);e=len(v)/bins
        return float(np.sum((c-e)**2/e))
    b=np.concatenate([s[C.OPEN[i]:] for i,s in enumerate(S)])
    pairs=np.concatenate([s[C.OPEN[i]:-1]*83+s[C.OPEN[i]+1:] for i,s in enumerate(S)])
    # Pair bins have no diagonal: remove the 83 diagonal cells from the Pearson
    # sum, whose zero observations otherwise each contribute the expectation.
    c=np.bincount(pairs,minlength=83*83).reshape(83,83).astype(float)
    v=c[~np.eye(83,dtype=bool)];e=len(pairs)/(83*82)
    out=dict(flatness=chi(np.concatenate(S),83),b=chi(b,83),T_b=float(np.sum((v-e)**2/e)))
    rr=[];hh=[]
    for i in range(9):
        for j in range(i+1,9):
            n=min(len(S[i]),len(S[j]));eq=S[i][:n]==S[j][:n];d=int(np.flatnonzero(~eq)[0])
            end=min(n,d+25);hh.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=int(eq[d:end].sum())))
            if d:
                end=min(n,d+33);ds=(np.flatnonzero(eq[d+1:end])+1).tolist()
                rr.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(ds),distances=ds))
    kept=[r for r in rr if (r['i'],r['j'])!=(0,1)]
    values=dict(S2=sum(r['count'] for r in rr),drop_E1W1=sum(r['count'] for r in kept),historical25=sum(r['count'] for r in hh),opportunities25=sum(r['end']-r['start'] for r in hh),rows=rr,historical_rows=hh,opportunities32=sum(r['end']-r['start'] for r in rr),drop_opportunities32=sum(r['end']-r['start'] for r in kept))
    return out,values

def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    now=dt.datetime.now(dt.timezone.utc)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),anchor_utc=now.isoformat(),monotonic=time.monotonic(),cap_seconds=10800))
    clock('Stage0 before freeze')
    oldpath=ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json';old=json.loads(oldpath.read_text())
    assert pin(oldpath)['sha256']=='fe69ff518b13d9f8a33824c272cf604309301a300cc5cbeba56f2bd409638181'
    for x in old['pins']:assert pin(x['path'])==x,x['path']
    history={}
    for step,rel in [('92','results/finite_m_card_s2_20261029'),('94','results/finite_m_refine_20261029')]:
        history[step]={k:str(filefor(rel+'/generated/main_'+k+'.jsonl')) for k in ['packets','scores']}
        manifest=json.loads((ROOT/rel/'GENERATED_MANIFEST.json').read_text())
        for f in history[step].values():
            x=next(x for x in manifest['files'] if x['path'].endswith('/'+Path(f).name))
            assert pin(f)['sha256']==x['sha256'] and pin(f)['bytes']==x['bytes']
    history['90']={a:str(filefor(f'results/s2_full_rejection_20261029/generated/reference_full_first64_{a}_packets.jsonl')) for a in 'BCDE'}
    man=json.loads((ROOT/'results/s2_full_rejection_20261029/GENERATED_MANIFEST.json').read_text())
    for f in history['90'].values():
        x=next(x for x in man['files'] if x['path'].endswith('/'+Path(f).name))
        assert pin(f)['sha256']==x['sha256'] and pin(f)['bytes']==x['bytes']
    paths=[OUT/'b_s2_sweep_run.py',OUT/'b_s2_sweep_worker.cjs',oldpath,ROOT/'results/finite_m_refine_20261029/PROTOCOL.json',ROOT/'scripts/s2_robust_null_20261029.py']
    paths += [Path(f) for h in history.values() for f in h.values()]
    pins={x['path']:x for x in old['pins']+[pin(f) for f in paths]}
    p=dict(task='step97 lane2 b-versus-S2 source-law sweep',start_utc=START.isoformat(),freeze_utc=now.isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      synthetic_only=True,Eye=old['Eye'],framing=old['framing'],source=old['source'],pins=list(pins.values()),history=history,
      cells=dict(arms=list('BCDE'),m=[8,12,16,20],pilot_n=64,main_n=256,full_B_pilot_n=64,languages='32EN32FI pilot;128EN128FI main;all9books each cell'),
      namespaces=dict(base=97000000,pilot={a:97000000+i*10000 for i,a in enumerate('BCDE')},main={a:97100000+i*10000 for i,a in enumerate('BCDE')},validation=97099999),
      allocation='balanced increasing ids by trial%9;key_trial=trial;paired source trials across m within each arm;distinct arm/stage namespaces;no source replacement;pilot never reused',
      oracles='4 step90 complete packet lines: first full B,C,D,E;4 step94 uniform lines:first m12,m16,m20 plus second m16. Exact packet bytes and S2 fields, stored step94 full card b fields and float hex;step90 did not save b,so independently score original/replay identically,never invent a historical b receipt. Any mismatch stops.',
      shape_gate='Saved step90 packets in every B-E arm must retain exact lengths and36opening relations;drop incompatible arm before new plants.',
      pilot_rule='One-sided asymptotic Mann-Whitney S2(m8>m16),ties/continuity corrected,p<.01 in each arm;drop failing arms. Full step90 convention B64 vs Bm8 one-sided b(full<m8),p<.01. If b gate fails or fewer than2arms survive,STOP too weak to tell.',
      card_rule=old['card_rule'],S2_rule=old['S2_rule'],joint_rule=old['joint_rule'],
      scalar_mask_dependency='All six scalars use intact C.scalars(S,H);bc and T_bc require the intact detector H to construct their exclusion mask. H is therefore constructed for every packet solely as this prerequisite;C.score structure statistics/scope8closures and card structure reports run ONLY for cells with all6scalars and66containment passing. No structure evidence is reported for other cells.',
      corner_rule='b >= exact110.9041095890411 AND S2 <=66 in same plant;exact two-sided Clopper-Pearson95. b tail uses same exact b threshold.',
      readings=dict(source_resolved='at least1 B-E FIT cell AND corner>=13/256 in that cell',tension_robust='every completed cell including historical uniform A receipts corner<=5/256;incomplete mandatory cells prevent this reading',mixed='anything else;name highest corner cells and failed items'),
      descriptive='Per cell b/S2/drop medians and inverse-ECDF95,stored Eye inclusive add-one ranks,b tail/corner CP95,Spearman rho(b,S2). Per arm FIT m set. Fixed-m arm effects: one-sided MW B-E>A and B-E<A for both b andS2 against same-m A receipts;no multiplicity or inference claim. For m16 primary A comparator pools deduplicated92+94;also retain each separate receipt. Others A92m8,A94m12/m20.',
      time_short='Main priority m12,m16,m8,m20;each m completes all retained arms. Check projected budget before layer;drop m20 first thenm8. Leave missing cells NOT RUN;no redraw or partial n256 verdict.',
      validation='Every packet codec roundtrip1027,range0..82,zero adjacent doubles,exact lengths/all36opening relations,1152/1120opportunities;balanced languages/all9books,globallydistinct keys,paired sources. Independent short NumPy b,T_b,flatness,allS2 fields on20 seededrandom main packets;8complete byte replays.',
      threads=old['threads'],clock='UTC start11:27:57Z,charge maxUTC andmonotonic+setup;before/after stages,10800s includes closeout;Mac never sleeps',
      owned=['results/b_s2_source_sweep_20261029/','notes/B_S2_SOURCE_SWEEP_20261029.md','notes/pending/step97_IDEAS_ROWS.md'],
      preservation='Read-only historical inputs. No raw/cachedEye read/hash,newEye computation,C6,action-shape/N1/N2 tests,fitting,readable search,gate credit,SIGNAL,Tier2. No shared ledger/README/AGENTS/maps or otherpending edits;otherclones read-only. All writes/tmp/cache tasklocal;no installs/downloads/externalposts/login/game/processintervention/settings/powerlogs.')
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 protocol frozen checkpoint')

def geometry(q,p):
    assert q['roundtrip_characters']==1027 and q['doubles']==0
    assert list(map(len,q['S']))==p['framing']['lengths']
    assert all(0<=x<83 for s in q['S'] for x in s)
    assert all(a!=b for s in q['S'] for a,b in zip(s,s[1:]))
    lcps=[next((t for t,(a,b) in enumerate(zip(s,u)) if a!=b),min(len(s),len(u))) for i,s in enumerate(q['S']) for u in q['S'][i+1:]]
    assert lcps==p['framing']['opening_pairwise']
    assert q['values']['opportunities32']==1152 and q['values']['drop_opportunities32']==1120

def oracles():
    p=verify();clock('Stage1 oracles and armA before')
    spec=[dict(path=p['history']['90'][a],line=1,detect=False,step=90) for a in 'BCDE']
    old94=rows(p['history']['94']['packets'])
    for law,count in [('m12',1),('m16',2),('m20',1)]:
        spec += [dict(path=p['history']['94']['packets'],line=i+1,detect=True,step=94) for i,q in [(i,q) for i,q in enumerate(old94) if q['law']==law][:count]]
    src=GEN/'oracle_spec.json';src.write_text(json.dumps(spec)+'\n');dst=GEN/'oracles_node.json'
    node('oracles',src,dst);r=json.loads(dst.read_text());replays=rows(str(dst)+'.packets.jsonl')
    oldscores={(s['law'],s['trial']):s for s in rows(p['history']['94']['scores'])};checks=[]
    for q,item in zip(replays,spec):
        geometry(q,p);s,_=C.scalars(q['S'],q['H']);ind,vals=independent(q)
        assert vals==q['values']
        assert all(abs(ind[k]-s[k])<1e-9 for k in ind)
        if item['step']==94:
            full,_=C.score(q);full.update(law=q['law'],trial=q['trial'],key_hash=q['key_hash'],language=q['language'])
            assert full==oldscores[q['law'],q['trial']]
        checks.append(dict(step=item['step'],arm=q['arm'],law=q['law'],trial=q['trial'],b=s['b'],b_hex=s['b'].hex(),S2=q['values']['S2'],all_stored_fields_exact=True,independent_NumPy_exact_within_1e9=True,b_historically_saved=item['step']==94))
    arms={}
    for a in 'BCDE':
        old=rows(p['history']['90'][a]);passed=True
        try:
            for q in old:geometry(q,p)
        except AssertionError:passed=False
        arms[a]=dict(retained=passed,checked_packets=len(old),reason='exact36opening relations and body lengths' if passed else 'incompatible geometry;dropped')
    save('ORACLES.json',dict(pass_oracles=True,node=r,checks=checks,arms=arms,step90_b_note='No historical b was stored;original saved ciphertext and byte-identical replay independently rescore. Step94 all saved score fields exact.'))
    summary={};out=[]
    for step,laws in [('92',['m8','m16']),('94',['m12','m16','m20'])]:
        ps=[q for q in rows(p['history'][step]['packets']) if q['law'] in laws]
        ss={(s['law'],s['trial']):s for s in rows(p['history'][step]['scores'])}
        for law in laws:
            qs=[q for q in ps if q['law']==law];vv=[]
            for q in qs:
                s=ss[law,q['trial']];b=C.scalars(q['S'],q['H'])[0]['b'];assert b==s['b']
                assert independent(q)[1]==q['values']
                vv.append(dict(step=step,law=law,trial=q['trial'],key_hash=q['key_hash'],b=b,S2=q['values']['S2']))
            out+=vv
            summary[step+'_'+law]=dict(n=len(qs),corner=cp(sum(x['b']>=C.SCALARS['b'] and x['S2']<=66 for x in vv),len(vv)),b_tail=cp(sum(x['b']>=C.SCALARS['b'] for x in vv),len(vv)),b=dist([x['b'] for x in vv],C.SCALARS['b']),S2=dist([x['S2'] for x in vv],66))
    with (GEN/'armA_values.jsonl').open('x') as f:
        for x in out:f.write(json.dumps(x)+'\n')
    save('ARM_A_CORNER.json',dict(cells=summary,no_redraw=True,all_saved_b_and_S2_rechecked=True))
    clock('Stage1 oracles armA PASS checkpoint')

def generate(label,arm,laws,n,base):
    jobs=[dict(law=law,trial=t,key_trial=t,arm=arm,stage=label) for t in balanced(base,n) for law in laws]
    src=GEN/(label+'_'+arm+'_jobs.json');src.write_text(json.dumps(jobs)+'\n')
    dst=GEN/(label+'_'+arm+'_packets.jsonl');node('batch',src,dst)
    return rows(dst)
def scalars(label,ps):
    result=[]
    with (GEN/(label+'_scores.jsonl')).open('x') as f:
        for q in ps:
            s,_=C.scalars(q['S'],q['H']);s.update(arm=q['arm'],law=q['law'],trial=q['trial'],key_hash=q['key_hash'],language=q['language'],S2=q['values']['S2'],drop_E1W1=q['values']['drop_E1W1'])
            result.append(s);f.write(json.dumps(s)+'\n')
    return result

def pilot():
    p=verify();assert read('ORACLES.json')['pass_oracles'];clock('Stage2 binding pilot before')
    retained=[a for a,x in read('ORACLES.json')['arms'].items() if x['retained']];cells={};tests={};allps=[];allss=[]
    for arm in retained:
        clock('Stage2 '+arm+' before')
        laws=['m8','m16']+(['full'] if arm=='B' else [])
        ps=generate('pilot',arm,laws,64,p['namespaces']['pilot'][arm]);ss=scalars('pilot_'+arm,ps);allps+=ps;allss+=ss
        for law in laws:
            qs=[x for x in ss if x['law']==law];cells[arm+'_'+law]=dict(b=dist([s['b'] for s in qs],C.SCALARS['b']),S2=dist([s['S2'] for s in qs],66))
        test=mw([s['S2'] for s in ss if s['law']=='m8'],[s['S2'] for s in ss if s['law']=='m16'])
        test['pass']=test['p']<.01;tests[arm]=test
        clock('Stage2 '+arm+' checkpoint')
        save('PILOT.json',dict(status='IN PROGRESS',cells=cells,S2_tests=tests))
    kept=[a for a in retained if tests[a]['pass']]
    btest=mw([s['b'] for s in allss if s['arm']=='B' and s['law']=='full'],[s['b'] for s in allss if s['arm']=='B' and s['law']=='m8'],'less') if 'B' in retained else dict(p=1,reason='B unavailable')
    btest['pass']=btest['p']<.01;passed=btest['pass'] and len(kept)>=2
    save('PILOT.json',dict(status='PASS' if passed else 'too weak to tell',pass_gate=passed,cells=cells,S2_tests=tests,b_full_less_m8=btest,retained_arms=kept,dropped_arms=[a for a in 'BCDE' if a not in kept],fresh_packets=len(allps)))
    clock('Stage2 pilot '+str(passed)+' checkpoint')

def cell_summary(ss):
    from scipy.stats import spearmanr
    scalar={k:dist([s[k] for s in ss],eye) for k,eye in C.SCALARS.items()}
    s2=dist([s['S2'] for s in ss],66);drop=dist([s['drop_E1W1'] for s in ss],48)
    failed=[k for k,d in scalar.items() if not d['inside']]+([] if s2['inside'] else ['S2'])+(['doubles'] if sum(s['doubles'] for s in ss) else [])
    rho=spearmanr([s['b'] for s in ss],[s['S2'] for s in ss])
    return dict(n=len(ss),scalars=scalar,b=scalar['b'],S2=s2,drop_E1W1=drop,b_tail=cp(sum(s['b']>=C.SCALARS['b'] for s in ss),len(ss)),corner=cp(sum(s['b']>=C.SCALARS['b'] and s['S2']<=66 for s in ss),len(ss)),spearman_b_S2=dict(rho=float(rho.statistic),p=float(rho.pvalue),descriptive=True),failed_items=failed,structure_eligible=not failed,FIT=False,verdict='pending structure' if not failed else 'no FIT (scalar/S2)')

def main_run():
    p=verify();pilot=read('PILOT.json');assert pilot['pass_gate'];clock('Stage3 main before')
    arms=pilot['retained_arms'];cells={};cards={};timings=[];omitted=[]
    for law in ['m12','m16','m8','m20']:
        now=clock('Stage3 '+law+' layer budget before')
        per=max(timings+[.5]);project=per*256*len(arms)*2
        if now+project+900>=10800:
            if law in ['m20','m8']:omitted += [a+'_'+law for a in arms];continue
            raise RuntimeError('core cohorts cannot fit remaining cap')
        for arm in arms:
            before=clock('Stage3 '+arm+' '+law+' before')
            label='main_'+law
            ps=generate(label,arm,[law],256,p['namespaces']['main'][arm]);ss=scalars(label+'_'+arm,ps)
            key=arm+'_'+law;cell=cell_summary(ss)
            if cell['structure_eligible']:
                full=[]
                with (GEN/(label+'_'+arm+'_structure.jsonl')).open('x') as f:
                    for i,q in enumerate(ps):
                        s,_=C.score(q);full.append(s);f.write(json.dumps(s)+'\n')
                        if (i+1)%64==0:clock('Stage3 '+key+' structure '+str(i+1))
                card=C.summarize(full);cards[key]=card
                cell['failed_items']=card['failed'];cell['FIT']=card['pass'];cell['verdict']='FIT' if cell['FIT'] else 'no FIT (structure)'
            cells[key]=cell
            save('CARDS.json',dict(cells=cards,structured_cells_only=True,rule=p['card_rule']))
            save('CELLS.json',dict(status='IN PROGRESS',cells=cells,not_run=omitted))
            after=clock('Stage3 '+arm+' '+law+' checkpoint');timings.append((after-before)/256)
    history=rows(GEN/'armA_values.jsonl');effects={}
    for key,cell in cells.items():
        arm,law=key.split('_');ss=rows(GEN/('main_'+law+'_'+arm+'_scores.jsonl'))
        comps={'pooled':[x for x in history if x['law']==law]}
        for step in ['92','94']:
            v=[x for x in history if x['law']==law and x['step']==step]
            if v:comps[step]=v
        effects[key]={}
        for name,aa in comps.items():
            tests={v:{d:mw([s[v] for s in ss],[s[v] for s in aa],d) for d in ['greater','less']} for v in ['b','S2']}
            directions={v:('up' if tests[v]['greater']['U']>len(ss)*len(aa)/2 else 'down' if tests[v]['greater']['U']<len(ss)*len(aa)/2 else 'tie') for v in ['b','S2']}
            effects[key][name]=dict(n_A=len(aa),tests=tests,directions=directions,relation='same' if directions['b']==directions['S2'] else 'opposite' if 'tie' not in directions.values() else 'tie')
    hist=read('ARM_A_CORNER.json')['cells']
    source=any(c['FIT'] and c['corner']['k']>=13 for c in cells.values())
    robust=not omitted and len(cells)==4*len(arms) and all(c['corner']['k']<=5 for c in list(cells.values())+list(hist.values()))
    reading='SOURCE-RESOLVED' if source else 'TENSION ROBUST' if robust else 'MIXED'
    save('CELLS.json',dict(status='COMPLETE',cells=cells,not_run=omitted,reading=reading,per_arm_FIT={a:[key.split('_')[1] for key,c in cells.items() if key.startswith(a+'_') and c['FIT']] for a in arms},arm_effects=effects,highest_corner=sorted(cells,key=lambda k:cells[k]['corner']['k'],reverse=True),historical_cells_in_reading=list(hist),descriptive_effects=True))
    clock('Stage3 main complete '+reading+' checkpoint')

def validation():
    p=verify();clock('Stage4 validation before');allps=[];cohorts={};sources=collections.defaultdict(set)
    for f in sorted(GEN.glob('*_packets.jsonl')):
        if not f.name.startswith(('pilot_','main_')):continue
        ps=rows(f);allps+=ps
        for q in ps:
            geometry(q,p);key=q['stage']+'_'+q['arm']+'_'+q['law'];cohorts.setdefault(key,[]).append(q)
            sources['pilot' if q['stage']=='pilot' else 'main',q['arm'],q['trial']].add(q['source_hash'])
    assert all(len(x)==1 for x in sources.values())
    assert len({q['key_hash'] for q in allps})==len(allps)
    cc={}
    for key,qs in cohorts.items():
        langs=collections.Counter(q['language'] for q in qs);books=collections.Counter(str(q['book']['id']) for q in qs)
        assert langs['en']==langs['fi'] and len(books)==9
        cc[key]=dict(n=len(qs),languages=dict(langs),books=dict(books),distinct_keys=len(qs))
    main=[q for q in allps if q['stage'].startswith('main_')]
    checks=[];maxerr=0
    for q in random.Random(p['namespaces']['validation']).sample(main or allps,20):
        s,_=C.scalars(q['S'],q['H']);ind,values=independent(q);assert values==q['values']
        err={k:abs(s[k]-v) for k,v in ind.items()};assert max(err.values())<1e-9;maxerr=max(maxerr,max(err.values()))
        checks.append(dict(arm=q['arm'],law=q['law'],trial=q['trial'],errors=err,all_S2_fields_exact=True))
    chosen=random.Random(p['namespaces']['validation']+1).sample(main or allps,8)
    jobs=[{k:q[k] for k in ['law','trial','key_trial','arm','stage']} for q in chosen]
    src=GEN/'validation_replay_jobs.json';src.write_text(json.dumps(jobs)+'\n');dst=GEN/'validation_replay_packets.jsonl';node('batch',src,dst)
    actual=dst.read_text().splitlines();original={}
    for f in sorted(GEN.glob('*_packets.jsonl')):
        if f.name.startswith(('pilot_','main_')):
            for line in f.open():
                q=json.loads(line);original[q['stage'],q['arm'],q['law'],q['trial']]=line.rstrip('\n')
    replay=[]
    for q,line in zip(chosen,actual):
        old=original[q['stage'],q['arm'],q['law'],q['trial']];assert line==old
        replay.append(dict(arm=q['arm'],law=q['law'],trial=q['trial'],byte_exact=True,sha256=hashlib.sha256((line+'\n').encode()).hexdigest()))
    io=[json.loads(f.read_text()) for f in GEN.glob('*.IO.json')]
    forbidden=[s for x in io for s in x['files'] if '/scratch/' in s or s.endswith('/data/derived/messages.json') or 'EYE_REPEAT_MAP' in s or '/c6_cause_20261029/' in s or '/marathon9_20261029/' in s]
    assert not forbidden
    save('VALIDATION.json',dict(pass_validation=True,fresh_packets=len(allps),characters=len(allps)*1027,all_roundtrip_geometry_openings_range_doubles=True,paired_sources=True,globally_distinct_keys=True,cohorts=cc,independent_NumPy=checks,max_error=maxerr,byte_replays=replay,io_audits=len(io),forbidden_reads=forbidden,all_historical_pins_unchanged=True,no_Eye_computation=True))
    clock('Stage4 validation PASS checkpoint')

def manifest():
    verify();clock('bulk manifest checkpoint');files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),ignored_bulk=True))

if __name__=='__main__':
    dict(freeze=freeze,oracles=oracles,pilot=pilot,main=main_run,validation=validation,manifest=manifest)[sys.argv[1]]()
