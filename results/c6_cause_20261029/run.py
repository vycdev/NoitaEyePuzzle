"""Step96 controller. A single awaited single-thread Node worker; no Eye arrays."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import datetime as dt, hashlib, json, math, random, re, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy import stats
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
START=dt.datetime.fromisoformat('2026-10-29T11:23:55+00:00')
def now():return dt.datetime.now(dt.timezone.utc)
def save(n,x):(OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def load(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage,**extra):
    b=read('CLOCK_BASE.json');s=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),charged_seconds=s,remaining_seconds=10800-s,**extra)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True);assert s<10800,'hard three-hour cap';return s
def balanced(base,n):
    en=[];fi=[]
    while len(en)<n//2 or len(fi)<n//2:
        v=en if base%9<3 else fi
        if len(v)<n//2:v.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def function_text(path,name):
    s=path.read_text();start=s.index('function '+name+'(');a=s.index('{',start);d=1;i=a+1
    while d:d+=(s[i]=='{')-(s[i]=='}');i+=1
    return re.sub(r'\s+','',re.sub(r'//[^\n]*','',s[start:i]))
def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='maximum of UTC and monotonic elapsed plus setup; owner states this Mac never sleeps'))
    clock('Stage0 before freeze')
    old=ROOT/'results/b_decomposition_20261029/PROTOCOL.json';assert pin(old)['sha256']=='639e6985970a2c3513028656f9192efcd88323dbd354c5f8475668f8caf759b6'
    p93=json.loads(old.read_text());p92=json.loads((LANE2/'results/finite_m_card_s2_20261029/PROTOCOL.json').read_text())
    paths=[x['path'] for x in p93['pins'] if x['path'].endswith('.cjs') and not Path(x['path']).is_absolute()]
    paths += [x['path'] for x in p92['source']['books']]
    paths += ['scripts/s2_robust_null_20261029.cjs','scripts/post_divergence_returns_20261029.cjs','scripts/map_continuity_20261029.cjs','scripts/marathon8b_sampler_20261029.cjs','scripts/s2_full_rejection_20261029.py','results/mixing_dial_confirmation_20261029/SAMPLER.diff','results/marathon8b_20261029/FINGERPRINT_CARD_V2.json','results/fingerprint_catalogue_20261029/PROTOCOL.json',str(old),'results/b_decomposition_20261029/GENERATED_MANIFEST.json','results/c6_cause_20261029/worker.cjs','results/c6_cause_20261029/run.py',str(LANE2/'results/finite_m_card_s2_20261029/PROTOCOL.json'),str(LANE2/'results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json'),str(LANE2/'results/finite_m_card_s2_20261029/REPRODUCE.md'),str(LANE2/'results/finite_m_card_s2_20261029/worker.cjs')]
    pins=[pin(x) for x in dict.fromkeys(paths)]
    for x in p93['pins']:
        if x['path'] in paths:assert pin(x['path'])==x
    for b in p92['source']['books']:assert pin(b['path'])['sha256']==b['sha256']
    assert pin('results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')['sha256']=='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb'
    assert function_text(ROOT/'scripts/mixing_dial_flatness_20261029.cjs','makeKey')==function_text(ROOT/'scripts/marathon8b_deckkeys_20261029.cjs','makeKey')
    same=function_text(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs','totalEye')==function_text(ROOT/'scripts/marathon8b_sampler_20261029.cjs','totalEye')
    assert same
    p=dict(task='step96 lane1 C6 cause and m16 check',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      names=p93['names'],lengths=p93['lengths'],open=p93['open'],N=p93['N'],bins=p93['bins'],framing=p93['framing'],b=p93['b'],components=[next(x for x in p93['components'] if x['id']=='C6')],
      C6=next(x['primary'] for x in p93['components'] if x['id']=='C6'),C6_implementation='Unedited imported step93 measure(S,protocol,[C6]); identical floating point loop order and symmetric 876-position mask.',
      published_Eye_only=dict(C6=32.5091324,S2=66,reading='Use only these already published constants; do not read, hash or calculate any raw/cached Eye array or map.'),
      S2='Unedited step90/88 measure: all pairs with nonempty identical prefix, 32 positions strictly AFTER first mismatch; sum same-clock same-label returns. Missing if no eligible pair; A1 retains this rule and may have fewer opportunities. No replacing missing by zero.',
      source='Unedited step76 totalEye(trial,.6); nine pinned books; same manufactured opening tree, 12% background substitutions and optional/forced motif copies.',
      source_comparison_before_plants=dict(step92_declares_same_source=p92['source']['step90_A_exactly_card_default'],sampler_function_identical=same,required_array_check='Replay every step92 saved packet under Q.source(A) and W.totalEye(.6), verify exact source and key hashes.'),
      arms={
       'A0':'One key shared by nine messages, unedited baseline source, no state intervention.',
       'A1':'Same A0 plaintext. Nine distinct independently seeded m-deck keys. Relax ONLY ciphertext opening-tree validation; plaintext tree, exact decode, lengths and zero doubles remain required. Ciphertext S2 eligibility uses its actual prefixes.',
       'A2':'One shared A0 key. Preserve baseline plaintext through each required distinct fork character at zero-based open[i]. Starting at open[i]+1 replace the entire suffix by a natural chunk from a distinct offset in the SAME trial book, excluding baseline offset and all other message offsets. Independently apply the baseline 12% substitution rate to each suffix. No motif-copy insertion. Preserve exact plaintext/ciphertext opening tree; no source or score rejection.',
       'A3':'Same A0 plaintext and shared key. At zero-based open[i], FIRST position after last shared opening, replace deck by an independent uniform random 83-label permutation per message. Record every accepted deck and proposal count. Propose all nine decks independently, then reject ONLY if any adjacent double or exact opening-tree failure. Structural conditioning is necessary because a raw reset can introduce boundary doubles or accidental equal fork labels. Never reject by C6, b or S2. Prefix/suffix each use the unedited codec.'},
      reset_conditioning='Joint structural rejection conditions nominal deck independence; results refer to these valid-tree, no-double reset packets, not unconditioned resets. Maximum10000 proposals, cap is a STOP without replacement.',
      namespaces=dict(base=96000000,pilot=96000000,extra_m16_if_source_differs=96010000,fallback_m16=96020000,main_m8=96100000,main_m16=96200000,pilot_A1_keys=96400000,main_A1_keys=96500000,validation=2026102996),
      allocation='Each cohort independently balanced: collect first n/2 EN trial%9<3 and n/2 FI trial%9>=3 then interleave; all9books. Pilot/main disjoint. A0/A2/A3 reuse the same key and source per trial by design; A1 keys use independent_key_base+9*index+message. m16 historical A0 remains unpaired with fresh interventions. No outcome-based replacement.',
      sizes=dict(reference=dict(m16=256,m24=256,m32=256,m8=256),optional_extra_m16_A0=128,fallback_m16_A0=192,pilot={a:64 for a in ['A0','A1','A2','A3']},main_m8={a:192 for a in ['A0','A1','A2','A3']},main_m16=dict(A2=128,A3=128)),
      oracles='Authenticate complete step93 main packet file; first4 m8 and first4 full exact stored unrounded C6 match is mandatory, mismatch STOP. Authenticate step92 lane2 main packet file using its committed manifest; no new plants in oracle/reference measurement stage. Use all saved m8/m16/m24/m32 packets and regenerate ONLY if absent/bad hash as specified.',
      reference_fallback='If step92 packet absent/bad hash, replay256 m16 from its frozen recipe in OWN generated directory under original exact jobs within30min; if unavailable generate192 fresh m16 A0 at96020000, report historical m24/m32 missing. If sources differ generate128 fresh m16 A0 at96010000; otherwise use historical256 for main m16 A0.',
      intervals='Median averages middle two for even n; inclusive central95 endpoints one-based ceil(.025*n),ceil(.975*n):256=7/250,192=5/188,128=4/125,64=2/63. A1 missing S2 reported separately; no imputation.',
      rank='min(1,2*min((1+#cohort<=published Eye)/(n+1),(1+#cohort>=published Eye)/(n+1))); inclusive add-one two-sided. Inside means both central95 endpoints inclusive. Report each m Spearman(C6,S2); abs(rho)>.6 means largely repeated S2 information under this prior.',
      pilot='64 m8 per arm,32EN32FI. One-sided asymptotic Mann-Whitney lower C6 for A1/A2/A3 versus A0, continuity/tie correction; Holm over3. Continue iff >=1 adjusted p<.01 AND one-sided MW of FIRST64 step93 PILOT full versus fresh A0 has p<.01. Otherwise MAIN not run: too weak to tell. Historical full64 fixed before fresh packets.',
      main='Fresh m8:192/arm. m16:128each A2/A3, A0 from Stage1. Every packet C6,b,S2. A1 descriptive only. One-sided MW, Holm over3 m8 arm contrasts (including descriptive A1, conservatively); Holm over2 m16 contrasts descriptively. No paired-test substitution.',
      reading='Gap=median(A0)-median(step93 MAIN full256). Collapse iff median fall >=50% of gap AND Holm p<.01. KEY-STATE=A3 only; TEXT=A2 only; BOTH=A2 and A3; NEITHER=neither. A1 never selects reading. m16 uses its own A0 median and same fixed full256 comparator, reading descriptive, report agreement. Nonpositive baseline gap makes causal reading undefined.',
      validation='All new and replayed reference packets exact supplied-key roundtrip1027, range83, lengths, zero doubles. Exact36pair opening tree for A0/A2/A3; only A1 ciphertext tree waived.20 seeded-random fresh packets independent short NumPy C6,b,S2/opportunities;16 complete packet lines seed replay byte-for-byte. Validate same-trial source/key pairing, languages, all9books, distinct A1 keys, recorded reset decks and distinct suffix offsets.',
      resources='Single Python controller plus one awaited node --single-threaded --v8-pool-size=1; all numerical and UV pools1; task-local temp/cache/bulk only. No child remains at finish.',
      owned=['results/c6_cause_20261029/','notes/C6_CAUSE_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research-map.html','data/research-map.json'],
      input_scope='Exact pinned code/source/protocol/manifest paths and exact step93 main/pilot, step92 lane2 main packet files ONLY. No scratch/raw/truth traversal, no Eye array/map, no step94/95 research input. Pending handoffs are documentation-only ledger integration.',pins=pins)
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 frozen checkpoint')
def verify():
    p=read('PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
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
    x=next(x for x in json.loads(Path(manifest).read_text())['files'] if x['path'].endswith('/'+Path(path).name));a=pin(path)
    assert (a['bytes'],a['sha256'])==(x['bytes'],x['sha256']),path
    return a
def dist(xs,eye=None):
    total=len(xs);x=sorted(v for v in xs if v is not None);n=len(x)
    if not n:return dict(n=0,total=total,missing=total,median=None,central95=None)
    lo,hi=math.ceil(.025*n),math.ceil(.975*n);z=dict(n=n,total=total,missing=total-n,median=float(np.median(x)),central95=[x[lo-1],x[hi-1]],inclusive_ranks=[lo,hi])
    if eye is not None:
        le=sum(v<=eye for v in x);ge=sum(v>=eye for v in x)
        z['Eye']=dict(value=eye,le=le,ge=ge,add_one_two_sided=min(1,2*min((1+le)/(n+1),(1+ge)/(n+1))),inside=x[lo-1]<=eye<=x[hi-1])
    return z
def summary(rows):
    e=read('PROTOCOL.json')['published_Eye_only'];out={k:dist([r['values'].get(k) for r in rows],e.get(k)) for k in ['C6','b','S2']}
    valid=[r for r in rows if r['values'].get('S2') is not None]
    out['Spearman_C6_S2']=float(stats.spearmanr([r['values']['C6'] for r in valid],[r['values']['S2'] for r in valid]).statistic) if len(valid)>1 else None
    out['largely_repeats_S2']=out['Spearman_C6_S2'] is not None and abs(out['Spearman_C6_S2'])>.6
    return out
def mw(x,y):
    z=stats.mannwhitneyu(x,y,alternative='less',method='asymptotic',use_continuity=True)
    return dict(U=float(z.statistic),p=float(z.pvalue))
def holm(d):
    running=0
    for i,k in enumerate(sorted(d,key=lambda k:d[k]['p'])):
        running=max(running,(len(d)-i)*d[k]['p']);d[k]['holm_p']=min(1,running)
    return d
def oracles():
    verify();clock('Stage1 before oracles')
    path=ROOT/'results/b_decomposition_20261029/generated/main_packets.jsonl';auth=authenticated(path,ROOT/'results/b_decomposition_20261029/GENERATED_MANIFEST.json');rows=load(path);jobs=[]
    for law in ['m8','full']:
        for r in [r for r in rows if r['id']==law][:4]:jobs.append(dict(id=law,trial=r['trial'],m=8 if law=='m8' else 'full',S=r['S'],stored_C6=r['values']['C6']))
    assert len(jobs)==8;z=node('oracles',jobs,'oracles');assert all(r['values']['C6']==r['stored_C6'] for r in z)
    save('ORACLES.json',dict(verdict='PASS',packets=8,exact_unrounded_C6=True,authenticated_step93=auth,values=z))
    clock('Stage1 oracle checkpoint')
def references():
    p=verify();assert read('ORACLES.json')['verdict']=='PASS';clock('Stage1 before m references')
    path=LANE2/'results/finite_m_card_s2_20261029/generated/main_packets.jsonl';auth=authenticated(path,LANE2/'results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json');old=load(path);jobs=[]
    for r in old:
        jobs.append(dict(id=r['law'],m=int(r['law'][1:]),trial=r['trial'],key_trial=r['key_trial'],S=r['S'],key_hash=r['key_hash'],source_hash=r['source_hash'],book=r['book'],language=r['language'],stored_S2=r['values']['S2']))
    z=node('reference',jobs,'m_reference');cohorts={}
    for m in [8,16,24,32]:
        q=[r for r in z if r['m']==m];assert len(q)==256 and sum(r['language']=='en' for r in q)==128
        cohorts['m'+str(m)]=summary(q)
    save('M_REFERENCE.json',dict(status='COMPLETE',source_equals_step93=True,source_evidence='Q.source(A) and W.totalEye(.6) complete arrays equal on all1024 saved packets; key/source hashes and ciphertext replay exact. Step92 and step93 sampler functions match after whitespace/comments.',authenticated_lane2=auth,cohorts=cohorts,extra_m16_A0='NOT_NEEDED: sources identical',regeneration='NOT_NEEDED: saved file authenticates',reference_roundtrip_packets=len(z)))
    # Fixed full comparator and descriptive historical m8/S01 references.
    path=ROOT/'results/b_decomposition_20261029/generated/pilot_packets.jsonl';authpilot=authenticated(path,ROOT/'results/b_decomposition_20261029/GENERATED_MANIFEST.json');pilot=[r for r in load(path) if r['id']=='full'];assert len(pilot)==64
    main=load(ROOT/'results/b_decomposition_20261029/generated/main_packets.jsonl')
    save('HISTORICAL_REFERENCE.json',dict(step93_main={law:summary([r for r in main if r['id']==law]) for law in ['m8','full','S01']},full64_C6=[r['values']['C6'] for r in pilot],authenticated_pilot=authpilot,main_S2='Not recomputed for this ancillary historical summary; original step93 packets have only C6/b and other decomposition components.'))
    clock('Stage1 reference checkpoint')
def generate(stage,m,n,arms,base):
    jobs=[]
    for i,t in enumerate(balanced(base,n)):
        for a in arms:jobs.append(dict(stage=stage,m=m,arm=a,trial=t,index=i,independent_key_base=96400000 if stage=='pilot' else 96500000))
    return node('batch',jobs,stage+'_m'+str(m))
def pilot():
    p=verify();clock('Stage2 before binding pilot');rows=generate('pilot',8,64,list(p['arms']),p['namespaces']['pilot']);vals=lambda a:[r['values']['C6'] for r in rows if r['arm']==a]
    contrasts=holm({a:mw(vals(a),vals('A0')) for a in ['A1','A2','A3']});control=mw(read('HISTORICAL_REFERENCE.json')['full64_C6'],vals('A0'))
    passed=any(z['holm_p']<.01 for z in contrasts.values()) and control['p']<.01
    save('PILOT.json',dict(pass_gate=passed,verdict='PROCEED' if passed else 'too weak to tell',cohorts={a:summary([r for r in rows if r['arm']==a]) for a in p['arms']},contrasts=contrasts,positive_control=control))
    if not passed:save('MAIN.json',dict(status='NOT_RUN',reason='binding pilot: too weak to tell'))
    clock('Stage2 pilot checkpoint',pass_gate=passed)
def reading(cells,contrasts):
    comparator=read('HISTORICAL_REFERENCE.json')['step93_main']['full']['C6']['median'];baseline=cells['A0']['C6']['median'];gap=baseline-comparator
    if gap<=0:return dict(reading='UNDEFINED',gap=gap,reason='nonpositive baseline gap')
    collapsed={a:baseline-cells[a]['C6']['median']>=.5*gap and contrasts[a]['holm_p']<.01 for a in ['A2','A3']}
    label='BOTH' if all(collapsed.values()) else ('TEXT' if collapsed['A2'] else ('KEY-STATE' if collapsed['A3'] else 'NEITHER'))
    return dict(reading=label,baseline_median=baseline,fixed_full_median=comparator,gap=gap,required_fall=.5*gap,collapses=collapsed,falls={a:baseline-cells[a]['C6']['median'] for a in contrasts})
def main():
    p=verify();assert read('PILOT.json')['pass_gate'];clock('Stage3 before m8 main')
    rows=generate('main',8,192,list(p['arms']),p['namespaces']['main_m8']);cells={a:summary([r for r in rows if r['arm']==a]) for a in p['arms']};v=lambda a:[r['values']['C6'] for r in rows if r['arm']==a]
    contrasts=holm({a:mw(v(a),v('A0')) for a in ['A1','A2','A3']});m8=dict(cohorts=cells,contrasts=contrasts,interpretation=reading(cells,contrasts));save('MAIN.json',dict(status='M8_COMPLETE',m8=m8));clock('Stage3 m8 checkpoint')
    rows=generate('main',16,128,['A2','A3'],p['namespaces']['main_m16']);old=[r for r in load(GEN/'m_reference_packets.jsonl') if r['m']==16];cells={'A0':summary(old),**{a:summary([r for r in rows if r['arm']==a]) for a in ['A2','A3']}}
    contrasts=holm({a:mw([r['values']['C6'] for r in rows if r['arm']==a],[r['values']['C6'] for r in old]) for a in ['A2','A3']});m16=dict(cohorts=cells,contrasts=contrasts,interpretation=reading(cells,contrasts),descriptive=True,A0_n=256,intervention_n=128)
    save('MAIN.json',dict(status='COMPLETE',m8=m8,m16=m16,readings_agree=m8['interpretation']['reading']==m16['interpretation']['reading']));clock('Stage3 m16 checkpoint')
def independent(S,p):
    a=[np.asarray(s,dtype=np.int64) for s in S];C=np.stack([np.bincount(s[o:],minlength=83) for s,o in zip(a,p['open'])]);n=C.sum(axis=1);res=C-n[:,None]/83;N=int(n.sum());pooled=C.sum(axis=0)
    c6=float(83/N*(np.sum(np.sum(res,axis=0)**2)-np.sum(res**2)));b=float(83*np.sum(pooled**2)/N-N);hits=opps=eligible=0
    for i in range(9):
        for j in range(i+1,9):
            k=min(len(a[i]),len(a[j]));neq=np.flatnonzero(a[i][:k]!=a[j][:k]);d=int(neq[0]) if len(neq) else k
            if 0<d<k:
                lo=d+1;hi=min(k,d+33);hits+=int(np.count_nonzero(a[i][lo:hi]==a[j][lo:hi]));opps+=hi-lo;eligible+=1
    return dict(C6=c6,b=b,S2=hits if eligible else None,S2_opportunities=opps)
def validate():
    p=verify();clock('Stage4 before validation');rows=load(GEN/'pilot_m8_packets.jsonl')
    if read('PILOT.json')['pass_gate']:rows+=load(GEN/'main_m8_packets.jsonl')+load(GEN/'main_m16_packets.jsonl')
    rng=random.Random(p['namespaces']['validation']);sample=rng.sample(rows,20);errors=[]
    for r in sample:
        z=independent(r['S'],p)
        for k,v in z.items():
            if k in ['C6','b']:assert math.isclose(v,r['values'][k],rel_tol=1e-11,abs_tol=1e-9);errors.append(abs(v-r['values'][k]))
            else:assert v==r['values'][k]
    cohorts={};pairing={};reset_attempts=[]
    for r in rows:
        assert r['roundtrip_characters']==1027 and r['doubles']==0
        assert r['opening_tree_exact'] or r['arm']=='A1'
        assert all(x!=y for s in r['S'] for x,y in zip(s,s[1:]))
        k=(r['stage'],r['m'],r['trial']);pairing.setdefault(k,set()).add(r['baseline_source_hash'])
        if r['arm']=='A1':assert len(set(r['key_hashes']))==9 and len(set(r['key_trials']))==9
        if r['arm']=='A2':assert len(set(r['independent_offsets']))==9 and r['book']['start'] not in r['independent_offsets']
        if r['arm']=='A3':
            assert len(r['reset_decks'])==9 and all(sorted(d)==list(range(83)) for d in r['reset_decks']);reset_attempts.append(r['reset_attempts'])
        cell=cohorts.setdefault(f"{r['stage']}_m{r['m']}_{r['arm']}",dict(n=0,en=0,fi=0,books=set()))
        cell['n']+=1;cell[r['language']]+=1;cell['books'].add(r['book']['id'])
    for c in cohorts.values():assert c['en']==c['fi'] and len(c['books'])==9;c['books']=sorted(c['books'])
    assert all(len(s)==1 for s in pairing.values())
    replay=rng.sample(rows,16);jobs=[{k:r[k] for k in ['stage','m','arm','trial','index','independent_key_base']} for r in replay];node('batch',jobs,'byte_replay')
    expected=''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in replay).encode();actual=(GEN/'byte_replay_packets.jsonl').read_bytes();assert expected==actual
    save('VALIDATION.json',dict(verdict='PASS',fresh_packets=len(rows),fresh_roundtrip_characters=len(rows)*1027,historical_reference_roundtrips=read('M_REFERENCE.json')['reference_roundtrip_packets'],zero_adjacent_doubles=True,exact_opening_tree='All except intentionally relaxed A1 ciphertext tree; all plaintext trees exact',cohorts=cohorts,paired_baseline_sources=True,independent_packets=[{k:r[k] for k in ['stage','m','arm','trial']} for r in sample],independent_C6_b_max_absolute_error=max(errors),independent_S2_and_opportunities_exact=True,byte_replay=dict(packets=16,bytes=len(actual),sha256=hashlib.sha256(actual).hexdigest(),exact=True),reset_proposal_counts=dict(total=sum(reset_attempts),packets=len(reset_attempts),maximum=max(reset_attempts)),pins_unchanged=True,Eye_reads_hashes_computations=0))
    clock('Stage4 validation checkpoint')
def manifest():
    verify();clock('manifest before');files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()];save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),scope='Only task-owned ignored bulk; no Eye arrays or other-lane writes'));clock('manifest checkpoint')
if __name__=='__main__':{'freeze':freeze,'oracles':oracles,'references':references,'pilot':pilot,'main':main,'validate':validate,'manifest':manifest}[sys.argv[1]]()
