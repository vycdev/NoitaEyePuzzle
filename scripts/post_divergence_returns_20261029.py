"""Frozen source/mixing study; a single controller and one single-thread Node child."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import random
import re
import subprocess
import sys
import time
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/post_divergence_returns_20261029'
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T09:50:25+00:00')
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
STATS=['S2','C1','C2']
def now():return dt.datetime.now(dt.timezone.utc)
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(n):
    p=ROOT/n
    return dict(path=str(n),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json');s=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=s,remaining_seconds=10800-s)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if s>=10800:raise RuntimeError('three-hour cap')
    return s
def dependencies():
    todo=['scripts/post_divergence_returns_20261029.cjs'];seen=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n)
        for d in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",(ROOT/n).read_text()):
            p=str(Path(n).parent/d)
            if p.endswith(('.cjs','.js')):todo.append(p)
    return [pin(n) for n in sorted(seen)]+[pin('scripts/post_divergence_returns_20261029.py')]
def init():
    OUT.mkdir(exist_ok=True);assert not (OUT/'PROTOCOL.json').exists()
    for n in ['tmp','cache','logs']:(GEN/n).mkdir(parents=True,exist_ok=True)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='greater of UTC elapsed and same venv-Python monotonic elapsed plus setup; owner-declared never-sleep Mac'))
    clock('Stage0 before freeze')
    old=json.loads((ROOT/'results/map_continuity_20261029/PROTOCOL.json').read_text())
    for b in old['source']['books']:assert pin(b['path'])=={k:b[k] for k in ['path','bytes','sha256']}
    assert pin('results/map_continuity_20261029/PROTOCOL.json')['sha256']=='67d7037bd12db4690163639261ea0229fb6af3cc289806754d5e94e0ad407480'
    p=dict(task='step86 lane1 post-divergence returns, source law versus mixing',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      framing=dict(names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],lengths=[98,102,117,101,136,123,118,119,113],c0='excluded metadata; shared reset, c1 bodies, zero-based positions',opening='unchanged R.PREFIX and OPEN; preserve every fork character'),
      statistics=dict(S2='Exact imported MC.rejoins from step83, protocol67d7037bd12db4690163639261ea0229fb6af3cc289806754d5e94e0ad407480. Every i<j pair with nonempty ciphertext prefix and later first mismatch d: equal outputs at d+1..min(d+32,n-1), pooled. Exclude mismatch, truncate at shorter end; null if no eligible pair. Oracle replays all192 step83 PilotA packets before new plants.',
        C1='Return profile: bands distances[1,8),[8,16),[16,33), so distance32 is retained. (late/17)/(early/7); null if early=0. Fixed nominal band-width normalization, even for truncated windows. Intermediate band reported descriptively as a component.',
        C2='For each eligible pair call it reconverging iff any equality has distance>4 within the S2 window. Sum ALL S2 returns of reconverging pairs divided by their number; null if none. Hypothesized source normalization, not assumed independent of source.'),
      missing='Store null, keep every packet in denominators. For upper-tail threshold/rank, missing reference occupies +infinity (quantile stored null if there); missing test never rejects. Descriptive order-stat quantiles include these missing slots. No dropping or zero imputation.',
      source=dict(books=old['source']['books'],arms={
        'A':'Exact step76 W.totalEye(trial,.6): P.source(trial,0),12% independent different-letter substitutions, four forced motif copies lags30/35 plus .6 optional membership, same9 books and opening tree.',
        'B':'Exact step77 no-copy P.source(trial,0), no inserted motifs, manufactured common background and12% substitutions retained.',
        'C':'Begin B. At EVERY shared-opening tree split (t increasing0..24, parents/children ordered by minimum message index), each child group receives an independent uniform contiguous natural-text suffix beginning at t+1 from the same selected pinned book. Force only fork position t to the original skeletons distinct sibling labels; child members share the draw until the next split, then redraw. RNG202610290860+600000000+trial*163; one sequential offset per child; suffix length=max child body length-t-1, shorter children truncate. All fork lengths remain exactly R.PREFIX. No motifs, no substitutions on fresh suffixes, no resampling. This replaces the aborted pre-outcome per-body-max-opening adapter.',
        'D':'Same exact dose-zero P.source algorithm and seed, change only threshold12 to30; then insert same events/tokens/positions as W.totalEye(trial,.6). rate12 adapter must equal imported P.source on16 fixed trials. All opening tree, nine-message geometry and motif parameters preserved.'}),
      laws='step82 independent card_redteam deckCodec/decode and trackerCodec/decode. m4/m8/m16/m32 use unchanged K.makeKey(m,A,key_trial), varying only m. full uses its separate unchanged XGAK prior; not a proved limit of finite m. T_v2 uses unchanged E.makeKey(T01,A,key_trial). Unchanged iteration58 detector C.detect on all packets, passage count descriptive audit only.',
      seeds=dict(A={a:87000000+i*10000 for i,a in enumerate('ABCD')},B={a:87100000+i*10000 for i,a in enumerate('ABCD')},reference={a:87200000+i*10000 for i,a in enumerate('ABCD')},oracle=202610290861,validation=202610290865),
      allocation='Increasing trial ids from each base; interleave equal EN trial%9<3 and FI trial%9>=3; cycle all9 books; key_trial=trial, source paired across laws, m32 PilotB uses first32 of64. All namespaces disjoint from step83 and each other. No replacement or reseeding.',
      pilot_A=dict(n=32,laws=['m4','m8','m16','m32','full','T_v2'],arms=list('ABCD'),selection='None; all distributions descriptive. Balanced two-way ANOVA sums of squares on raw S2 for five deck laws (exclude T_v2): law,arm,interaction,residual; report each fraction of total and source/law ratio. No inferential ANOVA p.'),
      pilot_B=dict(n=64,m32_n=32,laws=['m8','m16','full','m32'],arms=list('ABCD'),primary_gate='In EACH arm, separately, at least80% of m8 AND at least80% of m16 packets must be STRICTLY ABOVE that arms fresh full upper95 point. Inverse empirical CDF rankceil(.95*64)=61. Missing never rejects. Any failure stops references and ALL Eye access.',
        bracket='For each S2,C1,C2 fixed high direction m8>m16>m32: compute fractions strictly above weaker laws empirical upper95 point for8vs16,16vs32,8vs32, allarms. At least80% on every comparison/arm required; choose at mostone by fixed priority S2,C1,C2. Also report empirical strict superiority as descriptive, not gate. No reselection after confirmation.'),
      reference=dict(A={'m8':400,'m16':400,'full':400,'m32':128,'T_v2':128},BCD={'m8':128,'m16':128,'full':128},language='halfEN/halfFI; entirely fresh; roundtrip every packet and assert zero adjacent doubles'),
      primary='Exactly ONE comparison: Eye S2 ABOVE full in default armA; inclusive add-one p=(1+#full>=Eye)/401, reject p<.05, floor1/401. This rejects only frozen full-key/source prior, never all mathematical deck ciphers. Every other comparison secondary/descriptive.',
      eye=dict(authorized_only_if_primary_B_pass=True,input='data/derived/messages.json',access='One read of9 bodies; S2 plus at most the bracket-selected companion if different fromS2. Per-pair S2 rows and historical25-window reconciliation are descriptive components, not additional tested packet statistics. No fitting. Save raw bodies ignored for independent replay.',
        historical='Oct23 reports56/900 over ALL36pairs, positions[d,d+25), and also56/900 at[d+1,d+26), versus uniform expectation900/83=10.843. S2 uses32post-mismatch positions, skips mismatch, includes nonempty-prefix pairs only. All9already historically exposed; no fresh holdout claim.'),
      oracles=['identical post-divergence ciphertext suffix:32returns','4096random83relations, expected4096*32/83,within6PoissonSD','hand83-card m8,read0/40,S+1,T0eight swaps50..65,T1swap2/3+seven50..63,one substitution atd1,32postpositions:30returns;onlydistances3/4fail','16rate12exact source replays','192step83PilotA exact S2 replays'],
      validation='Independent Python expression of ALL3 frozen statistics on16 uniformly selected completed packets (seed202610290865), plus permitted Eye statistics on saved sole-read bodies if reached. Check source pairing,language/book counts,key hashes,allroundtrips/doubles. Packet arrays ignored,commit hash/size manifest and scalar TSV.',
      owned=['scripts/post_divergence_returns_20261029*','results/post_divergence_returns_20261029/','notes/POST_DIVERGENCE_RETURNS_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],
      processes='One Python controller plus at most one single-thread Node child,allnumerical/UV/V8pools1,no agents;allchildrenawaited',code=dependencies(),preserved=[pin('AGENTS.md'),pin('results/card_redteam_20261029/REPRODUCE.md'),pin('results/mixing_dial_confirmation_20261029/SAMPLER.diff'),pin('results/map_continuity_20261029/PROTOCOL.json')])
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin('results/post_divergence_returns_20261029/PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 frozen checkpoint')
def verify():
    p=read('PROTOCOL.json');assert pin('results/post_divergence_returns_20261029/PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for b in p['code']+p['preserved']+p['source']['books']:assert pin(b['path'])=={k:b[k] for k in ['path','bytes','sha256']},b['path']
def node(mode,src,dst,cap):
    timeout=min(cap,10800-clock(mode+' before child')-600);assert timeout>0
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(dst.stem+'.log')).open('w') as f:
        subprocess.run(NODE+[str(ROOT/'scripts/post_divergence_returns_20261029.cjs'),mode,str(src),str(dst),str(time.time()+timeout)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)
def balanced(base,n):
    a=[];b=[];t=base
    while len(a)<n//2 or len(b)<n//2:
        g=a if t%9<3 else b
        if len(g)<n//2:g.append(t)
        t+=1
    return [v for pair in zip(a,b) for v in pair]
def generate(label,stage,counts,arm):
    jobs=[];trials=balanced(read('PROTOCOL.json')['seeds'][stage][arm],max(counts.values()))
    for i,t in enumerate(trials):
        for law,n in counts.items():
            if i<n:jobs.append(dict(law=law,trial=t,key_trial=t,arm=arm,stage=label))
    src=GEN/(label+'_'+arm+'_jobs.json');src.write_text(json.dumps(jobs))
    dst=GEN/(label+'_'+arm+'_packets.jsonl');node('batch',src,dst,1800)
    return [json.loads(v) for v in dst.read_text().splitlines()]
def quantile(a,q):
    x=sorted(a,key=lambda v:math.inf if v is None else v);return x[max(0,math.ceil(q*len(x))-1)]
def distribution(rows,s):
    a=[p['values'][s] for p in rows]
    return dict(n=len(a),missing=a.count(None),quantiles={str(q):quantile(a,q) for q in [.025,.05,.5,.95,.975]})
def powers(rows,s,hi,lo):
    a=[p['values'][s] for p in rows if p['law']==hi];b=[p['values'][s] for p in rows if p['law']==lo];t=quantile(b,.95)
    hits=sum(x is not None and t is not None and x>t for x in a)
    superior=sum(x is not None and y is not None and x>y for x in a for y in b)
    return dict(upper95=t,hits=hits,n=len(a),power=hits/len(a),strict_superiority=superior/(len(a)*len(b)))
def variance(rows):
    rows=[p for p in rows if p['law']!='T_v2'];laws=['m4','m8','m16','m32','full'];arms=list('ABCD');N=len(rows)
    mean=sum(p['values']['S2'] for p in rows)/N
    lm={l:sum(p['values']['S2'] for p in rows if p['law']==l)/(N/5) for l in laws}
    am={a:sum(p['values']['S2'] for p in rows if p['arm']==a)/(N/4) for a in arms}
    cm={(l,a):sum(p['values']['S2'] for p in rows if (p['law'],p['arm'])==(l,a))/32 for l in laws for a in arms}
    ss=dict(law=(N/5)*sum((v-mean)**2 for v in lm.values()),arm=(N/4)*sum((v-mean)**2 for v in am.values()),interaction=32*sum((v-lm[l]-am[a]+mean)**2 for (l,a),v in cm.items()),residual=sum((p['values']['S2']-cm[p['law'],p['arm']])**2 for p in rows))
    total=sum((p['values']['S2']-mean)**2 for p in rows);assert abs(sum(ss.values())-total)<1e-6
    return dict(n=N,total_ss=total,ss=ss,fractions={k:v/total for k,v in ss.items()},source_to_law=ss['arm']/ss['law'],interpretation='Balanced raw-S2 descriptive variance decomposition; no population or causal percentage claim, finite books/key priors and interactions retained.')
def A():
    verify();clock('Stage1 PilotA before');node('oracles',GEN/'unused',OUT/'ORACLES.json',120);rows=[]
    for arm in 'ABCD':
        rows+=generate('A','A',{l:32 for l in ['m4','m8','m16','m32','full','T_v2']},arm);clock('Stage1 arm '+arm+' checkpoint')
    save('PILOT_A.json',dict(cells={a:{l:{s:distribution([p for p in rows if p['arm']==a and p['law']==l],s) for s in STATS} for l in ['m4','m8','m16','m32','full','T_v2']} for a in 'ABCD'},S2_variance=variance(rows),packets=len(rows)))
    clock('Stage1 completed checkpoint')
def B():
    verify();clock('Stage2 PilotB before');arms={};brackets={s:{} for s in STATS};cells={}
    for arm in 'ABCD':
        rows=generate('B','B',dict(m8=64,m16=64,full=64,m32=32),arm)
        arms[arm]={l:powers(rows,'S2',l,'full') for l in ['m8','m16']}
        cells[arm]={l:{s:distribution([p for p in rows if p['law']==l],s) for s in STATS} for l in ['m8','m16','full','m32']}
        for s in STATS:brackets[s][arm]={h+'>'+l:powers(rows,s,h,l) for h,l in [('m8','m16'),('m16','m32'),('m8','m32')]}
        clock('Stage2 arm '+arm+' checkpoint')
    failed=[a for a,v in arms.items() if any(x['power']<.8 for x in v.values())]
    eligible=[s for s in STATS if all(v['power']>=.8 for a in brackets[s].values() for v in a.values())]
    save('PILOT_B.json',dict(pass_gate=not failed,failed_arms=failed,arms=arms,cells=cells,bracket=brackets,bracket_statistic=eligible[0] if eligible else None,reason='PASS' if not failed else 'Source sensitivity gate failed; stop references and Eye. No mechanism rejection or m range.'))
    clock('Stage2 completed checkpoint '+str(not failed))
def references():
    verify();assert read('PILOT_B.json')['pass_gate'];clock('Stage3 references before');rows=[]
    for arm in 'ABCD':
        counts=dict(m8=400,m16=400,full=400,m32=128,T_v2=128) if arm=='A' else dict(m8=128,m16=128,full=128)
        rows+=generate('reference','reference',counts,arm);clock('Stage3 arm '+arm+' checkpoint')
    save('REFERENCES.json',dict(cells={a:{l:{s:distribution([p for p in rows if p['arm']==a and p['law']==l],s) for s in STATS} for l in dict.fromkeys(p['law'] for p in rows if p['arm']==a)} for a in 'ABCD'},packets=len(rows)))
    clock('Stage3 completed checkpoint')
def eye():
    verify();assert read('PILOT_B.json')['pass_gate'];assert (OUT/'REFERENCES.json').exists();clock('Stage4 before Eye')
    s=read('PILOT_B.json')['bracket_statistic'];companions=[s] if s and s!='S2' else []
    src=GEN/'Eye_job.json';src.write_text(json.dumps({'pass':True,'companions':companions}));dst=GEN/'Eye.json';node('eye',src,dst,120)
    p=json.loads(dst.read_text());save('EYE.json',{k:v for k,v in p.items() if k!='S'});ranks={}
    for file in sorted(GEN.glob('reference_*_packets.jsonl')):
        rows=[json.loads(x) for x in file.read_text().splitlines()]
        for l in dict.fromkeys(q['law'] for q in rows):
            a=rows[0]['arm'];ranks[a+'_'+l]={}
            for s,x in p['kept'].items():
                v=[q['values'][s] for q in rows if q['law']==l];n=len(v);le=sum(t is not None and x is not None and t<=x for t in v);ge=sum(t is None or x is None or t>=x for t in v)
                lo,hi=quantile(v,.025),quantile(v,.975)
                ranks[a+'_'+l][s]=dict(n=n,le=le,ge=ge,upper_p=(1+ge)/(n+1),two_sided_p=min(1,2*(1+min(le,ge))/(n+1)),central95=[lo,hi],contains=x is not None and lo is not None and hi is not None and lo<=x<=hi)
    save('EYE_RANKS.json',dict(values=p['kept'],cells=ranks,full_rejected=ranks['A_full']['S2']['upper_p']<.05))
    clock('Stage4 completed checkpoint')
def independent(S):
    pairs=[];e=m=l=0;num=den=0
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            diffs=[t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b]
            if not diffs or diffs[0]==0:continue
            d=diffs[0];n=min(len(S[i]),len(S[j]));same=[k for k in range(1,33) if d+k<n and S[i][d+k]==S[j][d+k]]
            e+=sum(k<=7 for k in same);m+=sum(8<=k<=15 for k in same);l+=sum(k>=16 for k in same)
            if any(k>=5 for k in same):num+=len(same);den+=1
            pairs.append(dict(i=i,j=j,divergence=d,start=d+1,end=min(n,d+33),count=len(same),distances=same))
    return dict(S2=sum(p['count'] for p in pairs) if pairs else None,C1=l*7/(17*e) if e else None,C2=num/den if den else None,early=e,middle=m,late=l,reconverging=den,rows=pairs)
def validate():
    verify();clock('Stage5 validation before');rows=[]
    for f in sorted(GEN.glob('*_packets.jsonl')):rows.extend(json.loads(x) for x in f.read_text().splitlines())
    checks=[]
    for p in random.Random(202610290865).sample(rows,16):
        v=independent(p['S'])
        for s in v:
            if s=='C1' and v[s] is not None:assert abs(v[s]-p['values'][s])<1e-14
            else:assert v[s]==p['values'][s],s
        checks.append({k:p[k] for k in ['law','arm','trial','stage']})
    paired={};cohorts={}
    for p in rows:
        assert p['roundtrip_characters']==1027 and p['doubles']==0
        assert all(a!=b for s in p['S'] for a,b in zip(s,s[1:]))
        paired.setdefault((p['stage'],p['arm'],p['trial']),set()).add(p['source_hash'])
        g=cohorts.setdefault((p['stage'],p['arm'],p['law']),dict(n=0,en=0,fi=0,books={},keys=set()))
        g['n']+=1;g[p['language']]+=1;book=str(p['book']['id']);g['books'][book]=g['books'].get(book,0)+1;g['keys'].add(p['key_hash'])
    assert all(len(x)==1 for x in paired.values())
    for g in cohorts.values():assert g['en']==g['fi'] and len(g['keys'])==g['n'] and len(g['books'])==9;g['distinct_keys']=len(g.pop('keys'))
    eye_validation=None
    if (GEN/'Eye.json').exists():
        p=json.loads((GEN/'Eye.json').read_text());v=independent(p['S'])
        for s,x in p['kept'].items():assert abs(v[s]-x)<1e-14 if x is not None else v[s] is None
        assert v['rows']==p['detail'];eye_validation=dict(kept=p['kept'],rows_exact=True,extra_target_read=False)
    save('VALIDATION.json',dict(verdict='PASS',packets=len(rows),roundtrip_characters=1027*len(rows),zero_adjacent_doubles=True,independent_packets=16,independent_statistics=48,checks=checks,source_pairing=True,Eye=eye_validation))
    save('COHORT_AUDIT.json',{'/'.join(k):v for k,v in cohorts.items()})
    with (OUT/'PILOT_VALUES.tsv').open('w') as f:
        f.write('stage\tarm\tlaw\ttrial\tlanguage\tbook\tS2\tC1\tC2\n')
        for p in rows:f.write('\t'.join(str(p.get(k,'')) for k in ['stage','arm','law','trial','language'])+'\t'+str(p['book']['id'])+'\t'+'\t'.join('NA' if p['values'][s] is None else str(p['values'][s]) for s in STATS)+'\n')
    clock('Stage5 validation completed checkpoint')
def run():
    init();A();B()
    if read('PILOT_B.json')['pass_gate']:references();eye()
    else:save('STAGE_STATUS.json',dict(Stage0='FROZEN',Stage1='COMPLETE',Stage2='FAIL',Stage3='NOT_RUN',Stage4='NOT_RUN',Eye_read=False))
    validate()
    if read('PILOT_B.json')['pass_gate']:save('STAGE_STATUS.json',dict(Stage0='FROZEN',Stage1='COMPLETE',Stage2='PASS',Stage3='COMPLETE',Stage4='COMPLETE',Eye_read=True))
    save('GENERATED_MANIFEST.json',dict(files=[pin(str(p.relative_to(ROOT))) for p in sorted(GEN.rglob('*')) if p.is_file()],rule='Only own generated subtree; no private/historical answer paths'))
    clock('Research complete; delivery remains charged')
if __name__=='__main__':globals()[sys.argv[1]]()
