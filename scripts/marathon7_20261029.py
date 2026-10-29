"""Marathon 7: frozen scalar audit and synthetic fingerprint screening."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, math, pathlib, subprocess, time
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/marathon7_20261029'; GEN=OUT/'generated'
DATA=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OPEN=[24,24,24,5,9,5,20,20,20]
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
def now():return dt.datetime.now(dt.timezone.utc)
def put(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
    p=ROOT/p;return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json'); s=max((now()-dt.datetime.fromisoformat(b['start_utc'])).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    q=dict(stage=stage,utc=now().isoformat(),awake_seconds=s,remaining_seconds=10800-s)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if s>=10800:raise RuntimeError('total cap')
    return s
def env():return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(DATA),PYTHONDONTWRITEBYTECODE='1')
def stage_a():
    clock('A before scalar receipt audit')
    p=ROOT/'results/transition_flatness_eye_rank_20261029/EYE_SCALARS.json';x=json.loads(p.read_text())
    expected={'flatness':155.447,'b':110.904,'bc':92.269,'T_b':7116.509,'T_bc':6863.093,'EW_b':.088}
    audit=[]
    for k,v in expected.items():
        a=x['values'][k];b=x['independent_values'][k]
        audit.append(dict(item=k,task_display=v,stored=a,independent=b,error=abs(a-b),display_error=abs(round(a,3)-v),pass_item=abs(a-b)<=1e-9 and abs(round(a,3)-v)<=1e-9))
    old=json.loads((ROOT/'results/idea_marathon_6_20261029/EYE_FINGERPRINT.json').read_text())['observed']
    g=json.loads((ROOT/'results/idea_marathon_5_20261028/GROUPOID_TABLE.json').read_text())
    s=json.loads((ROOT/'results/passage_map_group_structure_20261029/EYE_STRUCTURE.json').read_text())
    note=(ROOT/'notes/ISOMORPH_SIGMA_DECK_MOVES_20261024.md').read_text()
    structural={'doubles':(old['doubles'],0),'passages':(old['passages'],18),'extras':(s['maps']-5,13),'max_offsets':(old['max_offsets'],4),'closures':(g['counts']['timed_closures'],69),'noncommuting':(s['commutation_failures_extra'],119),'triangle_agreements':(25 if '**25/25 distinct labels**' in note else -1,25)}
    audit += [dict(item=k,stored=a,expected=b,error=abs(a-b),pass_item=abs(a-b)<=1e-9) for k,(a,b) in structural.items()]
    passed=all(q['pass_item'] for q in audit)
    put('CARD_AUDIT.json',dict(status='PASS' if passed else 'FAIL_STOP',tolerance=1e-9,precision_rule='Task numbers are published three-decimal displays. Reproduce display by round(stored,3), and reproduce unrounded scalar via stored independent audit to1e-9. Card scores retain task displayed numbers exactly; exact stored values are separately retained.',rows=audit,source_scalar_fields=['EYE_SCALARS.values/independent_values','EYE_FINGERPRINT.observed named fields','GROUPOID_TABLE.counts.timed_closures','EYE_STRUCTURE.maps/commutation_failures_extra','ISOMORPH_SIGMA note25/25'],no_new_eye_computation=True))
    if not passed:clock('A FAIL stop checkpoint');return
    items=[dict(name=k,type='scalar',eye=v,stored_exact=x['values'][k],rule='Eye task display inside inclusive inverse-empirical-CDF central95% at n=128; endpoints ranks4 and125 (ceil(.025n),ceil(.975n)); no multiplicity claim') for k,v in expected.items()]
    items += [dict(name='doubles',type='hard',eye=0,rule='Zero adjacent doubles in every plant;any double KILL immediately')]
    for k,n in [('passages',18),('extras',13),('max_offsets',4),('closures',69),('noncommuting',119),('triangle_agreements',25)]:
        items.append(dict(name=k,type='structure',eye=n,threshold=n,rule=f'At least {n} in >=10% of plants: >=13/128 main, >=4/32 pilot. Triangle also requires zero timed failures.',main_successes=13,pilot_successes=4))
    card=dict(task='Marathon7 frozen Eye fingerprint',frozen_utc=now().isoformat(),N=83,body_lengths=[98,102,117,101,136,123,118,119,113],source='unchanged step76 totalEye(.6), nine pinned books, c1 bodies',items=items,detector='unchanged iteration58 canonical cross-body detector',counter='unchanged step64 executable/step65 bounded port, lexical representative, maximum cycle length8',noncommuting='Defined two-order comparison failures excluding pairs both exact historical A-E windows;119 endpoint, NOT all-map128.',extras='Canonical passages excluding exact five historical A-E coordinates as in existing counter; synthetic windows use the same fixed-coordinate definition.',triangle='Maximum distinct aligned source labels over any three-distinct-message zero-net-offset detected triangle, nonempty timed overlap, all agreeing; threshold25/25. Positional identity, not independent evidence.',verdict='CANDIDATE iff hard/scalar/all structure pass; PARTIAL if cheap survives but >=1 full-card item fails; KILL at cheap gate. Untestable pilot stops individual law.',scalar_precision='Task three-decimal values are scored exactly; unrounded historical independent errors <=1e-9; display matches exactly.',acceptance_not_significance=True)
    put('FINGERPRINT_CARD.json',card);(OUT/'FINGERPRINT_CARD.sha256').write_text(pin('results/marathon7_20261029/FINGERPRINT_CARD.json')['sha256']+'\n')
    clock('A frozen card PASS checkpoint')
def verify_card():assert pin('results/marathon7_20261029/FINGERPRINT_CARD.json')['sha256']==(OUT/'FINGERPRINT_CARD.sha256').read_text().strip()
def qvalue(a,p):return sorted(a)[math.ceil(len(a)*p)-1]
def interval(a):return [qvalue(a,.025),qvalue(a,.975)]
def flat(a):
    c=np.bincount(a,minlength=83);N=int(sum(c));return float((83*int(c@c)-N*N)/N) if N else None
def stats(S,H):
    masks=[[False]*len(s) for s in S]
    for h in H:
        for t in range(h['length']):masks[h['i']][h['start']+t]=True;masks[h['j']][h['other_start']+t]=True
    out={};counts=[]
    for name in ['flatness','b','bc']:
        vals=[v for i,s in enumerate(S) for t,v in enumerate(s) if name=='flatness' or t>=OPEN[i] and (name=='b' or not masks[i][t])]
        out[name]=flat(vals)
    for name in ['T_b','T_bc']:
        c=np.zeros((83,83),dtype=np.int64)
        for i,s in enumerate(S):
            for t in range(OPEN[i],len(s)-1):
                if s[t]!=s[t+1] and (name=='T_b' or not(masks[i][t] or masks[i][t+1])):c[s[t],s[t+1]]+=1
        N=int(c.sum());out[name]=float((6806*int((c*c).sum())-N*N)/N) if N else None
    E=np.bincount([v for i in [0,2,4,6,8] for v in S[i][OPEN[i]:]],minlength=83)
    W=np.bincount([v for i in [1,3,5,7] for v in S[i][OPEN[i]:]],minlength=83)
    out['EW_b']=float(spearmanr(E,W).statistic)
    out['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]))
    return out
def card_score(rows):
    items=[]
    for c in read('FINGERPRINT_CARD.json')['items']:
        a=[r[c['name']] for r in rows]; valid=all(v is not None for v in a)
        if c['type']=='scalar':
            bounds=interval(a) if valid else None;ok=valid and bounds[0]<=c['eye']<=bounds[1];items.append(dict(item=c['name'],passes=bool(ok),central95=bounds,eye=c['eye']))
        elif c['type']=='hard':items.append(dict(item=c['name'],passes=sum(a)==0,total=sum(a)))
        else:
            hits=sum(v is not None and v>=c['threshold'] for v in a);items.append(dict(item=c['name'],passes=hits>=math.ceil(.1*len(rows)),hits=hits,n=len(rows),threshold=c['threshold']))
    return dict(passes=all(x['passes'] for x in items),items=items,failed=[x['item'] for x in items if not x['passes']])
def measure(path,label,seconds=900):
    packets=[json.loads(l) for l in path.read_text().splitlines()];text=''.join('9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in p['S'])+'\n' for p in packets)
    result=subprocess.run([str(GEN/'build/fingerprint')],input=text,env=env(),text=True,capture_output=True,timeout=seconds,check=True)
    native=[json.loads(l) for l in result.stdout.splitlines()];assert len(native)==len(packets)
    rows=[]
    for p,n in zip(packets,native):
        r={k:v for k,v in p.items() if k not in ['S','H','events']};r.update(stats(p['S'],p['H']));r.update(n);rows.append(r)
        assert n['passages']==len(p['H'])
    (GEN/(label+'_statistics.json')).write_text(json.dumps(rows)+'\n');return rows
def generate(mode,jobs,seconds=900):
    spec=GEN/(mode+'_jobs.json');spec.write_text(json.dumps(jobs));dest=GEN/(mode+'_packets.jsonl')
    with (GEN/'logs'/f'{mode}.log').open('w') as f:
        subprocess.run(NODE+[str(ROOT/'scripts/marathon7_20261029.cjs'),str(spec),str(dest),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=subprocess.STDOUT,timeout=seconds,check=True)
    return dest
def balanced(base,n):
    en=[];fi=[];t=base
    while len(en)<n//2 or len(fi)<n//2:
        q=en if t%9<3 else fi
        if len(q)<n//2:q.append(t)
        t+=1
    return [v for pair in zip(en,fi) for v in pair]
def build():
    clock('B before native build');verify_card()
    r=subprocess.run(['clang++','-O3','-std=c++17','scripts/marathon7_20261029.cpp','-o',str(GEN/'build/fingerprint')],cwd=ROOT,env=env(),text=True,capture_output=True,check=True)
    (GEN/'logs/build.log').write_text(r.stdout+r.stderr);clock('B native build checkpoint')
def freeze_b():
    verify_card();clock('B before controls freeze')
    c=json.loads((ROOT/'results/mixing_dial_confirmation_20261029/CONFIRM.json').read_text())
    so=json.loads((ROOT/'results/mixing_dial_confirmation_20261029/SECOND_ORDER.json').read_text())
    flatrows=[q for q in c['rows'] if q['m'] in [4,8,16,'full']]
    bounds=[q['central90'] for q in flatrows];lo=min(q[0] for q in bounds);hi=max(q[1] for q in bounds);spread=max(q[1]-q[0] for q in bounds)
    trows=[q for q in so['rows'] if q['feature']=='transition']
    p=dict(frozen_utc=now().isoformat(),card_sha256=pin('results/marathon7_20261029/FINGERPRINT_CARD.json')['sha256'],stage_cap_seconds=7200,controls=dict(n=128,trials=balanced(32000000,128),cells=['m8','full','shuffled'],compatibility_fields=['flatness','T_bc'],rule='Both m8 and full must place published flatness_all and T_bc inside their inclusive central95%; shuffled full outputs must fail passages/extras/max_offsets/closures/noncommuting/triangle structure items. Any mismatch stops Stage B before candidates. Other card items reported without changing the control gate.',shuffled='Same full packets, independently shuffle every body, same counts/lengths; structure-free negative control'),pilot=dict(n=32,trials=balanced(32100000,32),rule='At least one of six scalar card items separates from either control via two-sided asymptotic tied/continuity MW p<.05/12, OR every structure threshold attained in >=4/32; exact32roundtrips required. Else UNTESTABLE, no main.',multiplicity='12 candidate/control scalar contrasts per encoder,Bonferroni12;pilot only, no Eye significance'),cheap=dict(n=32,trials=balanced(32200000,32),rule='Any adjacent double immediately KILL; median flatness or T_bc outside pooled m4..full published90% envelope expanded by the maximum per-cell90%width KILL. No resampling or encoder repairs.',flatness_envelope=[lo,hi],flatness_spread=spread,flatness_accept_median=[lo-spread,hi+spread],T_bc_reference='step77 RANKS T_bc per-cell central90; freeze after scalar schema lookup'),main=dict(n=128,trials=balanced(32300000,128),rule='Full card CANDIDATE iff all items pass;otherwise PARTIAL; any double KILL. Counter caps remain unknown, not passing or exact lower counts.'),pins=[pin('scripts/mixing_dial_confirmation_20261029.cjs'),pin('results/mixing_dial_confirmation_20261029/SAMPLER.diff'),pin('scripts/isomorph_selection_matched_20261028.cjs'),pin('scripts/repetition_counter_20261029.cpp')],no_fitting=True)
    ranks=json.loads((ROOT/'results/transition_flatness_eye_rank_20261029/RANKS.json').read_text())
    # Schema is inspected only for this already-published scalar distribution.
    rr=ranks['rows'];tt=[q['central90'] for q in rr if q['feature']=='T_bc']
    tl=min(v[0] for v in tt);th=max(v[1] for v in tt);ts=max(v[1]-v[0] for v in tt)
    p['cheap'].update(T_bc_envelope=[tl,th],T_bc_spread=ts,T_bc_accept_median=[tl-ts,th+ts])
    put('B_PROTOCOL.json',p);(OUT/'B_PROTOCOL.sha256').write_text(pin('results/marathon7_20261029/B_PROTOCOL.json')['sha256']+'\n');clock('B controls freeze checkpoint')
def controls():
    verify_card();start=clock('B before128plant controls');p=read('B_PROTOCOL.json');jobs=[dict(id=k,trial=t) for t in p['controls']['trials'] for k in p['controls']['cells']]
    dest=GEN/'controls_packets.jsonl'
    if dest.exists():assert sum(1 for _ in dest.open())==len(jobs)
    else:dest=generate('controls',jobs,600)
    rows=measure(dest,'controls',600);result=[]
    for k in p['controls']['cells']:
        group=[q for q in rows if q['id']==k];score=card_score(group);native=all(q['counter_status']=='ok' for q in group)
        if k!='shuffled':passed=all(q['passes'] for q in score['items'] if q['item'] in p['controls']['compatibility_fields']) and all(q['roundtrip'] for q in group)
        else:passed=all(not q['passes'] for q in score['items'] if q['item'] in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements'])
        result.append(dict(id=k,n=len(group),control_pass=passed,native_complete=sum(q['counter_status']=='ok' for q in group),roundtrips=sum(q['roundtrip'] is True for q in group),card=score))
    passed=all(q['control_pass'] for q in result)
    put('CONTROLS.json',dict(status='PASS' if passed else 'FAIL_STOP_B',rows=result,seconds=clock('B control checkpoint')-start,candidate_build_authorized=passed));print(json.dumps(result,indent=2))
if __name__=='__main__':globals()[sys.argv[1]]()
