"""Four frozen stages; synthetic generation uses unchanged step-79 worker."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import math
import pathlib
import re
import subprocess
import time
import numpy as np
from scipy.stats import binom
import marathon7_20261029 as old
from t01_tracker_certify_20261029 import certificate
from tracker_cyclic_statistic_20261029 import statistic, violation

ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=ROOT/'results/tracker_cyclic_embedding_20261029'
GEN=OUT/'generated'
CARD=json.loads((ROOT/'results/marathon7_20261029/FINGERPRINT_CARD.json').read_text())
STRUCT=[c['name'] for c in CARD['items'] if c['type']=='structure']
THRESH={c['name']:c['threshold'] for c in CARD['items'] if c['type']=='structure'}
LAWS=['T_v2','T_v4','m8']

def now(): return dt.datetime.now(dt.timezone.utc)
def put(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(name): return json.loads((OUT/name).read_text())
def sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def pin(path):
    p=ROOT/path
    return dict(path=path,sha256=sha(p),bytes=p.stat().st_size)
def clock(stage):
    b=read('CLOCK_BASE.json')
    u=(now()-dt.datetime.fromisoformat(b['start_utc'])).total_seconds()
    m=b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9
    q=dict(stage=stage,utc=now().isoformat(),utc_seconds=u,
           monotonic_seconds=m,charged_seconds=max(u,m),remaining_seconds=10800-max(u,m))
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if max(u,m)>=10800: raise RuntimeError('three-hour cap reached')
    return q['charged_seconds']
def env():
    return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),
                NOITA_DATA_ROOT=str(DATA),PYTHONDONTWRITEBYTECODE='1')
def frozen():
    p=read('PROTOCOL.json')
    assert sha(OUT/'PROTOCOL.json')==(OUT/'PROTOCOL.sha256').read_text().strip()
    for q in p['pins']: assert pin(q['path'])==q, q['path']
    return p

def stage1():
    clock('before Stage1 freeze; no new plants or Eye input access')
    # Follow only explicit source-module dependencies, never traverse inputs.
    paths={'scripts/tracker_cyclic_statistic_20261029.py',
           'scripts/tracker_cyclic_embedding_20261029.py','scripts/tracker_cyclic_eye_20261029.cjs',
           'scripts/t01_tracker_certify_20261029.py','scripts/t01_tracker_followup_20261029.py',
           'scripts/marathon7_20261029.py','scripts/t01_tracker_feature_20261029.py',
           'scripts/marathon7_20261029.cpp','scripts/repetition_counter_20261029.cpp',
           'scripts/redteam_detector_20261029.hpp','results/marathon7_20261029/FINGERPRINT_CARD.json',
           'AGENTS.md'}
    pending=['scripts/t01_tracker_followup_20261029.cjs']
    while pending:
        p=pending.pop()
        if p in paths: continue
        paths.add(p)
        for x in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)", (ROOT/p).read_text()):
            q=str(pathlib.Path(p).parent/x)
            if q not in paths: pending.append(q)
    audit=json.loads((ROOT/'results/marathon7_20261029/SOURCE_AUDIT.json').read_text())
    for q in audit['source_books']:
        p=DATA/q['path']; assert p.stat().st_size==q['bytes'] and sha(p)==q['sha256']
    p=dict(task='Tracker cyclic-embedding test',frozen_utc=now().isoformat(),
      launch_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      owned_paths=['scripts/tracker_cyclic*','notes/TRACKER_CYCLIC_EMBEDDING_TEST_20261029.md',
                   'results/tracker_cyclic_embedding_20261029/','notes/IDEAS.md',
                   'data/research-map.json','research-map.html'],
      pins=[pin(q) for q in sorted(paths)],source_books=audit['source_books'],
      input_allowlist='Pinned public source books and explicit imported public source/protocol files; no scratch/truth access. Target path forbidden until Stage4 gate.',
      primary_V='Canonical iteration58 passage maps, first8aligned positions removed. For each unordered tail-map pair f,g: if they share a nonidentity arrow, add the number of common-domain disagreements; also add the number of starts with both compositions defined and unequal. Sum unnormalized.',
      secondary=None,
      interpretation='Necessary-condition obstruction proxy; overlapping witnesses, not a minimum deletion count. V=0 is necessary but insufficient for powers of one83cycle. Tail synchronization is conditional; the statistic is not a universal tracker invariant.',
      oracle_rule='All three hand-built expected scores0,2,165 must match; wrapper trim check, relabelling invariance and256independent random-map checks must pass, else stop entire task.',
      sampler='Unchanged step76 totalEye(trial,.6), step79 tracker/2voices/4voices and m8/full encoder/key priors. No source replacement, resampling or tuning.',
      pilot=dict(n=64,base=35000000,laws=['T_v2','T_v4','m8','full'],balance='32EN/32FI per arm; identical source hashes per trial',
        power='Step79 Stage5 exact pooled empirical plug-in: independent target packet versus400iid reference draws, inclusive two-sided add-one rank, Bonferroni3; integrate binomial reference-count variation exactly. Both directions per tracker versus each deck arm separately. Conservative direction power is min over m8/full. Gate passes if either direction for either tracker has conservative power>=.80. Report all comparisons; no population guarantee; no two-sample significance substitute.'),
      confirmation=dict(n=400,base=35100000,laws=LAWS,balance='200EN/200FI per arm; identical source hashes per trial; disjoint from pilot',
        scalar_rule='Unchanged marathon7 card; empirical inverse-CDF central95%, ranks10 and390 inclusive at400. Each published Eye display must lie inside its interval.',
        structure_rule='All six >=40/400 threshold hits; triangle also requires zero timed failures. Report per-item counts, central95% and joint all-six counts. Hard rule zero adjacent doubles across all plants.',
        closure_rule='Unchanged exact length8 lexical counter,3s/packet. Preserve null exact count/status on cap. Existing step79 certificate may establish >=69 only; independently replay all distinct witnesses. Remaining uncertainty propagated as hit/joint bounds. Interval from exact values unknown if any cap; order-statistic bounds with certified lower bounds and unbounded upper limits reported.'),
      eye=dict(gate='Pilot PASS and all confirmation packets scored, regardless of full-card verdict. Otherwise NOT_COMPUTED; Stage3 still runs.',
        input='data/derived/messages.json',adapter='scripts/tracker_cyclic_eye_20261029.cjs',
        path_choice='Frozen iteration58 detector rerun, not MAPS.json, because ordered tail occurrences are needed. Read raw once; drop c0; compute V once and seal immediately; no raw hash.',
        test='Rank single V against400per T_v2/T_v4/m8, inclusive two-sided add-one; Bonferroni3; reject tracker iff corrected p<.05; m8 descriptive.',
        corrected_floor=6/401,prior_exposure='All-nine facts/PMG powers and F3 already known; no fresh target holdout claim.'),
      resources='One controller and one single-threaded Node/native child; pools1, <=6 total processes/threads; all helpers awaited; repository-local temp/cache/bulk.',
      time_cap_seconds=10800,stage_time_reserve='Stop before remaining<=600; closeout within total cap; no second research task.')
    assert not (OUT/'PROTOCOL.json').exists()
    put('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(sha(OUT/'PROTOCOL.json')+'\n')
    # Hand arithmetic: shifts commute and equal shifts sharing an arrow agree.
    pure=[{x:(x+k)%83 for x in range(83)} for k in [0,1,2,82]]
    conflict=[{0:1,1:2},{0:1,1:3}]  # 1 disagreement + 1 commutator failure.
    noncyclic=[{x:(x+1)%83 for x in range(83)},{x:2*x%83 for x in range(83)}]
    # Noncyclic:82 disagreements after the common1->2 arrow;83 commutators.
    oracles=[dict(name=n,expected=e,observed=violation(m)) for n,e,m in
             [('pure_power_family',0,pure),('planted_conflict',2,conflict),('noncyclic_pair',165,noncyclic)]]
    def independent(maps):
        v=0
        for i in range(len(maps)):
            for j in range(i+1,len(maps)):
                f,g=maps[i],maps[j]
                trigger=False;bad=0
                for x in range(83):
                    if x in f and x in g:
                        trigger |= f[x]==g[x] and f[x]!=x
                        bad += f[x]!=g[x]
                        if f[x] in g and g[x] in f: v+=g[f[x]]!=f[g[x]]
                if trigger: v+=bad
        return int(v)
    rng=np.random.default_rng(202610293501)
    for _ in range(256):
        maps=[]
        for __ in range(int(rng.integers(1,9))):
            L=int(rng.integers(1,84));a=rng.permutation(83)[:L];b=rng.permutation(83)[:L]
            maps.append(dict(zip(map(int,a),map(int,b))))
        assert violation(maps)==independent(maps)
        label=lambda x:(17*x+9)%83
        assert violation(maps)==violation([{label(x):label(y) for x,y in f.items()} for f in maps])
    S=[];H=[]
    for f in conflict:
        i=len(S);S += [[80]*8+list(f),[81]*8+list(f.values())]
        H.append(dict(i=i,j=i+1,start=0,other_start=0,length=8+len(f)))
    wrapper=statistic(H,S);assert wrapper==2
    assert all(q['expected']==q['observed'] for q in oracles)
    put('ORACLES.json',dict(status='PASS',oracles=oracles,tail_trim_expected=2,tail_trim_observed=wrapper,
         independent_random_map_checks=256,relabel_invariance_checks=256,plants_generated=0,Eye_accesses=0))
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/marathon7_20261029.cpp'),'-o',str(GEN/'build/fingerprint')],cwd=ROOT,env=env(),check=True)
    clock('Stage1 protocol/oracles/build PASS checkpoint')

def generate(label,ids,n,base):
    frozen();clock('before '+label+' generation')
    assert read('ORACLES.json')['status']=='PASS'
    jobs=[dict(id=id,trial=t) for t in old.balanced(base,n) for id in ids]
    spec=GEN/(label+'_jobs.json');dest=GEN/(label+'_packets.jsonl')
    spec.write_text(json.dumps(jobs)+'\n')
    seconds=min(3000,10800-clock(label+' generator launch')-900);assert seconds>30
    with (GEN/'logs'/(label+'.log')).open('w') as f:
        subprocess.run(old.NODE+[str(ROOT/'scripts/t01_tracker_followup_20261029.cjs'),str(spec),str(dest),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=subprocess.STDOUT,timeout=seconds,check=True)
    packets=[json.loads(l) for l in dest.read_text().splitlines()]
    assert len(packets)==len(jobs)
    for t in old.balanced(base,n):
        assert len({r['source_sha'] for r in packets if r['trial']==t})==1
    clock(label+' generation checkpoint')
    return packets

def distribution(a):
    return dict(n=len(a),min=min(a),central95=old.interval(a),median=float(np.median(a)),max=max(a),
                zeros=a.count(0),mean=float(np.mean(a)))
def plugin_power(target,ref,n=400):
    # Corrected p=6*(1+min(le,ge))/(n+1) < .05, hence k<=2 at n400.
    allowed=[k for k in range(n+1) if 6*(1+k)/(n+1)<.05]
    k=max(allowed) if allowed else -1
    return float(np.mean([binom.cdf(k,n,sum(y<=v for y in ref)/len(ref))+
                          binom.cdf(k,n,sum(y>=v for y in ref)/len(ref)) for v in target]))
def stage2():
    clock('before Stage2 synthetic power pilot')
    packets=generate('pilot',['T_v2','T_v4','m8','full'],64,35000000)
    rows=[dict(id=p['id'],trial=p['trial'],language=p['language'],source_sha=p['source_sha'],V=statistic(p['H'],p['S'])) for p in packets]
    put('PILOT_VALUES.json',rows)
    groups={id:[r['V'] for r in rows if r['id']==id] for id in ['T_v2','T_v4','m8','full']}
    tests=[]
    for id in ['T_v2','T_v4']:
        pair=[]
        for deck in ['m8','full']:
            pair.append(dict(deck=deck,tracker_against_deck=plugin_power(groups[id],groups[deck]),
                             deck_against_tracker=plugin_power(groups[deck],groups[id])))
        f=min(t['tracker_against_deck'] for t in pair);r=min(t['deck_against_tracker'] for t in pair)
        tests.append(dict(tracker=id,comparisons=pair,conservative_forward=f,conservative_reverse=r,passes=max(f,r)>=.8))
    put('PILOT_POWER.json',dict(status='PASS' if any(r['passes'] for r in tests) else 'FAIL_STOP_STAGE4',
        n=64,planned_reference_n=400,rank_correction=3,reject_reference_count_max=2,tests=tests,
        distributions={id:distribution(a) for id,a in groups.items()},
        interpretation='Empirical plug-in power only, independent reference-count variation integrated exactly. Conservative minimum across both deck priors in each direction; either qualifying direction opens Stage4.'))
    clock('Stage2 power checkpoint')

def hits(r,k):
    if k=='closures' and r[k] is None:
        return True if r.get('closure_certificate_lower_bound',0)>=THRESH[k] else None
    return r[k]>=THRESH[k] and (k!='triangle_agreements' or r['triangle_failures']==0)
def joint(r):
    h=[hits(r,k) for k in STRUCT]
    return False if False in h else None if None in h else True
def count_interval(rows,k):
    if all(r[k] is not None for r in rows): return dict(central95=old.interval([r[k] for r in rows]))
    lower=[r[k] if r[k] is not None else r.get('closure_certificate_lower_bound',0) for r in rows]
    upper=[r[k] if r[k] is not None else math.inf for r in rows]
    lo=old.interval(lower);hi=old.interval(upper)
    return dict(central95=None,central95_endpoint_bounds=[[lo[i],hi[i] if math.isfinite(hi[i]) else None] for i in range(2)],
                null_upper_bound_means='unbounded',exact_count_caps=sum(r[k] is None for r in rows))
def summarize(rows):
    items=[]
    for c in CARD['items']:
        k=c['name'];a=[r[k] for r in rows]
        if c['type']=='scalar':
            interval=old.interval(a)
            items.append(dict(item=k,eye=c['eye'],central95=interval,rank_le=sum(x<=c['eye'] for x in a),rank_ge=sum(x>=c['eye'] for x in a),passes=interval[0]<=c['eye']<=interval[1]))
        elif c['type']=='hard':items.append(dict(item=k,total=sum(a),packets_with_doubles=sum(x>0 for x in a),passes=sum(a)==0))
        else:
            h=[hits(r,k) for r in rows];nt=h.count(True);nu=h.count(None)
            items.append(dict(item=k,threshold=THRESH[k],hits=nt,unknown=nu,hit_bounds=[nt,nt+nu],
                              passes=nt>=40,possible_pass=nt+nu>=40,**count_interval(rows,k)))
    j=[joint(r) for r in rows];failed=[r['item'] for r in items if not r['passes']]
    return dict(n=len(rows),passes=not failed,failed=failed,items=items,joint_hits=j.count(True),joint_unknown=j.count(None),
                V=distribution([r['V'] for r in rows]),languages={l:sum(r['language']==l for r in rows) for l in ['en','fi']},
                roundtrips=sum(r['roundtrip'] for r in rows),counter_caps=sum(r['counter_status']!='ok' for r in rows))
def stage3():
    clock('before Stage3 n400 synthetic confirmation')
    packets=generate('confirmation',LAWS,400,35100000)
    rows=[];certs=[]
    # Batches checkpoint and bound the native counter stage; same3s per packet.
    for offset in range(0,len(packets),64):
        clock('Stage3 before native batch '+str(offset))
        batch=packets[offset:offset+64]
        data=''.join('9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in p['S'])+'\n' for p in batch)
        run=subprocess.run([str(GEN/'build/fingerprint')],input=data,text=True,capture_output=True,env=env(),check=True,timeout=300)
        native=[json.loads(l) for l in run.stdout.splitlines()];assert len(native)==len(batch)
        for p,c in zip(batch,native):
            assert c['passages']==len(p['H'])
            r={k:v for k,v in p.items() if k not in ['S','H']}
            r.update(old.stats(p['S'],p['H']));r.update(c);r['V']=statistic(p['H'],p['S'])
            if r['closures'] is None:
                cert=certificate(p['H'],p['S']);cert.update(id=p['id'],trial=p['trial']);certs.append(cert)
                if cert['status']=='CERTIFIED':r['closure_certificate_lower_bound']=cert['certified_lower_bound']
            rows.append(r)
        (GEN/'confirmation_rows_checkpoint.json').write_text(json.dumps(rows)+'\n')
        clock('Stage3 native batch checkpoint '+str(offset+len(batch)))
    put('CLOSURE_CERTIFICATES.json',dict(rule='Only lower bounds; original exact count remains null',rows=certs))
    put('CONFIRMATION_VALUES.json',rows)
    put('CONFIRMATION.json',dict(status='COMPLETE',cohorts={id:summarize([r for r in rows if r['id']==id]) for id in LAWS},
        source_pairing_verified=True,structure_frequency_rule='>=40/400 for each item',central95_order_statistics=[10,390]))
    clock('Stage3 n400 card checkpoint')

def stage4():
    frozen();clock('before Stage4 conditional single Eye statistic')
    if read('PILOT_POWER.json')['status']!='PASS':
        put('EYE_RESULT.json',dict(status='NOT_COMPUTED',reason='too weak at eye length',Eye_reads=0))
        clock('Stage4 skipped checkpoint');return
    assert read('CONFIRMATION.json')['status']=='COMPLETE'
    dest=GEN/'eye_packet.json'
    subprocess.run(old.NODE+[str(ROOT/'scripts/tracker_cyclic_eye_20261029.cjs'),str(dest)],cwd=ROOT,env=env(),check=True,timeout=60)
    packet=json.loads(dest.read_text());v=statistic(packet['H'],packet['S'])
    # Seal before reading confirmation values/ranks; never evaluate V again.
    assert not (OUT/'EYE_SEALED.json').exists()
    put('EYE_SEALED.json',dict(utc=now().isoformat(),V=v,Eye_reads=1,statistic_evaluations=1,
          code_sha256=sha(ROOT/'scripts/tracker_cyclic_statistic_20261029.py'),raw_Eye_hashes=0))
    rows=read('CONFIRMATION_VALUES.json');tests=[]
    for id in LAWS:
        a=[r['V'] for r in rows if r['id']==id];le=sum(x<=v for x in a);ge=sum(x>=v for x in a)
        pv=min(1,6*(1+min(le,ge))/401)
        tests.append(dict(law=id,n=400,V=v,le=le,ge=ge,raw_p=min(1,2*(1+min(le,ge))/401),corrected_p=pv,
                          verdict='REJECTED' if pv<.05 else 'COMPATIBLE',descriptive_only=id=='m8'))
    put('EYE_RESULT.json',dict(status='COMPLETE',V=v,tests=tests,corrected_floor=6/401,Eye_reads=1,statistic_evaluations=1))
    clock('Stage4 sealed/ranked checkpoint')

if __name__=='__main__': globals()[sys.argv[1]]()
