"""Step100, one controller and one awaited single-thread child; synthetic only."""
import os
for _v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v]='1'
import collections, datetime as dt, hashlib, json, math, random, re, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
L1=Path('/Users/vycdev/code/NoitaEyePuzzle');L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
M9=ROOT/'results/marathon9_20261029';R94=L2/'results/finite_m_refine_20261029';R92=L2/'results/finite_m_card_s2_20261029';R96=L1/'results/c6_cause_20261029'
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=GEN
save=C.save;clock=C.checkpoint
from scipy import stats
EYE_B=110.9041095890411;CORNER_B=110.904109589;EYE_C6=32.5091324
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(x) for x in Path(p).open()]
def pin(p):
    p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def auth(p,manifest):
    z=pin(p);v=read(manifest);xs=v['files']
    expected=next(x for x in xs if x['path'].endswith('/generated/'+Path(p).name))
    assert (z['bytes'],z['sha256'])==(expected['bytes'],expected['sha256']),str(p)
    return z
def node(mode,spec,label):
    remain=10800-clock(mode+' before worker')-300;assert remain>0
    src=GEN/(label+'_jobs.json');src.write_text(json.dumps(spec)+'\n');dst=GEN/(label+('.json' if mode in ['saved','calibration'] else '.jsonl'))
    with (GEN/(label+'.log')).open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remain)],cwd=ROOT,env=C.env(),stdout=f,stderr=f,timeout=remain,check=True)
    return dst
def balanced(base,n):
    en=[];fi=[]
    while min(len(en),len(fi))<n//2:
        q=en if base%9<3 else fi
        if len(q)<n//2:q.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def dist(xs,eye=None):
    n=len(xs);lo,hi=C.quantile(xs,.025),C.quantile(xs,.975)
    z=dict(n=n,median=C.quantile(xs,.5),central95=[lo,hi],ranks=[math.ceil(.025*n),math.ceil(.975*n)])
    if eye is not None:z.update(eye=eye,inside=lo<=eye<=hi,le=sum(x<=eye for x in xs),ge=sum(x>=eye for x in xs),rank_interval=[1+sum(x<eye for x in xs),sum(x<=eye for x in xs)],add_one_upper=(1+sum(x>=eye for x in xs))/(n+1))
    return z
