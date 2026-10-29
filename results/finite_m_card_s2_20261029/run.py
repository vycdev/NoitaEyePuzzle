"""Step92 finite-m card + S2; task-owned controller, two processes maximum."""
import os
for _k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import ast, collections, datetime as dt, hashlib, json, math, random, re, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
GEN=OUT/'generated'
MAIN=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=dt.datetime.fromisoformat('2026-10-29T10:51:25+00:00')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=GEN
save=C.save
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def filefor(rel):
    return ROOT/rel if (ROOT/rel).exists() else MAIN/rel
def balanced(base,n):
    en,fi=[],[]
    while len(en)<n//2 or len(fi)<n//2:
        a=en if base%9<3 else fi
        if len(a)<n//2:a.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def clock(stage):return C.checkpoint(stage)
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    p=read('PROTOCOL.json')
    for x in p['pins']:
        assert pin(x['path'])==x,x['path']
    return p
def function_text(path,name):
    s=path.read_text();start=s.index('function '+name+'(');a=s.index('{',start);d=1;i=a+1
    while d:
        d+=(s[i]=='{')-(s[i]=='}');i+=1
    return re.sub(r'\s+','',re.sub(r'//[^\n]*','',s[start:i]))
def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    for n in ('tmp','cache','logs'):(GEN/n).mkdir(parents=True,exist_ok=True)
    anchor=dt.datetime.now(dt.timezone.utc)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),anchor_utc=anchor.isoformat(),monotonic=time.monotonic(),cap_seconds=10800))
    clock('Stage0 before freeze')
    code={OUT/'worker.cjs',OUT/'run.py',ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'scripts/s2_full_rejection_20261029.cjs',ROOT/'results/route_lock_followup_20261029/worker.cjs'}
    todo=list(code)
    while todo:
        p=todo.pop()
        if p.suffix!='.cjs':continue
        s=p.read_text()
        deps=[(p.parent/x).resolve() for x in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",s)]
        deps += [ROOT/'scripts'/x for x in re.findall(r"(?:SCRIPTS\+|ROOT\+'/scripts/)(?:['\"])?([^'\"]+\.cjs)",s)]
        # Task worker uses ROOT plus literal /scripts/... or /results/....
        deps += [ROOT/x for x in re.findall(r"require\(ROOT\+['\"]/([^'\"]+)['\"]\)",s)]
        for x in deps:
            if x not in code:code.add(x);todo.append(x)
    historical89=json.loads((ROOT/'results/route_lock_followup_20261029/PROTOCOL.json').read_text())
    for x in historical89['code']:assert pin(x['path'])['sha256']==x['sha256'],x['path']
    historical90=json.loads((ROOT/'results/s2_full_rejection_20261029/PROTOCOL.json').read_text())
    for x in historical90['preservation']:
        if x['path'].endswith('.cjs') and (ROOT/x['path']).exists():assert pin(x['path'])['sha256']==x['sha256'],x['path']
    names=['quantile','flat','midranks','rho','scalars','exact_ae','directed','noncommuting','triangles','closures','score','summarize']
    def bodies(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
    a,b=bodies(ROOT/'scripts/card_redteam_20261029.py'),bodies(ROOT/'scripts/marathon8b_card_20261029.py')
    assert all(a[n]==b[n] for n in names)
    assert function_text(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs','totalEye')==function_text(ROOT/'scripts/marathon8b_sampler_20261029.cjs','totalEye')
    assert function_text(ROOT/'scripts/mixing_dial_flatness_20261029.cjs','makeKey')==function_text(ROOT/'scripts/marathon8b_deckkeys_20261029.cjs','makeKey')
    books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    for b in books:assert pin(MAIN/b['path'])['sha256']==b['sha256']
    old90=filefor('results/s2_full_rejection_20261029/generated/descriptive_A_packets.jsonl')
    old89=ROOT/'results/route_lock_followup_20261029/generated/pilot_data_packets.jsonl'
    scores89=ROOT/'results/route_lock_followup_20261029/generated/pilot_data_scores.jsonl'
    history76=filefor('results/mixing_dial_confirmation_20261029/generated/confirm_statistics.json')
    for f,manifest in [(old90,ROOT/'results/s2_full_rejection_20261029/GENERATED_MANIFEST.json'),(old89,ROOT/'results/route_lock_followup_20261029/GENERATED_MANIFEST.json'),(scores89,ROOT/'results/route_lock_followup_20261029/GENERATED_MANIFEST.json')]:
        ms=json.loads(manifest.read_text())['files'];item=next(x for x in ms if x['path'].endswith('/'+f.name))
        assert pin(f)['sha256']==item['sha256'] and pin(f)['bytes']==item['bytes'],f
    stored=['results/marathon8b_20261029/FINGERPRINT_CARD_V2.json','results/mixing_dial_confirmation_20261029/SAMPLER.diff','results/fingerprint_catalogue_20261029/PROTOCOL.json','results/route_lock_followup_20261029/PROTOCOL.json','results/s2_full_rejection_20261029/PROTOCOL.json','results/s2_full_rejection_20261029/GENERATED_MANIFEST.json','results/route_lock_followup_20261029/GENERATED_MANIFEST.json']
    if history76.exists():
        item=next(x for x in json.loads((ROOT/'results/mixing_dial_confirmation_20261029/GENERATED_MANIFEST.json').read_text())['files'] if x['path'].endswith('/confirm_statistics.json'))
        assert pin(history76)['sha256']==item['sha256']
    pins=[pin(x) for x in sorted(code)]+[pin(x) for x in stored]+[pin(MAIN/b['path']) for b in books]+[pin(x) for x in [old90,old89,scores89]]+([pin(history76)] if history76.exists() else [])
    p=dict(task='step92 lane2 joint finite-m fingerprint card and post-divergence returns',start_utc=START.isoformat(),freeze_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
        synthetic_only=True,Eye=dict(card_sha256='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb',S2=66,opportunities=1152,drop_E1W1=48,drop_opportunities=1120,access='Stored exact scalars from card v2 and counts from owner prompt only. No raw or cached Eye arrays read/hash, no new Eye statistic.'),
        laws=['m8','m16','m24','m32','full'],m24_supported=True,
        source=dict(primary='Unchanged step76 totalEye(trial,.6), implemented in scripts/mixing_dial_confirmation_20261029.cjs; nine pinned public books, manufactured opening tree, natural background with12% substitutions, same optional/forced motif copies; no rejected or replaced draw.',step90_A_exactly_card_default=True,evidence='Step90 Q.source(A) calls W.totalEye(.6); card default sampler totalEye function identical after comment/whitespace removal. Oracles also compare complete source arrays. ArmA is primary, no separate different source.',armB='Unchanged step90 Q.source(B): natural background with12% substitutions and no motif copies.',books=books),
        encoders='Unchanged step90 Q.packet and K.makeKey(m,A,key_trial), C.deckCodec; finite m counts random transpositions per letter with legality rejection. Full control uses its original full-XGAK next[0] convention. m24 accepted by generic integer loop. Route S01/S02 use unchanged step89 worker/step87 codecs.',
        scoring='Import scripts/marathon8b_card_20261029.py unchanged exactly as step89 (only OUT/GEN rebound); twelve scoring ASTs match step82. Unchanged step90 Q.measure imported from s2_robust_null_20261029.cjs; H from unchanged step89 marathon8b_detector.',
        namespaces=dict(base=92000000,pilot=92000000,main=92100000,secondary_routes=92200000,secondary_armB=92300000,validation=202610299205),
        allocation='balanced(base,n) interleaves EN trial%9<3 and FI>=3; all9books; key_trial=trial. Laws share source trial IDs at a stage, with law-specific distinct key hashes. Pilot and main namespaces disjoint; no replacements. Reserved entire92000000..92399999 disjoint from76-91.',
        sizes=dict(pilot_per_law=64,pilot_laws=['m8','m16','m32','full'],main_per_law=256,main_laws=['m8','m16','m24','m32'],secondary_per_law=128,secondary_routes=['S01','S02'],secondary_armB=['m16','m32']),
        oracles=dict(step90=str(old90),step89=str(old89),step89_scores=str(scores89),selection='First4 saved armA m16 and first4 m32 complete packet lines regenerated byte-for-byte including all S2 values. First4 default m8 step89 pilot packets regenerated, rescored and all saved score fields/IEEE floats exactly compared. Any mismatch STOP before pilot.'),
        pilot_rule='Both required: one-sided asymptotic Mann-Whitney U(m8 S2 > m32 S2), continuity and ties corrected, p<.01; AND full fails b while m8 passes b under inclusive central95 ranks2/63 of64 OR one-sided asymptotic MW(full b < m8 b) p<.01. The direction is frozen: full mixes more and lowers b. Otherwise STOP too weak to tell; no Stage3.',
        card_rule='n256: stored exact scalar inside inclusive inverse-ECDF central95 endpoints ranks7/250; each six structure items hits>=26/256 independently; triangle hit requires zero timed failures; any adjacent double kills. Joint structure count descriptive, not an extra threshold. Closure cap UNKNOWN kept as lower/upper count, never made a failure/success by dropping. Every card item needed.',
        S2_rule='Use all eligible nonempty-prefix pairs, 32 positions strictly AFTER first mismatch to min length. Report primary66 and whole-pair E1/W1 removal48: median, central95, inclusive upper=(1+#>=Eye)/(n+1),lower=(1+#<=Eye)/(n+1), containment; endpoints7/250 at256,4/125 at128. Missing held as +infinity, no drop or zero imputation.',
        joint_rule='m FITS iff every card item passes AND66 lies inside inclusive S2 central95 ranks7/250. Primary output is set of fitting m; do not interpolate/tune. Pair-removal48 is descriptive robustness and cannot rescue/kill primary FIT.',
        secondary_rule='Nonblocking; only start if>=2700seconds remain after main. Run128 each S01/S02 default and128 each m16/m32 armB. Pool fresh256 main b with available same-sampler m8 historical step76/82/89 scored plants; deduplicate (law,trial,key_hash). Current step92 power pilot excluded; saved step89 default pilot is eligible history. Step76 confirm_statistics b uses the same integer Pearson formula and opening mask as card b. Exact Clopper-Pearson95 tail fraction #b>=storedEye/n. Historical absent inputs may be skipped with reason; never regenerate old plants as fresh.',
        historical_b_paths=dict(step76=str(history76),step82=str(filefor('results/card_redteam_20261029/generated/fresh_scored.jsonl')),step89=str(scores89)),
        framing=dict(lengths=[98,102,117,101,136,123,118,119,113],opening_pairwise=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]),
        validation='Every generated packet checked by unchanged codec roundtrip1027characters, zero adjacent doubles, exact lengths and all36opening lengths.20 seeded-random primary main packets get independent flatness,b,T_b,complete S2 recomputation. Sources paired, all9books, equal languages and distinct keys. Small explicit seed replays byte-exact. Pin and I/O manifest; no input-answer isolation claim for supplied-key synthetic work.',
        threads='One Python controller and one awaited Node --single-threaded --v8-pool-size=1 child; numeric/UV pools1. No subagents, detached workers, busy polling or other-process operations.',
        clock='At each stage before/after, charge max(UTC elapsed, monotonic elapsed+initial setup) from10:51:25UTC; owner Mac never sleeps.10800seconds includes delivery. All temp/cache/bulk repository-local ignored generated.',
        owned=['results/finite_m_card_s2_20261029/','notes/FINITE_M_CARD_S2_20261029.md','notes/pending/step92_IDEAS_ROWS.md'],pins=pins,
        preservation='No shared ledger/map/README/AGENTS edits; no s2_redteam directory access. Other clone is read-only for pinned books and historical synthetic packets. No fit/readable search, recovery-gate credit or Tier2 promotion.')
    assert pin(ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')['sha256']==p['Eye']['card_sha256']
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 frozen checkpoint')
def node(mode,src,dst):
    remain=10800-clock(mode+' before worker')-600
    assert remain>0
    env=C.env();env['NOITA_DATA_ROOT']=str(MAIN)
    with (GEN/'logs'/(dst.name+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remain)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=remain)
def rows(p):return [json.loads(x) for x in Path(p).open()]
def generate(label,base,laws,n,arm='A',secondary=False):
    jobs=[dict(law=law,trial=t,key_trial=t,arm=arm,stage=label) for t in balanced(base,n) for law in laws]
    src=GEN/(label+'_jobs.json');src.write_text(json.dumps(jobs)+'\n')
    dst=GEN/(label+'_packets.jsonl');node('secondary' if secondary else 'batch',src,dst)
    return rows(dst)
def oracles():
    p=verify();clock('Stage1 oracles before')
    src=GEN/'oracle_spec.json';src.write_text(json.dumps(p['oracles'])+'\n')
    dst=GEN/'oracles_node.json';node('oracles',src,dst)
    selected=[p for p in rows(p['oracles']['step89']) if p['id']=='m8' and p['arm']=='default'][:4]
    old={(p['id'],p['trial'],p['arm']):p for p in rows(p['oracles']['step89_scores'])}
    checks=[]
    for p in selected:
        s,_=C.score(p);s.update(id=p['id'],trial=p['trial'],arm=p['arm'],language=p['language'],source_sha=p['source_sha'],key_hash=p['key_hash'])
        assert s==old[p['id'],p['trial'],p['arm']],p['trial']
        checks.append(dict(trial=p['trial'],all_score_fields_exact=True,float_hex={k:s[k].hex() for k in C.SCALARS}))
    save('ORACLES.json',dict(pass_oracles=True,node=json.loads(dst.read_text()),step89_rescored=checks))
    clock('Stage1 oracles completed checkpoint')
def summary_s2(ps,field='S2',eye=66):
    xs=[p['values'][field] for p in ps];n=len(xs);ordered=sorted(xs,key=lambda x:math.inf if x is None else x)
    lo=ordered[math.ceil(.025*n)-1];hi=ordered[math.ceil(.975*n)-1];median=ordered[math.ceil(.5*n)-1]
    le=sum(x is not None and x<=eye for x in xs);ge=sum(x is None or x>=eye for x in xs)
    return dict(n=n,missing=xs.count(None),median=median,central95=[lo,hi],ranks=[math.ceil(.025*n),math.ceil(.975*n)],eye=eye,inside=lo is not None and hi is not None and lo<=eye<=hi,upper_add_one=dict(numerator=1+ge,denominator=n+1,p=(1+ge)/(n+1)),lower_add_one=dict(numerator=1+le,denominator=n+1,p=(1+le)/(n+1)),maximum=max(x for x in xs if x is not None))
def score_packets(label,ps,full=True):
    grouped=collections.defaultdict(list)
    with (GEN/(label+'_scores.jsonl')).open('x') as f:
        for i,p in enumerate(ps):
            s,_=C.score(p) if full else C.scalars(p['S'],p['H'])
            s.update(law=p['law'],trial=p['trial'],key_hash=p['key_hash'],language=p['language'])
            f.write(json.dumps(s)+'\n');grouped[p['law']].append(s)
            if (i+1)%64==0:clock(label+' score checkpoint '+str(i+1))
    return grouped
def pilot():
    p=verify();assert read('ORACLES.json')['pass_oracles'];clock('Stage2 power pilot before')
    ps=generate('pilot',p['namespaces']['pilot'],p['sizes']['pilot_laws'],64)
    ss=score_packets('pilot',ps,False)
    from scipy.stats import mannwhitneyu
    by={law:[x for x in ps if x['law']==law] for law in p['sizes']['pilot_laws']}
    s2test=mannwhitneyu([x['values']['S2'] for x in by['m8']],[x['values']['S2'] for x in by['m32']],alternative='greater',method='asymptotic')
    btest=mannwhitneyu([x['b'] for x in ss['full']],[x['b'] for x in ss['m8']],alternative='less',method='asymptotic')
    bs={}
    for law in by:
        v=[x['b'] for x in ss[law]];lo,hi=C.quantile(v,.025),C.quantile(v,.975)
        bs[law]=dict(median=C.quantile(v,.5),central95=[lo,hi],eye=C.SCALARS['b'],pass_b=lo<=C.SCALARS['b']<=hi)
    bpass=(not bs['full']['pass_b'] and bs['m8']['pass_b']) or btest.pvalue<.01
    passed=s2test.pvalue<.01 and bpass
    save('PILOT.json',dict(pass_gate=bool(passed),n_per_law=64,languages='32EN/32FI',S2={law:summary_s2(q) for law,q in by.items()},b=bs,S2_gate=dict(U=float(s2test.statistic),p=float(s2test.pvalue),direction='m8>m32',pass_=bool(s2test.pvalue<.01)),b_gate=dict(U=float(btest.statistic),p=float(btest.pvalue),direction='full<m8',central95_separation=not bs['full']['pass_b'] and bs['m8']['pass_b'],pass_=bool(bpass)),reason='PASS' if passed else 'STOP: too weak to tell'))
    if not passed:
        for n in ['CARDS.json','S2.json','JOINT.json']:save(n,dict(status='SKIPPED',reason='binding pilot too weak to tell'))
        save('SECONDARY.json',dict(status='SKIPPED',reason='binding pilot too weak to tell'))
    clock('Stage2 pilot completed checkpoint '+str(passed))
def main_cohorts():
    p=verify();assert read('PILOT.json')['pass_gate'];clock('Stage3 main before')
    ps=generate('main',p['namespaces']['main'],p['sizes']['main_laws'],256)
    ss=score_packets('main',ps);cards={law:C.summarize(ss[law]) for law in p['sizes']['main_laws']}
    save('CARDS.json',dict(cells=cards,rule=p['card_rule'],counter_caps=sum(s['closure_status']=='UNKNOWN' for q in ss.values() for s in q)))
    s2={law:dict(primary=summary_s2([q for q in ps if q['law']==law]),drop_E1W1=summary_s2([q for q in ps if q['law']==law],'drop_E1W1',48)) for law in cards}
    save('S2.json',dict(cells=s2,rule=p['S2_rule']))
    joint={law:dict(card_pass=cards[law]['pass'],failed_card_items=cards[law]['failed'],joint_structure=cards[law]['joint'],primary66_inside=s2[law]['primary']['inside'],drop48_inside=s2[law]['drop_E1W1']['inside'],FITS=cards[law]['pass'] and s2[law]['primary']['inside']) for law in cards}
    save('JOINT.json',dict(cells=joint,fitting_m=[law for law in cards if joint[law]['FITS']],rule=p['joint_rule'],interpolation_or_tuning=False))
    clock('Stage3 main completed checkpoint')
def secondary():
    p=verify();clock('Stage4 secondary eligibility before')
    if not read('PILOT.json')['pass_gate']:return
    remain=10800-clock('Stage4 time eligibility checkpoint')
    if remain<2700:
        save('SECONDARY.json',dict(status='SKIPPED',reason='less than45minutes remain',remaining_seconds=remain));return
    result=dict(status='RUN',eligibility_remaining_seconds=remain,cells={},pooled_b={})
    for label,base,laws,arm in [('secondary_routes',p['namespaces']['secondary_routes'],['S01','S02'],'A'),('secondary_armB',p['namespaces']['secondary_armB'],['m16','m32'],'B')]:
        clock('Stage4 '+label+' before')
        ps=generate(label,base,laws,128,arm,True)
        for law in laws:result['cells'][arm+'_'+law]=dict(primary=summary_s2([q for q in ps if q['law']==law]),drop_E1W1=summary_s2([q for q in ps if q['law']==law],'drop_E1W1',48))
        save('SECONDARY.json',result);clock('Stage4 '+label+' completed checkpoint')
    from scipy.stats import beta
    fresh=rows(GEN/'main_scores.jsonl');history={};available=[];skipped=[]
    # Available saved same-default-sampler cohorts; never scan a results tree.
    specs=[(stage,Path(f)) for stage,f in p['historical_b_paths'].items()]
    for label,f in specs:
        if not f.exists():skipped.append(dict(stage=label,path=str(f),reason='exact named bulk path absent; no recursive discovery or regeneration'));continue
        qs=json.loads(f.read_text()) if label=='step76' else rows(f)
        if label=='step76':qs=[s for s in qs if s['m']==8]
        elif label=='step89':qs=[s for s in qs if s['id']=='m8' and s['arm']=='default']
        else:qs=[s for s in qs if s.get('id')=='m8' and s.get('arm','default')=='default']
        if not qs:skipped.append(dict(stage=label,path=str(f),reason='no recognized m8 default saved score rows'));continue
        available.append(dict(stage=label,pin=pin(f),rows=len(qs)))
        for s in qs:
            ident=('m8',s['trial'],s['key_hash']);assert ident not in history or history[ident]['b']==s['b'];history[ident]=s
    for law in p['sizes']['main_laws']:
        q=[s for s in fresh if s['law']==law]+(list(history.values()) if law=='m8' else [])
        n=len(q);k=sum(s['b']>=C.SCALARS['b'] for s in q)
        result['pooled_b'][law]=dict(k=k,n=n,fraction=k/n,clopper_pearson95=[0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))],fresh_n=256,historical_n=n-256,eye=C.SCALARS['b'])
    result['historical_b_inputs']=available;result['historical_b_skips']=skipped
    result['status']='DONE';save('SECONDARY.json',result);clock('Stage4 secondary completed checkpoint')
def independent_s2(S):
    rr=[];hh=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            n=min(len(S[i]),len(S[j]));different=[t for t in range(n) if S[i][t]!=S[j][t]]
            if not different:continue
            d=different[0];end=min(n,d+25)
            hh.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=sum(S[i][t]==S[j][t] for t in range(d,end))))
            if not d:continue
            end=min(n,d+33);ds=[t-d for t in range(d+1,end) if S[i][t]==S[j][t]]
            rr.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(ds),distances=ds))
    kept=[r for r in rr if (r['i'],r['j'])!=(0,1)]
    return dict(S2=sum(r['count'] for r in rr) if rr else None,drop_E1W1=sum(r['count'] for r in kept) if kept else None,historical25=sum(r['count'] for r in hh),opportunities25=sum(r['end']-r['start'] for r in hh),rows=rr,historical_rows=hh,opportunities32=sum(r['end']-r['start'] for r in rr),drop_opportunities32=sum(r['end']-r['start'] for r in kept))
