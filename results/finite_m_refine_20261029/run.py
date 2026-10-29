"""Step94 finite-m refinement; task-owned controller, two processes maximum."""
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
START=dt.datetime.fromisoformat('2026-10-29T11:10:50+00:00')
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


def node(mode,src,dst):
    remain=10800-clock(mode+' before worker')-600
    assert remain>0
    env=C.env();env['NOITA_DATA_ROOT']=str(MAIN)
    with (GEN/'logs'/(dst.name+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remain)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=remain)

def rows(p):return [json.loads(x) for x in Path(p).open()]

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

def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    for name in ('tmp','cache','logs'):(GEN/name).mkdir(parents=True,exist_ok=True)
    anchor=dt.datetime.now(dt.timezone.utc)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),anchor_utc=anchor.isoformat(),monotonic=time.monotonic(),cap_seconds=10800))
    clock('Stage0 before freeze and source-only rankings')
    oldpath=ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json'
    assert pin(oldpath)['sha256']=='fe69ff518b13d9f8a33824c272cf604309301a300cc5cbeba56f2bd409638181'
    old=json.loads(oldpath.read_text())
    for x in old['pins']:assert pin(x['path'])==x,x['path']
    history=ROOT/'results/finite_m_card_s2_20261029/generated'
    oldmanifest=json.loads((history.parent/'GENERATED_MANIFEST.json').read_text())
    oracle={k:str(history/v) for k,v in [('packets','main_packets.jsonl'),('scores','main_scores.jsonl')]}
    for f in oracle.values():
        item=next(x for x in oldmanifest['files'] if x['path'].endswith('/'+Path(f).name))
        assert pin(f)['sha256']==item['sha256'] and pin(f)['bytes']==item['bytes']
    oracle['wrapper_trials']=balanced(94000000,4)
    node('rankings',GEN/'unused_source_only',GEN/'frequency_rankings.json')
    rankings=json.loads((GEN/'frequency_rankings.json').read_text())
    code=[OUT/'run.py',OUT/'worker.cjs',OUT/'deliver.py']
    pins=[pin(x) for x in code]+old['pins']+[pin(oldpath),pin(history.parent/'GENERATED_MANIFEST.json')]+[pin(oracle[k]) for k in ['packets','scores']]
    p=dict(task='step94 lane2 finite-m refinement: fresh m16, m12/m20, frequency-dependent actions',start_utc=START.isoformat(),freeze_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      synthetic_only=True,Eye=old['Eye'],source=old['source'],scoring=old['scoring'],
      encoders='Unchanged step90 K.makeKey integer-m factory and full control, unchanged C.deckCodec and Q.packet for uniform laws. Per-letter wrapper calls intact K.makeKey once for each distinct size using the SAME trial, verifies the identical base deck/S/read/family, then selects action[a] and attempts[a] from the intact key with the requested m. All-uniform returns the exact intact key, including declared_family. No new RNG or copied/modified factory. This defines a coupled per-letter key prior; it is not a sequential variable-m RNG stream.',
      namespaces=dict(base=94000000,pilot=94000000,main=94100000,validation=202610299405),
      allocation='Unchanged balanced(base,n), interleaved equal EN/FI, trial%9 chooses all nine books; key_trial=trial. Same source draws paired across all laws. Pilot and main disjoint and disjoint from namespaces76-93. No replacement/rejection of source draws; key factory retains only its original legality rejection.',
      sizes=dict(pilot_per_law=64,pilot_laws=['m12','m20','N1','N2'],main_per_law=256,main_laws=['m12','m16','m20','N1','N2']),
      frequency_rankings=rankings,frequency_rule='Pool normalized source characters across pinned books within each language using the unchanged B.load/M.normalize; all plaintext alphabet symbols including SPACE participate. Rank descending raw count, ties by existing alphabet index. N1 common slow: top8 get8, others24. N2 common fast: top8 get24, others8. No ciphertext used. Mean m weights these frozen pooled source counts.',
      oracles=oracle,oracle_rule='Before new plants regenerate first4 step92 main m16 and first4 m8 complete lines byte-for-byte, rescore every card and S2 field exactly, record hashes; all16 wrapper exact key bytes for4 balanced keys. Any mismatch STOP.',
      pilot_rule='64 each m12,m20,N1,N2;32EN/32FI,all9books. Binding gate: one-sided asymptotic Mann-Whitney U(S2 m12 > m20), continuity and ties corrected,p<.01; N1/N2 exact roundtrip and0adjacent doubles. Otherwise STOP too weak to tell. Report b/S2 medians; no pilot packet counts toward main.',
      card_rule=old['card_rule'],S2_rule=old['S2_rule'],joint_rule=old['joint_rule'],
      corner_rule='Descriptive share of plants with b >= 110.9041 AND S2 <=66. Exact two-sided Clopper-Pearson95 interval. Threshold110.9041 is the owner-declared rounded scalar; b tail independently uses stored exact Eye110.9041095890411. This cannot change FIT.',
      tail_rule='b >= stored exact Eye b, Clopper-Pearson95. Pool only fresh main m16 with the256 saved step92 main m16 rows, descriptive; verify unique law/trial/key identities. No pilot pooling.',
      robustness_rule='Descriptive only: m16 split EN/FI128 each, scalar ranks4/125,structure>=13/128,zero doubles,S2 containment. Leave each of9 books out, empirical endpoints ceil(.025n)/ceil(.975n), structure>=ceil(.1n); report b tail,66containment and full FIT for clarity. Flag split verdict differences from pooled m16; no new primary verdict.',
      interpretation='Uniform fitting band is set of FIT laws among m12/m16/m20, no interpolation. N1/N2 beats uniform only if FIT AND its corner CP95 lower endpoint is strictly above m16 upper endpoint. m16 fails to replicate if any card item fails or66 loses containment. Approx12*m deduced bits/letter conditional on the tested law, not measured entropy or recovered key length.',
      time_short='Reserve600s for validation/delivery. Drop N2 first,then m20 if necessary; mark any missing cohort NOT RUN, never impute. Main priority m16,m12,N1,m20,N2.',
      framing=old['framing'],validation=old['validation'],threads=old['threads'],
      clock='Record UTC and monotonic charged seconds before/after each stage from2026-10-29T11:10:50Z,max(UTC,monotonic+setup),10800s includes delivery; owner Mac never sleeps.',
      owned=['results/finite_m_refine_20261029/','notes/FINITE_M_REFINE_20261029.md','notes/pending/step94_IDEAS_ROWS.md'],pins=pins,
      preservation='No raw/cached Eye read/hash or new Eye statistic; only stored card scalars and S266/1152,drop48/1120. No shared ledger/README/AGENTS/maps or other pending edit. No b_decomposition or sparse_action_solver access. Other clone read-only public books/historical synthetic data. No key fitting,readable search,gate credit,SIGNAL or Tier2 promotion; owner recovery gate unchanged.')
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 protocol SHA frozen before any plant checkpoint')