def cp(k,n):return [float(stats.beta.ppf(.025,k,n-k+1)) if k else 0.,float(stats.beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def count(k,n):return dict(k=k,n=n,proportion=k/n,CP95=cp(k,n))
def corner_summary(rs):
    n=len(rs);k=sum(x['b']>=CORNER_B and x['S2']<=66 for x in rs);t=sum(x['b']>=CORNER_B and x['S2']<=66 and x['C6']>=EYE_C6 for x in rs)
    return dict(n=n,b=dist([x['b'] for x in rs],EYE_B),b_tail=count(sum(x['b']>=EYE_B for x in rs),n),S2=dist([x['S2'] for x in rs],66),C6=dist([x['C6'] for x in rs],EYE_C6),corner=count(k,n),triple_corner=count(t,n))
def stage1():
    clock('Stage1 before saved oracles and screen')
    paths=[(M9/'generated/main_packets.jsonl',M9/'GENERATED_MANIFEST.json'),(M9/'generated/main_completed_scores.jsonl',M9/'GENERATED_MANIFEST.json'),(R92/'generated/main_packets.jsonl',R92/'GENERATED_MANIFEST.json'),(R92/'generated/main_scores.jsonl',R92/'GENERATED_MANIFEST.json'),(R94/'generated/main_packets.jsonl',R94/'GENERATED_MANIFEST.json'),(R94/'generated/main_scores.jsonl',R94/'GENERATED_MANIFEST.json'),(R96/'generated/m_reference_packets.jsonl',R96/'GENERATED_MANIFEST.json')]
    authenticated=[auth(p,m) for p,m in paths]
    target=read(M9/'CALIBRATION.json')['mean']
    z=read(node('saved',dict(packets=str(paths[0][0]),step92=str(paths[2][0]),c6_reference=str(paths[-1][0]),target=target),'saved_screen'))
    old={(x['id'],x['trial']):x for x in rows(paths[1][0])};checks=[]
    chosen=[p for p in rows(paths[0][0]) if p['id']=='C3'][:4]
    for p in chosen:
        s,_=C.score(p);s.update(id=p['id'],trial=p['trial'],key_hash=p['key_hash'],language=p['language']);assert s==old[p['id'],p['trial']]
        checks.append(dict(trial=p['trial'],all_card_fields_exact=True,float_hex={k:s[k].hex() for k in C.SCALARS}))
    save('ORACLES.json',dict(**z['oracles'],card=checks,authenticated=authenticated))
    cells={ident:corner_summary([r for r in z['rows'] if r['id']==ident]) for ident in ['C3','BR','AT','RG','LC','CH8']}
    references={}
    for label,base,laws in [('step94',R94,['m12','m16']),('step92',R92,['m16'])]:
        scores={(r['law'],r['trial']):r for r in rows(base/'generated/main_scores.jsonl')}
        for law in laws:
            rs=[dict(b=scores[p['law'],p['trial']]['b'],S2=p['values']['S2'],C6=0.) for p in rows(base/'generated/main_packets.jsonl') if p['law']==law and p.get('arm')=='A']
            assert len(rs)==256,(label,law,len(rs))
            references[label+'_'+law]=dict(n=len(rs),b_tail=count(sum(r['b']>=EYE_B for r in rs),len(rs)),corner=count(sum(r['b']>=CORNER_B and r['S2']<=66 for r in rs),len(rs)),S2=dist([r['S2'] for r in rs],66))
    c6=read(R96/'M_REFERENCE.json')['cohorts']
    save('SAVED_SCREEN.json',dict(descriptive_only=True,cells=cells,transposition_references=references,C6_references={k:c6[k]['C6'] for k in ['m8','m16']}))
    clock('Stage1 complete checkpoint')
def calibration():
    clock('Stage2 before m12 calibration')
    assert read(OUT/'ORACLES.json')['pass']
    z=read(node('calibration',dict(packets=str(R94/'generated/main_packets.jsonl')),'calibration'))
    save('CALIBRATION.json',dict(C3_12=z,C3_16=read(M9/'CALIBRATION.json'),method='Same marathon9 adjacent 3-cycle-count mixture, each size held fixed through legality rejection. C3-16 exact prior preserved.'))
    clock('Stage2 calibration complete checkpoint')
def freeze():
    clock('Stage2 before protocol freeze');assert not (OUT/'PROTOCOL.json').exists()
    cal=read(OUT/'CALIBRATION.json');old=read(M9/'PROTOCOL.json')
    # Authenticate the historical implementation and public books against its original pins.
    pins=[]
    for x in old['pins']:
        p=Path(x['path']);p=p if p.is_absolute() else ROOT/p
        if p.suffix in ['.py','.cjs','.cpp'] or any(str(p)==str(L1/b['path']) for b in old['books']):
            z=pin(p);assert (z['bytes'],z['sha256'])==(x['bytes'],x['sha256']);pins.append(z)
    for p in [OUT/'worker.cjs',OUT/'run.py',L1/'scripts/b_decomposition_20261029.cjs',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',M9/'PROTOCOL.json',M9/'CALIBRATION.json',OUT/'CALIBRATION.json',OUT/'ORACLES.json',OUT/'SAVED_SCREEN.json']:
        pins.append(pin(p))
    assert pin(ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')['sha256']=='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb'
    assert pin(M9/'PROTOCOL.json')['sha256']=='e88a9c411fd434dfba116b83a948553e8cff13c2c03e8be6ba9b8e5c0e27ea03'
    for x in read(OUT/'ORACLES.json')['authenticated']:assert pin(x['path'])==x;pins.append(x)
    p=dict(task='step100 lane3 C3 replication and corner, synthetic only',start_utc=read(OUT/'CLOCK_BASE.json')['start_utc'],frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,
      targets={'C3-12':cal['C3_12']['mean'],'C3-16':cal['C3_16']['mean']},namespaces={'pilot':100010000,'main':100100000},
      source='Unchanged imported step76 totalEye(trial,.6), all nine original books read only from lane1; balanced English/Finnish; same source trials across arms.',books=old['books'],
      model='Imported unchanged marathon9 key(C3), codec, packet; same step90 base-key factory, rejection, adjacent cycle-count mixture and random streams. Only lighter target differs. No new transposition plants.',
      pilot='64 fresh plants each. Two-sided scipy ks_2samp method=auto for b and S2 C3-16 against saved main128 C3, both p>.01 or STOP. Two-sided asymptotic Mann-Whitney S2 C3-12 versus C3-16, continuity/tie correction p<.01; if fails main C3-16 only. All exact roundtrips, zero doubles.',
      main='256 fresh per proceeding arm, paired source draws, balanced128EN128FI, all9books; retain every draw. Card-v2 all scalar ranks7/250 inclusive; each structure item>=26/256, triangles need zero failures, doubles kill. JOINT=card AND S2=66 inside ranks7/250. Unchanged scorer imports.',
      corner={'b_at_least':CORNER_B,'S2_at_most':66},triple_corner={'also_C6_at_least':EYE_C6},stored_values={'b':EYE_B,'C6':EYE_C6,'S2':66,'S2_opportunities':1152,'drop48':48,'drop_opportunities':1120},
      reading='RESOLVES iff corner>=10/256 AND triple>=5/256 AND JOINT AND C6 Eye inside7/250; LIKE-m16 iff corner<=4/256; WEAK otherwise.',
      statistics='Exact two-sided Clopper-Pearson95 for corner/triple and b tails; Fisher exact two-sided versus saved step94 A m12/m16 and step92 A m16 descriptive. Spearman b,S2 and C6,S2. Median and central95 inverse empirical CDF. Eye rank interval [1+#<Eye,#<=Eye] permits an empty integer interval when between observations; le/ge also reported.',
      splits='b tails and b containment by language and each of9 leave-one-book-out subsets, ranks ceil(.025n),ceil(.975n); flip count compares each split b containment to pooled b containment, descriptive only.',
      validation='16 seeded-random main packets per arm independently physical-position decoded; at least16 seeded-random main packets b,C6,S2 independently recomputed with maximum scalar difference<1e-9. All pin hashes unchanged. Every generated packet supplied-key roundtrips and has no adjacent doubles.',
      access='Only stored Eye card values and supplied b,C6,S2,drop48. No raw/cached Eye arrays, private fixture, scratch search, Eye fitting, source arms B-E, displaced-text arms, transposition sweeps, external research post, game, system/power changes or other-process intervention.',
      threads='One controller plus one awaited single-thread Node worker, numerical pools1, no subagents.',owned=['results/c3_shape_replication_20261029/','notes/C3_SHAPE_REPLICATION_20261029.md','notes/pending/step100_IDEAS_ROWS.md'],pins=pins)
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage2 protocol frozen checkpoint')
def verify():
    p=read(OUT/'PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p
def generate(stage,arms,n):
    p=verify();jobs=[dict(arm=a,trial=t,stage=stage) for t in balanced(p['namespaces'][stage],n) for a in arms]
    return rows(node('batch',dict(targets=p['targets'],jobs=jobs),stage+'_packets'))
def score(stage,ps):
    ss=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for j,p in enumerate(ps):
            s,_=C.score(p);s.update(arm=p['arm'],trial=p['trial'],language=p['language'],book=p['book'],S2=p['values']['S2'],C6=p['metrics']['C6'])
            assert s['b']==p['metrics']['b'];f.write(json.dumps(s)+'\n');ss.append(s)
            if (j+1)%32==0:clock(stage+' score '+str(j+1))
    return ss
def pilot():
    clock('Stage3 before pilot');ps=generate('pilot',['C3-12','C3-16'],64);ss=score('pilot',ps)
    old=rows(GEN/'saved_screen.json') if False else read(GEN/'saved_screen.json')['rows'];old=[x for x in old if x['id']=='C3']
    by={a:[x for x in ss if x['arm']==a] for a in ['C3-12','C3-16']};tests={}
    for k in ['b','S2']:
        z=stats.ks_2samp([s[k] for s in by['C3-16']],[s[k] for s in old],alternative='two-sided',method='auto');tests[k]=dict(D=float(z.statistic),p=float(z.pvalue))
    u=stats.mannwhitneyu([x['S2'] for x in by['C3-12']],[x['S2'] for x in by['C3-16']],alternative='two-sided',method='asymptotic',use_continuity=True)
    replication=all(x['p']>.01 for x in tests.values());separate=float(u.pvalue)<.01
    result=dict(n_per_arm=64,replication=tests,replication_pass=replication,separation=dict(U=float(u.statistic),p=float(u.pvalue),pass_separation=separate),proceed=['C3-12','C3-16'] if replication and separate else ['C3-16'] if replication else [],cells={a:corner_summary(x) for a,x in by.items()},roundtrip_packets=len(ps),roundtrip_characters=len(ps)*1027,doubles=sum(x['doubles'] for x in ps))
    save('PILOT.json',result);clock('Stage3 complete checkpoint')
def main():
    clock('Stage4 before main');arms=read(OUT/'PILOT.json')['proceed'];assert arms,'STOP pilot replication failure'
    ps=generate('main',arms,256);ss=score('main',ps);cells={};splits={}
    refs=read(OUT/'SAVED_SCREEN.json')['transposition_references']
    for a in arms:
        q=[x for x in ps if x['arm']==a];sr=[x for x in ss if x['arm']==a];z=corner_summary(sr);card=C.summarize(sr);joint=card['pass'] and z['S2']['inside'];k=z['corner']['k'];t=z['triple_corner']['k']
        z.update(card=card,JOINT=joint,drop48=dist([x['values']['drop_E1W1'] for x in q],48),Spearman_b_S2=float(stats.spearmanr([x['b'] for x in sr],[x['S2'] for x in sr]).statistic),Spearman_C6_S2=float(stats.spearmanr([x['C6'] for x in sr],[x['S2'] for x in sr]).statistic),reading='RESOLVES' if k>=10 and t>=5 and joint and z['C6']['inside'] else 'LIKE-m16' if k<=4 else 'WEAK',displaced_mean=sum(v for p in q for v in p['displaced'])/sum(len(p['displaced']) for p in q))
        z['Fisher_descriptive']={name:dict(p=float(stats.fisher_exact([[k,256-k],[r['corner']['k'],r['n']-r['corner']['k']]],alternative='two-sided').pvalue),reference_corner=r['corner']) for name,r in refs.items()}
        lang={language:dict(b=dist([x['b'] for x in sr if x['language']==language],EYE_B),b_tail=count(sum(x['b']>=EYE_B for x in sr if x['language']==language),128)) for language in ['en','fi']}
        lobo={}
        for book in sorted({x['book']['id'] for x in sr}):
            subset=[x for x in sr if x['book']['id']!=book];d=dist([x['b'] for x in subset],EYE_B)
            lobo[str(book)]=dict(n=len(subset),b=d,b_tail=count(sum(x['b']>=EYE_B for x in subset),len(subset)),flip=d['inside']!=z['b']['inside'])
        flips=sum(x['flip'] for x in lobo.values());z['LOBO_flips']=flips;cells[a]=z;splits[a]=dict(languages=lang,LOBO=lobo,flips=flips)
    save('MAIN.json',dict(cells=cells,n_per_arm=256));save('LOBO.json',splits);clock('Stage4 complete checkpoint')
def invert(p):
    out=[0]*len(p)
    for i,x in enumerate(p):out[x]=i
    return out
def independent(S):
    # b via direct Pearson sum; C6 via b minus weighted within-row deviations.
    U=[s[o:] for s,o in zip(S,C.OPEN)];n=[len(s) for s in U];N=sum(n);ct=[collections.Counter(s) for s in U];pooled=sum(ct,collections.Counter())
    b=math.fsum((pooled[a]-N/83)**2/(N/83) for a in range(83))
    within=math.fsum((r[a]-ni/83)**2*83/N for r,ni in zip(ct,n) for a in range(83));c6=b-within
    total=drop=opp=dopp=0
    for i in range(9):
        for j in range(i+1,9):
            m=min(len(S[i]),len(S[j]));d=next((x for x in range(m) if S[i][x]!=S[j][x]),m)
            if not 0<d<m:continue
            indices=range(d+1,min(m,d+33));k=sum(S[i][x]==S[j][x] for x in indices);total+=k;opp+=len(indices)
            if (i,j)!=(0,1):drop+=k;dopp+=len(indices)
    return dict(b=b,C6=c6,S2=total,drop48=drop,opportunities=opp,drop_opportunities=dopp)
def validate():
    clock('Stage5 before independent validation');p=verify();ps=rows(GEN/'main_packets.jsonl');pil=rows(GEN/'pilot_packets.jsonl');arms=read(OUT/'PILOT.json')['proceed'];rng=random.Random(100300000);chosen=[]
    for a in arms:chosen+=rng.sample([q for q in ps if q['arm']==a],16)
    exported=rows(node('export',dict(targets=p['targets'],jobs=[{k:q[k] for k in ['arm','trial','key_hash','source_hash']} for q in chosen]),'validation_keys'))
    by={(x['arm'],x['trial']):x for x in exported};physical=[];errors=[]
    for q in chosen:
        x=by[q['arm'],q['trial']];k=x['key'];invs=[invert(u) for u in k['actions']];characters=0
        for body,plain in zip(q['S'],x['plaintext']):
            pos=invert(k['deck']);decoded=[]
            for face in body:
                a=k['read'].index(pos[face]);decoded.append(a);pos=[invs[a][v] for v in pos]
            assert decoded==plain;characters+=len(decoded)
        v=independent(q['S']);assert v['S2']==q['values']['S2'] and v['drop48']==q['values']['drop_E1W1'];assert v['opportunities']==1152 and v['drop_opportunities']==1120
        err=max(abs(v[k]-q['metrics'][k]) for k in ['b','C6']);assert err<1e-9,err;errors.append(err)
        physical.append(dict(arm=q['arm'],trial=q['trial'],characters=characters,physical_position_decode_exact=True,independent_b_C6_S2=True,maximum_scalar_error=err))
    cohorts={}
    for stage,packets in [('pilot',pil),('main',ps)]:
        paired=collections.defaultdict(set)
        for q in packets:
            paired[q['trial']].add(q['source_hash']);assert q['doubles']==0 and q['roundtrip_characters']==1027
            assert all(a!=b for s in q['S'] for a,b in zip(s,s[1:]));assert list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
            assert q['values']['opportunities32']==1152 and q['values']['drop_opportunities32']==1120
        assert all(len(x)==1 for x in paired.values())
        for a in {q['arm'] for q in packets}:
            sub=[q for q in packets if q['arm']==a];languages=dict(collections.Counter(q['language'] for q in sub));assert languages['en']==languages['fi'];assert len({q['book']['id'] for q in sub})==9;assert len({q['key_hash'] for q in sub})==len(sub)
            cohorts[stage+'/'+a]=dict(n=len(sub),languages=languages,books=dict(collections.Counter(q['book']['id'] for q in sub)))
    verify();save('VALIDATION.json',dict(pass_validation=True,packets=len(ps)+len(pil),roundtrip_characters=(len(ps)+len(pil))*1027,doubles=0,physical_packets_per_arm=16,physical=physical,independent_scalars_S2_packets=len(chosen),maximum_scalar_error=max(errors),cohorts=cohorts,paired_sources=True,all_source_and_model_pins_unchanged=True,Eye_reads_hashes_fits=0,readable_Eye_text=False,recovery_gate_credit=0))
    clock('Stage5 complete checkpoint')
def manifest():
    clock('before bulk manifest');files=[pin(x) for x in sorted(GEN.rglob('*')) if x.is_file() and not any(s in x.parts for s in ['cache','tmp','pycache'])]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),ignored_bulk_only=True));clock('manifest complete checkpoint')
if __name__=='__main__':
    {'stage1':stage1,'calibration':calibration,'freeze':freeze,'pilot':pilot,'main':main,'validate':validate,'manifest':manifest,'verify':verify}[sys.argv[1]]()