def validation():
    p=verify();clock('Stage5 validation before');labels=['pilot']
    if (GEN/'main_packets.jsonl').exists():labels+=['main']
    labels += [n for n in ['secondary_routes','secondary_armB'] if (GEN/(n+'_packets.jsonl')).exists()]
    allps=[];cohorts={};pairs=collections.defaultdict(set)
    for label in labels:
        ps=rows(GEN/(label+'_packets.jsonl'));allps+=ps
        for q in ps:
            assert q['roundtrip_characters']==1027 and q['doubles']==0
            assert list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
            assert all(0<=x<83 for s in q['S'] for x in s)
            assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]))
            lcps=[]
            for i in range(9):
                for j in range(i+1,9):
                    lcps.append(next((t for t,(a,b) in enumerate(zip(q['S'][i],q['S'][j])) if a!=b),min(len(q['S'][i]),len(q['S'][j]))))
            # The committed synthetic framing, no raw Eye access.
            assert lcps==p['framing']['opening_pairwise']
            key=label+'_'+q['arm']+'_'+q['law'];cohorts.setdefault(key,[]).append(q)
            pairs[label,q['arm'],q['trial']].add(q['source_hash'])
    assert all(len(v)==1 for v in pairs.values())
    cc={}
    for k,qs in cohorts.items():
        ls=collections.Counter(x['language'] for x in qs);bs=collections.Counter(str(x['book']['id']) for x in qs)
        assert ls['en']==ls['fi'] and len(bs)==9 and len({x['key_hash'] for x in qs})==len(qs)
        cc[k]=dict(n=len(qs),languages=dict(ls),books=dict(bs),distinct_keys=len(qs),distinct_trials=len({x['trial'] for x in qs}))
    main=rows(GEN/'main_packets.jsonl') if (GEN/'main_packets.jsonl').exists() else rows(GEN/'pilot_packets.jsonl')
    ss={ (s['law'],s['trial']):s for s in rows(GEN/('main_scores.jsonl' if (GEN/'main_scores.jsonl').exists() else 'pilot_scores.jsonl'))}
    checks=[];errors=[]
    for q in random.Random(p['namespaces']['validation']).sample(main,20):
        S=q['S'];allx=[x for s in S for x in s];b=[x for i,s in enumerate(S) for t,x in enumerate(s) if t>=C.OPEN[i]]
        pair=collections.Counter((s[t],s[t+1]) for i,s in enumerate(S) for t in range(C.OPEN[i],len(s)-1));n=sum(pair.values());B=83*82
        tb=math.fsum((v-n/B)**2/(n/B) for v in pair.values())+(B-len(pair))*(n/B)
        def chi(xs):
            c=collections.Counter(xs);n=len(xs)
            return math.fsum((c.get(i,0)-n/83)**2/(n/83) for i in range(83))
        ind=dict(flatness=chi(allx),b=chi(b),T_b=tb);score=ss[q['law'],q['trial']]
        for k,v in ind.items():errors.append(abs(v-score[k]));assert abs(v-score[k])<1e-9
        assert independent_s2(S)==q['values']
        checks.append(dict(law=q['law'],trial=q['trial'],all_S2_fields_exact=True,scalar_absolute_errors={k:abs(v-score[k]) for k,v in ind.items()}))
    # Regenerate first2 main packets per law using identical complete job order.
    chosen=[]
    for law in sorted({q['law'] for q in main}):chosen += [q for q in main if q['law']==law][:2]
    src=GEN/'validation_replay_jobs.json';src.write_text(json.dumps([{k:q[k] for k in ['law','trial','key_trial','arm','stage']} for q in chosen])+'\n')
    dst=GEN/'validation_replay_packets.jsonl';node('batch',src,dst)
    replay=rows(dst);assert replay==chosen
    save('VALIDATION.json',dict(pass_validation=True,fresh_packets=len(allps),roundtrip_characters=len(allps)*1027,zero_adjacent_doubles=True,opening_tree_every_packet=True,cohorts=cc,paired_sources=True,independent_packets=checks,max_absolute_scalar_error=max(errors),seed_replays=len(replay),all_seed_replayed_packet_fields_exact=True,all_historical_pins_unchanged=True,raw_or_cached_Eye_read_hash=False,new_Eye_statistics=0))
    clock('Stage5 validation completed checkpoint')
def manifest():
    verify();clock('manifest checkpoint')
    files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),ignored_bulk_only=True))
if __name__=='__main__':
    actions={'freeze':freeze,'oracles':oracles,'pilot':pilot,'main':main_cohorts,'secondary':secondary,'validation':validation,'manifest':manifest}
    actions[sys.argv[1]]()