def oracles():
    p=verify();clock('Stage1 oracles before')
    src=GEN/'oracle_spec.json';src.write_text(json.dumps(p['oracles'])+'\n')
    dst=GEN/'oracles_node.json';node('oracles',src,dst)
    old={(s['law'],s['trial']):s for s in rows(p['oracles']['scores'])}
    packets=rows(p['oracles']['packets']);checks=[]
    for law in ['m16','m8']:
        for q in [x for x in packets if x['law']==law][:4]:
            s,_=C.score(q);s.update(law=q['law'],trial=q['trial'],key_hash=q['key_hash'],language=q['language'])
            assert s==old[law,q['trial']],(law,q['trial'])
            assert independent_s2(q['S'])==q['values']
            checks.append(dict(law=law,trial=q['trial'],every_card_field_exact=True,every_S2_field_exact=True,float_hex={k:s[k].hex() for k in C.SCALARS}))
    save('ORACLES.json',dict(pass_oracles=True,node=json.loads(dst.read_text()),rescored=checks,input_pins=[pin(p['oracles'][k]) for k in ['packets','scores']]))
    clock('Stage1 oracles PASS checkpoint')

def generate(label,base,laws,n):
    jobs=[dict(law=law,trial=t,key_trial=t,arm='A',stage=label) for t in balanced(base,n) for law in laws]
    src=GEN/(label+'_jobs.json');src.write_text(json.dumps(jobs)+'\n')
    dst=GEN/(label+'_packets.jsonl');node('batch',src,dst)
    return rows(dst)

def pilot():
    p=verify();assert read('ORACLES.json')['pass_oracles'];clock('Stage2 binding power pilot before')
    ps=generate('pilot',p['namespaces']['pilot'],p['sizes']['pilot_laws'],64)
    ss=score_packets('pilot',ps,False)
    from scipy.stats import mannwhitneyu
    by={law:[q for q in ps if q['law']==law] for law in p['sizes']['pilot_laws']}
    test=mannwhitneyu([q['values']['S2'] for q in by['m12']],[q['values']['S2'] for q in by['m20']],alternative='greater',method='asymptotic',use_continuity=True)
    wrapper=all(q['roundtrip_characters']==1027 and q['doubles']==0 for q in ps if q['law'] in ['N1','N2'])
    passed=bool(test.pvalue<.01 and wrapper)
    save('PILOT.json',dict(pass_gate=passed,n_per_law=64,languages='32EN/32FI,all9books',S2={law:summary_s2(q) for law,q in by.items()},b={law:dict(median=C.quantile([s['b'] for s in ss[law]],.5),central95=[C.quantile([s['b'] for s in ss[law]],x) for x in [.025,.975]]) for law in by},S2_gate=dict(U=float(test.statistic),p=float(test.pvalue),direction='m12>m20',pass_=bool(test.pvalue<.01)),N1_N2_roundtrip_zero_doubles=wrapper,reason='PASS' if passed else 'STOP: too weak to tell'))
    if not passed:
        for name in ['CARDS.json','S2.json','JOINT.json','ROBUSTNESS.json']:save(name,dict(status='SKIPPED',reason='binding pilot too weak to tell'))
    clock('Stage2 pilot '+str(passed)+' checkpoint')

