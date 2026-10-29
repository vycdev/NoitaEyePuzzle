"""Step93: frozen b decomposition; one single-thread Node child and controller."""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v]='1'
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import time
sys.dont_write_bytecode=True
import numpy as np
from scipy import stats
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/b_decomposition_20261029';GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T11:07:11+00:00')
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
OLD=ROOT/'results/card_redteam_20261029/generated/checkout/results/card_redteam_20261029/generated'
NODE=['node','--single-threaded','--v8-pool-size=1']
def now():return dt.datetime.now(dt.timezone.utc)
def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def pin(path):
    p=Path(path);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json');elapsed=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now().isoformat(),charged_seconds=elapsed,remaining_seconds=10800-elapsed))+'\n')
    assert elapsed<10800,'hard three-hour cap'
    return elapsed
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for x in read('PROTOCOL.json')['pins']:assert pin(x['path'])==x,x['path']
def load(path):return [json.loads(s) for s in Path(path).read_text().splitlines()]
def balanced(base,n):
    result=[];en=fi=0;t=base
    while len(result)<n:
        if t%9<3:
            if en<n//2:result.append(t);en+=1
        elif fi<n//2:result.append(t);fi+=1
        t+=1
    return result
def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='greater of UTC elapsed and monotonic elapsed plus setup; owner declares Mac never sleeps'))
    clock('Stage0 before freeze')
    rep=json.loads((ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json').read_text())
    positions=[set() for _ in range(9)]
    for c in rep['passage_only']['classes']:
        for x in c:positions[x['body']].add(x['position'])
    old=json.loads((ROOT/'results/card_redteam_20261029/PROVENANCE.json').read_text())
    paths=[x['path'] for x in old['dependencies']]+[x['path'] for x in old['source_books']]
    paths+=['AGENTS.md','results/mixing_dial_confirmation_20261029/SAMPLER.diff','results/repeat_map_20261029/EYE_REPEAT_MAP.json','scripts/marathon8b_encoders_20261029.cjs','scripts/marathon8b_deckkeys_20261029.cjs','scripts/b_decomposition_20261029.py','scripts/b_decomposition_20261029.cjs']
    paths += [str(LANE2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json'),str(LANE2/'results/route_lock_followup_20261029/worker.cjs'),str(LANE2/'results/route_lock_followup_20261029/PROTOCOL.json'),str(LANE2/'scripts/marathon8b_encoders_20261029.cjs')]
    pins=[pin(x) for x in dict.fromkeys(paths)]
    for x in old['dependencies']+old['source_books']:
        assert pin(x['path'])['sha256']==x['sha256'],x['path']
    assert pin('scripts/marathon8b_encoders_20261029.cjs')['sha256']==pin(LANE2/'scripts/marathon8b_encoders_20261029.cjs')['sha256']
    card=json.loads((LANE2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json').read_text())
    p=dict(task='step93 lane1 Why b? frozen opening-removed decomposition',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,
      names=rep['names'],lengths=rep['lengths'],open=[24,24,24,5,9,5,20,20,20],N=876,bins=83,
      framing='Zero-based c1 arrays, c0 removed; keep t>=open[i], INCLUDING the first fork position. Symmetric opening mask is NOT detector cuts. Sum kept lengths876.',
      b='Pearson uniform X2=(83*sum_label count^2-N^2)/N, exact card-v2 definition.',eye_b=next(x['eye'] for x in card['items'] if x['name']=='b'),
      repeat_positions=[sorted(x) for x in positions],
      C4_mask='FIXED Eye passage_only equivalence-class position union, intersected with unprotected positions, for EVERY law and Eye. These codecs expose source-copy events but no ciphertext-repeat-position mask; do not substitute source events or rerun detectors. C4 is positional, not an inferred causal repeat share.',
      components=[
       dict(id='C1',name='between-message heterogeneity',primary='sum_i X2(U_i versus uniform83) - b; row expected n_i/83; not a pooled-frequency contingency test'),
       dict(id='C2',name='label concentration',primary='sum eight largest pooled per-label Pearson contributions / b',secondary='Gini of all83 nonnegative pooled Pearson contributions, sum_i(2i-84)x_(i)/(83*sum x), ascending one-based i; same component, no second gate'),
       dict(id='C3',name='short-lag same-label recurrence',primary='raw count of within-U same-label pairs at lags2..8 / raw count at lags9..40; both endpoints unprotected; lag1 omitted; denominator0 is definition failure'),
       dict(id='C4',name='fixed repeat-position excess',primary='X2(mask)/n_mask - X2(complement)/n_complement, each versus uniform83'),
       dict(id='C5',name='early-minus-late excess',primary='pool first floor(n_i/2) of every U_i as early, remainder late; X2(early)/n_early - X2(late)/n_late'),
       dict(id='C6',name='cross-message covariance contribution',primary='(83/N)*2*sum_i<j sum_a (c_ia-n_i/83)*(c_ja-n_j/83)',justification='Exact additive cross term in b: b=(83/N)*sum_i,a centered_count^2 + C6. Positive C6 means message label imbalances reinforce each other, a possible mechanism distinct from unequal row marginals. Related to C1; no claim of independence.')],
      source='UNCHANGED step76 totalEye(trial,.6) in mixing_dial_confirmation_20261029.cjs, SAMPLER.diff pinned; nine source books pinned; no resampling or replacement',
      encoders='UNCHANGED step82 deckCodec and mixing_dial_flatness.makeKey(8/full); step89 S01 key/codec from identical pinned marathon8b_encoders module. No closure or passage detection.',
      namespaces=dict(base=93000000,pilot=93000000,main=93100000,validation=2026102993),
      sample_sizes=dict(pilot=dict(m8=64,full=64,S01=64),main=dict(m8=256,full=256,S01=128)),
      allocation='balanced(base,n): increasing trial IDs retaining exactly half trial%9<3 EN and half FI, across all9books. Same trial sources paired across laws; key_trial=trial. Pilot/main disjoint. Each law has unique keys; no outcome-based replacement.',
      oracles='First4 saved step82 fresh m8 and first4 full packets, authenticate full packet/scalar files against committed manifest, compare exact stored b. Card-input Eye packet is ignored rather than committed: defer sole Eye definition audit to Stage4; mismatch stops before components.',
      pilot_gate='Two-sided asymptotic Mann-Whitney U with tie and continuity correction, m8 versus full; Holm across six primary components, adjusted p<.01. Also sign(median_m8(C)-median_full(C)) MUST equal sign(median_m8(b)-median_full(b)), nonzero. Strict raw direction rule; no sign flipping or choice using correlations. Pearson correlation with b over all192 pilot packets and over m8/full128 reported descriptively. S01 descriptive for all components. If none proceed STOP too weak to tell, no main and no Eye.',
      main='Fresh packets only. Median average middle2; inclusive central95 ranks7/250 of256, ranks4/125 of128. Effect rank-biserial delta=2*U_m8/(256*256)-1, positive means m8 larger; descriptive MW p.',
      partial_correlation='For m8/full512, Pearson correlation between component and b residuals after OLS on intercept, law dummy, and eight book dummies (book absorbs language); within-law/source association, no other components controlled.',
      gap_accounting='Descriptive OLS on m8/full512: baseline b~intercept+law_m8+8book dummies, then add ONE component. Accounted fraction=(baseline law coefficient-adjusted law coefficient)/baseline law coefficient, untruncated. Also report component coefficient and R2 increment. Components overlap; fractions must not be summed and are not causal mediation.',
      eye='ONE raw read/computation in Stage4, b first exact110.9041095890411; only proceeding components plus C2 ancillary Gini if C2 proceeds; descriptive per-label and per-message b attribution tables. Independent NumPy validation from saved arrays in same stage, no second raw read, no fitting.',
      rank='inclusive add-one two-sided min(1,2*min((1+#cohort<=Eye)/(n+1),(1+#cohort>=Eye)/(n+1))); central95 containment separate, ties inside',
      reading='SLOW-MIXING SIGNATURE if inside m8 and outside full on >=1 proceeding component; SOURCE/POSITION SIGNATURE if outside m8 on >=1; both flags may coexist and both will be reported; NEUTRAL only if neither. No new components after Eye.',
      validation='All production packets supplied-key roundtrip1027, zero adjacent doubles, exact lengths and all36 opening-tree LCPs. Independently compute every synthetic component on20 seed-selected production packets with short NumPy code; Eye only proceeding components from cached arrays. One byte-for-byte seed replay of16 original packets. Verify all9books, language balance, source pairing, unique keys, pins and ignored-bulk manifest.',
      resources='One Python controller plus one single-thread Node child, numerical/UV pools1, V8 pool1; sequential workers, awaited, no other-process intervention.',
      owned=['scripts/b_decomposition_20261029.py','scripts/b_decomposition_20261029.cjs','results/b_decomposition_20261029/','notes/B_DECOMPOSITION_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],pins=pins)
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 frozen checkpoint')
def node(mode,src,dst):
    remaining=10800-clock(mode+' before worker')-300;assert remaining>0
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(dst.name+'.log')).open('w') as log:
        subprocess.run(NODE+[str(ROOT/'scripts/b_decomposition_20261029.cjs'),mode,str(src),str(dst),str(time.time()+remaining)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=remaining,check=True)
def oracles():
    verify();clock('Stage1 oracles before');manifest=json.loads((ROOT/'results/card_redteam_20261029/GENERATED_MANIFEST.json').read_text())['files'];checks=[]
    for name in ['fresh_packets.jsonl','fresh_scored.jsonl']:
        expected=next(x for x in manifest if x['path'].endswith('/'+name));actual=pin(OLD/name)
        assert actual['bytes']==expected['bytes'] and actual['sha256']==expected['sha256'];checks.append(actual)
    rows=load(OLD/'fresh_packets.jsonl');scores=load(OLD/'fresh_scored.jsonl');jobs=[]
    for law in ['m8','full']:
        for p in [x for x in rows if x['id']==law][:4]:
            q=next(x for x in scores if x['id']==law and x['trial']==p['trial']);jobs.append(dict(id=law,trial=p['trial'],S=p['S'],stored_b=q['b']))
    assert len(jobs)==8
    src=GEN/'oracle_inputs.json';src.write_text(json.dumps(jobs));dst=GEN/'oracle_values.json';node('oracles',src,dst)
    values=json.loads(dst.read_text());assert all(x['computed_b']==x['stored_b'] for x in values)
    save('ORACLES.json',dict(verdict='PASS',packets=8,authenticated_inputs=checks,values=[{k:v for k,v in x.items() if k!='S'} for x in values],Eye_b='DEFERRED to Stage4: saved card-input packet ignored, not committed; no Eye arrays read'))
    clock('Stage1 oracles complete checkpoint')
def generate(stage,counts):
    verify();p=read('PROTOCOL.json');base=p['namespaces'][stage];jobs=[]
    for i,t in enumerate(balanced(base,max(counts.values()))):
        for law,n in counts.items():
            if i<n:jobs.append(dict(stage=stage,id=law,trial=t,key_trial=t))
    src=GEN/(stage+'_jobs.json');src.write_text(json.dumps(jobs));dst=GEN/(stage+'_packets.jsonl');node('batch',src,dst);return load(dst)
def dist(xs):
    x=sorted(xs);n=len(x);lo,hi=(7,250) if n==256 else ((4,125) if n==128 else (2,63))
    return dict(n=n,median=float(np.median(x)),central95=[x[lo-1],x[hi-1]],inclusive_ranks=[lo,hi],mean=float(np.mean(x)))
def pearson(x,y):return float(stats.pearsonr(x,y).statistic)
def mw(x,y):
    z=stats.mannwhitneyu(x,y,alternative='two-sided',method='asymptotic',use_continuity=True)
    return dict(U=float(z.statistic),p=float(z.pvalue),rank_biserial=float(2*z.statistic/(len(x)*len(y))-1))
def pilot():
    verify();assert read('ORACLES.json')['verdict']=='PASS';clock('Stage2 pilot before');rows=generate('pilot',read('PROTOCOL.json')['sample_sizes']['pilot']);ids=[x['id'] for x in read('PROTOCOL.json')['components']];result={}
    vals=lambda law,k:[r['values'][k] for r in rows if r['id']==law]
    bdir=int(np.sign(np.median(vals('m8','b'))-np.median(vals('full','b'))))
    for k in ids:
        a,b=vals('m8',k),vals('full',k);z=mw(a,b);direction=int(np.sign(np.median(a)-np.median(b)))
        result[k]=dict(**z,median_direction_m8_minus_full=direction,b_direction=bdir,direction_pass=direction==bdir and direction!=0,
          correlation_b_pooled192=pearson([r['values'][k] for r in rows],[r['values']['b'] for r in rows]),
          correlation_b_m8_full128=pearson([r['values'][k] for r in rows if r['id']!='S01'],[r['values']['b'] for r in rows if r['id']!='S01']),
          cohorts={law:dist(vals(law,k)) for law in ['m8','full','S01']})
    running=0
    for i,k in enumerate(sorted(ids,key=lambda k:result[k]['p'])):
        running=max(running,(len(ids)-i)*result[k]['p']);result[k]['holm_p']=min(1,running);result[k]['proceeds']=result[k]['holm_p']<.01 and result[k]['direction_pass']
    proceed=[k for k in ids if result[k]['proceeds']]
    save('PILOT.json',dict(n=192,b={law:dist(vals(law,'b')) for law in ['m8','full','S01']},components=result,proceed=proceed,verdict='PROCEED' if proceed else 'too weak to tell'))
    clock('Stage2 pilot complete checkpoint')
    if not proceed:
        save('COHORTS.json',dict(status='NOT_RUN',reason='binding pilot STOP'))
        save('EYE_COMPONENTS.json',dict(status='NOT_RUN',reason='binding pilot STOP; zero Eye reads/computations'))
def design(rows):
    books=sorted({r['book']['id'] for r in rows});return np.array([[1.,float(r['id']=='m8')]+[float(r['book']['id']==b) for b in books[1:]] for r in rows])
def ols(X,y):
    beta=np.linalg.lstsq(X,y,rcond=None)[0];res=y-X@beta
    return beta,res,float(1-np.sum(res*res)/np.sum((y-y.mean())**2))
def main_cohorts():
    verify();assert read('PILOT.json')['proceed'];clock('Stage3 main before');rows=generate('main',read('PROTOCOL.json')['sample_sizes']['main']);pair=[r for r in rows if r['id']!='S01'];X=design(pair);b=np.array([r['values']['b'] for r in pair]);base,rb,r2=ols(X,b);result={}
    for k in read('PILOT.json')['proceed']:
        x=np.array([r['values'][k] for r in pair]);_,rx,_=ols(X,x);adj,_,r2a=ols(np.column_stack([X,x]),b)
        vals=lambda law:[r['values'][k] for r in rows if r['id']==law]
        result[k]=dict(cohorts={law:dist(vals(law)) for law in ['m8','full','S01']},effect=mw(vals('m8'),vals('full')),partial_correlation_with_b=pearson(rx,rb),
          gap_accounting=dict(baseline_law_gap=float(base[1]),adjusted_law_gap=float(adj[1]),component_coefficient=float(adj[-1]),accounted_fraction=float((base[1]-adj[1])/base[1]),R2_increment=r2a-r2))
    save('COHORTS.json',dict(status='COMPLETE',n=640,b={law:dist([r['values']['b'] for r in rows if r['id']==law]) for law in ['m8','full','S01']},components=result))
    clock('Stage3 main complete checkpoint')
def independent(S,which):
    """Separate NumPy implementation; imports no JS or historical scorer."""
    p=read('PROTOCOL.json');U=[np.asarray(s[o:],dtype=int) for s,o in zip(S,p['open'])];C=np.stack([np.bincount(s,minlength=83) for s in U]);n=C.sum(axis=1);N=int(n.sum());c=C.sum(axis=0)
    expected=N/83;v=(c-expected)**2/expected;b=float(v.sum());out={'b':b}
    chi=lambda a:float(np.sum((np.bincount(a,minlength=83)-len(a)/83)**2/(len(a)/83)))
    if 'C1' in which:out['C1']=float(np.sum((C-n[:,None]/83)**2/(n[:,None]/83))-b)
    if 'C2' in which:
        out['C2']=float(np.sort(v)[-8:].sum()/b);out['C2_gini']=float(np.abs(v[:,None]-v).sum()/(2*83*v.sum()))
    if 'C3' in which:
        hits=np.array([sum(np.count_nonzero(s[d:]==s[:-d]) for s in U) for d in range(2,41)]);out['C3']=float(hits[:7].sum()/hits[7:].sum())
    if 'C4' in which:
        mask=[np.isin(np.arange(o,len(s)),positions) for s,o,positions in zip(S,p['open'],p['repeat_positions'])];yes=np.concatenate([s[m] for s,m in zip(U,mask)]);no=np.concatenate([s[~m] for s,m in zip(U,mask)]);out['C4']=chi(yes)/len(yes)-chi(no)/len(no)
    if 'C5' in which:
        a=np.concatenate([s[:len(s)//2] for s in U]);z=np.concatenate([s[len(s)//2:] for s in U]);out['C5']=chi(a)/len(a)-chi(z)/len(z)
    if 'C6' in which:
        residual=C-n[:,None]/83;out['C6']=float(83/N*(np.sum(residual.sum(axis=0)**2)-np.sum(residual**2)))
    return out
def compare(values,S,which):
    z=independent(S,which)
    for k,v in z.items():assert math.isclose(v,values[k],rel_tol=1e-11,abs_tol=1e-9),(k,v,values[k])
    return max(abs(v-values[k]) for k,v in z.items())
def eye():
    verify();p=read('PROTOCOL.json');gate=read('PILOT.json');assert gate['proceed'];assert read('COHORTS.json')['status']=='COMPLETE'
    clock('Stage4 sole Eye computation before');dst=GEN/'Eye.json';node('eye',OUT/'PILOT.json',dst);e=json.loads(dst.read_text())
    if not e['reconciliation_pass']:
        save('EYE_COMPONENTS.json',dict(status='DEFINITION_AUDIT_STOP',expected=p['eye_b'],actual=e['b'],raw_reads=1));clock('Stage4 definition audit STOP');return
    error=compare(e['values'],e['S'],gate['proceed']);rows=load(GEN/'main_packets.jsonl');results={};slow=[];source=[]
    for k in gate['proceed']:
        x=e['values'][k];ranks={}
        for law in ['m8','full','S01']:
            a=[r['values'][k] for r in rows if r['id']==law];n=len(a);le=sum(v<=x for v in a);ge=sum(v>=x for v in a);d=read('COHORTS.json')['components'][k]['cohorts'][law];lo,hi=d['central95']
            ranks[law]=dict(n=n,le=le,ge=ge,add_one_two_sided=min(1,2*min((1+le)/(n+1),(1+ge)/(n+1))),central95=[lo,hi],inside=lo<=x<=hi)
        if ranks['m8']['inside'] and not ranks['full']['inside']:slow.append(k)
        if not ranks['m8']['inside']:source.append(k)
        results[k]=dict(Eye=x,cohorts=ranks)
    reading=[]
    if slow:reading.append('SLOW-MIXING SIGNATURE')
    if source:reading.append('SOURCE/POSITION SIGNATURE')
    if not reading:reading=['NEUTRAL']
    save('EYE_COMPONENTS.json',dict(status='COMPLETE',b=e['b'],raw_reads=1,reconciliation_pass=True,components=results,C2_gini=e['values'].get('C2_gini'),per_label=e['values']['per_label'],per_message=e['values']['per_message'],reading=reading,slow_mixing_components=slow,source_position_components=source,independent_max_abs_error=error))
    clock('Stage4 Eye computation and cached independent validation complete checkpoint')
def validate():
    verify();clock('Stage6 validation before');p=read('PROTOCOL.json');rows=load(GEN/'pilot_packets.jsonl');main=GEN/'main_packets.jsonl'
    if main.exists():rows+=load(main)
    rng=random.Random(p['namespaces']['validation']);sample=rng.sample(rows,20);errors=[compare(r['values'],r['S'],[c['id'] for c in p['components']]) for r in sample]
    prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];cohorts={};paired={}
    for r in rows:
        assert r['roundtrip_characters']==1027 and r['doubles']==0
        S=r['S'];assert list(map(len,S))==p['lengths'];assert all(a!=b for s in S for a,b in zip(s,s[1:]))
        cp=[]
        for i,s in enumerate(S):
            for t in S[i+1:]:
                n=0
                while n<min(len(s),len(t)) and s[n]==t[n]:n+=1
                cp.append(n)
        assert cp==prefix
        paired.setdefault((r['stage'],r['trial']),set()).add(r['source_hash'])
        c=cohorts.setdefault(r['stage']+'_'+r['id'],dict(n=0,en=0,fi=0,books=set(),keys=set()))
        c['n']+=1;c[r['language']]+=1;c['books'].add(r['book']['id']);c['keys'].add(r['key_hash'])
    assert all(len(x)==1 for x in paired.values())
    for c in cohorts.values():
        assert c['en']==c['fi'] and len(c['books'])==9 and len(c['keys'])==c['n'];c['books']=sorted(c['books']);c['distinct_keys']=len(c.pop('keys'))
    replay=rng.sample(rows,16);src=GEN/'replay_jobs.json';src.write_text(json.dumps([{k:r[k] for k in ['stage','id','trial','key_trial']} for r in replay]));dst=GEN/'replay_packets.jsonl';node('batch',src,dst)
    expected=''.join(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n' for r in replay).encode();actual=dst.read_bytes();assert expected==actual,'byte replay'
    eyecheck=read('EYE_COMPONENTS.json')
    save('VALIDATION.json',dict(verdict='PASS',packets=len(rows),roundtrip_characters=len(rows)*1027,zero_doubles=True,exact_opening_tree=True,source_pairing=True,cohorts=cohorts,
      independent_packets=[{k:r[k] for k in ['stage','id','trial']} for r in sample],all_synthetic_components_checked=True,independent_max_abs_error=max(errors),
      Eye=dict(status=eyecheck['status'],extra_raw_reads=False,checked_components=list(eyecheck.get('components',{})),max_abs_error=eyecheck.get('independent_max_abs_error')),
      byte_replay=dict(packets=16,bytes=len(actual),sha256=hashlib.sha256(actual).hexdigest(),exact=True),pins_unchanged=True))
    files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),scope='Only owned generated subtree; cached Eye arrays ignored; no unrelated result/raw/truth/scratch traversal'))
    clock('Stage6 validation complete checkpoint')
if __name__=='__main__':
    {'freeze':freeze,'oracles':oracles,'pilot':pilot,'main':main_cohorts,'eye':eye,'validate':validate}[sys.argv[1]]()