def cp(k,n):
    from scipy.stats import beta
    return dict(k=k,n=n,fraction=k/n,clopper_pearson95=[0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))])

def tail(ss):return cp(sum(s['b']>=C.SCALARS['b'] for s in ss),len(ss))

def main_cohorts():
    p=verify();assert read('PILOT.json')['pass_gate'];clock('Stage3 main before')
    # All five fit comfortably after the measured pilot. A fixed priority order
    # is preserved if the remaining-time guard requires dropping optional laws.
    remaining=10800-clock('Stage3 budget check')
    priority=['m16','m12','N1','m20','N2'];laws=priority[:]
    # Conservative pilot per-packet runtime projection, with 2x slack for card.
    clocks=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    a=next(x['charged_seconds'] for x in clocks if x['stage']=='Stage2 binding power pilot before')
    b=next(x['charged_seconds'] for x in clocks if x['stage'].startswith('Stage2 pilot '))
    projected=max(120,(b-a)*256/64*2)
    while len(laws)>3 and remaining-600<projected*len(laws)/4:laws.pop()
    assert remaining-600>=projected*len(laws)/4,'insufficient conservative core-cohort budget'
    ps=generate('main',p['namespaces']['main'],laws,256)
    ss=score_packets('main',ps);cards={law:C.summarize(ss[law]) for law in p['sizes']['main_laws'] if law in laws}
    save('CARDS.json',dict(cells=cards,rule=p['card_rule'],counter_caps=sum(s['closure_status']=='UNKNOWN' for q in ss.values() for s in q),not_run=[law for law in p['sizes']['main_laws'] if law not in laws]))
    s2={law:dict(primary=summary_s2([q for q in ps if q['law']==law]),drop_E1W1=summary_s2([q for q in ps if q['law']==law],'drop_E1W1',48)) for law in cards}
    save('S2.json',dict(cells=s2,rule=p['S2_rule']))
    packets={(q['law'],q['trial']):q for q in ps}
    joint={}
    for law in cards:
        corner=cp(sum(s['b']>=110.9041 and packets[law,s['trial']]['values']['S2']<=66 for s in ss[law]),len(ss[law]))
        joint[law]=dict(card_pass=cards[law]['pass'],failed_card_items=cards[law]['failed'],joint_structure=cards[law]['joint'],primary66_inside=s2[law]['primary']['inside'],drop48_inside=s2[law]['drop_E1W1']['inside'],FITS=cards[law]['pass'] and s2[law]['primary']['inside'],b_tail=tail(ss[law]),corner=corner)
    hist=[s for s in rows(p['oracles']['scores']) if s['law']=='m16'];assert len(hist)==256
    pooled=hist+ss['m16'];assert len({(s['law'],s['trial'],s['key_hash']) for s in pooled})==512
    band=[law for law in ['m12','m16','m20'] if law in joint and joint[law]['FITS']]
    beats={law:bool(joint[law]['FITS'] and joint[law]['corner']['clopper_pearson95'][0]>joint['m16']['corner']['clopper_pearson95'][1]) for law in ['N1','N2'] if law in joint}
    save('JOINT.json',dict(cells=joint,fitting_band=band,m16_replicated=joint['m16']['FITS'],beats_uniform=beats,approx_bits_per_letter={law:12*int(law[1:]) for law in band},m16_pooled_b_tail=tail(pooled),rule=p['joint_rule'],corner_rule=p['corner_rule'],interpretation=p['interpretation'],not_run=[law for law in p['sizes']['main_laws'] if law not in laws]))
    clock('Stage3 main completed checkpoint')

def robustness():
    p=verify();clock('Stage4 descriptive robustness before')
    if not read('PILOT.json')['pass_gate']:return
    ps=[q for q in rows(GEN/'main_packets.jsonl') if q['law']=='m16'];ss={s['trial']:s for s in rows(GEN/'main_scores.jsonl') if s['law']=='m16'}
    pooled=read('JOINT.json')['m16_replicated'];splits={}
    for name,qs in [(lang,[q for q in ps if q['language']==lang]) for lang in ['en','fi']]+[(f'leave_book_{b["book"]}',[q for q in ps if q['book']['id']!=b['book']]) for b in p['source']['books']]:
        scores=[ss[q['trial']] for q in qs];card=C.summarize(scores);s2=summary_s2(qs);fit=bool(card['pass'] and s2['inside'])
        splits[name]=dict(n=len(qs),b_tail=tail(scores),S2=s2,card=card,FITS=fit,fit_flips_from_pooled=fit!=pooled)
    save('ROBUSTNESS.json',dict(descriptive_only=True,pooled_m16_FITS=pooled,splits=splits,flipping_splits=[name for name,z in splits.items() if z['fit_flips_from_pooled']],rule=p['robustness_rule']))
    clock('Stage4 robustness completed checkpoint')

if __name__=='__main__':
    {'freeze':freeze,'oracles':oracles,'pilot':pilot,'main':main_cohorts,'robustness':robustness,'validation':validation,'manifest':manifest}[sys.argv[1]]()
