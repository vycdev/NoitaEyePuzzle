"""Frozen map-continuity pilot; no target imports or fitting."""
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
OUT=ROOT/'results/map_continuity_20261029'
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T09:38:02+00:00')
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
def now():return dt.datetime.now(dt.timezone.utc)
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(name):
    p=ROOT/name
    return dict(path=name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json');s=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=s,remaining_seconds=10800-s)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if s>=10800:raise RuntimeError('three hour cap')
    return s
def dependencies():
    todo=['scripts/map_continuity_20261029.cjs'];seen=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n)
        for d in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",(ROOT/n).read_text()):
            p=str((Path(n).parent/d))
            if p.endswith(('.cjs','.js')):todo.append(p)
    return [pin(n) for n in sorted(seen)]+[pin('scripts/map_continuity_20261029.py')]
def init():
    OUT.mkdir(exist_ok=False)
    for n in ['tmp','cache','logs']:(GEN/n).mkdir(parents=True,exist_ok=True)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='max UTC elapsed and same Python monotonic elapsed with initial charge; owner-declared never-sleep Mac'))
    clock('Stage0 before')
    old=json.loads((ROOT/'results/mixing_dial_confirmation_20261029/PROTOCOL.json').read_text())
    books=old['source_books']
    for b in books:assert pin(b['path'])=={k:b[k] for k in ['path','bytes','sha256']}
    protocol=dict(task='step83 lane1 map continuity across a break',frozen_utc=now().isoformat(),start_utc=START.isoformat(),total_cap_seconds=10800,delivery_reserve_seconds=600,stage_caps_seconds={'A':1800,'B':2400,'reference':4200,'Eye':120,'validation':600},
      source=dict(default='Exact frozen step76 totalEye(trial,.6), including four forced copies at lags30/35; nine pinned books only;12% substitution continuation and common opening tree unchanged.',confirmation_arms=['default','no_copies'],no_copies='Exact step77 cheap no-copy arm: P.source(trial,0), no inserted motifs, all other background/opening/substitution draws unchanged.',books=books),
      laws=dict(m8='step82 independent deckCodec with unchanged K.makeKey(8,A,key_trial)',m16='Same step82 deckCodec and same K.makeKey; only m changes 8 to16',full='step82 independent deckCodec; unchanged separate full-XGAK prior and emit-after-update convention',T_v2='step82 independent trackerCodec and unchanged T01 key; descriptive only'),
      detector='Unchanged iteration58 D.detect(S).canonical, i<j; c1 bodies, zero based half-open, maximal bijective windows L>=24,strength>=3,literal_equalities<=L/4; detected passages only, no plaintext access.',
      segment_pair_rule=dict(G=8,rule='Every ordered before/after canonical passage pair on the SAME ordered message pair, disjoint and ordered on BOTH messages; each gap in0..8; absolute offset difference<=1; at least one shared source label. Count each distinct pair once, every shared input label once within pair. No nearest-only selection, no plaintext alignment or outcome filter.'),
      candidates=dict(S1='Pooled agreeing arrows / pooled shared input labels across all qualifying segment pairs. null when denominator0.',S2='For every unordered message pair with a nonempty exact ciphertext common prefix and a subsequent first mismatch d, count equal outputs at matching positions d+1 through min(d+32,last shared position), pooled across pairs. Skip mismatch d itself; include every equality whether isolated or in a run. Prefix-only pairs with no mismatch or empty prefix supply no evidence. null if no eligible prefix-sharing pair. Identity-map companion, not evidence of a detected nonidentity relation.'),
      missing='Keep null in raw record, effective value0 for nonnegative reference quantiles; a missing test packet NEVER rejects. All64 packets remain in every power denominator, including no qualifying segment pairs. Qualification gate separately uses S1 segment pairs even if S2 wins.',
      pilot_A=dict(n_per_law=64,arm='default',base=43000000,selection='Highest m8 power, ties S1 before S2. Upper95 point is lower inverse empirical CDF full rankceil(.95*64)=61; strict > threshold, no tie randomization. Pass iff best m8 power>=.8 AND >=32/64 m8 packets have a qualifying segment pair.'),
      pilot_B=dict(n_per_law_per_arm=64,bases={'default':43100000,'no_copies':43200000},selection='Chosen statistic only; independent full95 threshold in each arm; pass iff m8 power>=.8 in BOTH arms; otherwise too weak at eye length.',tracker_n=64,tracker_base=43300000),
      references=dict(n_per_law=400,base=43400000,language='200EN/200FI per law, default arm',tracker_n=128,tracker_base=43500000),
      allocation='Source paired across laws, fresh trial=key_trial; balance32EN32FI for pilots by interleaving trial%9<3 and >=3, using increasing trial IDs from fixed bases. No replacement/reseeding/source or key tuning. All namespaces disjoint and above all imported prior run namespaces.',
      primary='Exactly ONE selected Eye packet statistic, high values against full only. Inclusive upper add-one p=(1+#full effective>=Eye)/(401), reject if p<.05. Missing Eye implies p1/no evidence. No selected result from PilotA is applied to Eyes without fresh PilotB pass.',
      secondary='m8/m16/T_v2 inclusive lower/upper ranks and two-sided min(1,2*min(tails plus1)/(n+1)) descriptive only; m8/m16 nominal disfavour if descriptive two-sided p<.05, no independent rejection claim.',
      Eye=dict(authorized_only_after_B=True,input='data/derived/messages.json',access='One read of9c1 bodies; compute chosen statistic only plus requested BC/E1W1 descriptive components; no cipher/key/plaintext fit.',BC='Exact detector B W4c1[33:66)->E5c1[32:65),C W4c1[67:100)->E5c1[65:98); arrow agreement on shared W4 labels.',E1W1='S2 identity-return count for pair(0,1), same32positions after first divergence; also present its prefix/divergence/window coordinates.',prior_exposure='All9Eyes and A-E/public masks exposed historically; B/C disagreement0of9 already published; this is new prior-conditional calibrated sampling, not fresh target holdout.'),
      oracles=['hand supplied two-segment exact relation S1=1','256 random83-permutation relation draws, mean agreement at1/83','one-letter shift offset difference1 admitted; difference2 rejected','gap9 rejected; zero denominator null','identity return count known3'],
      validation=dict(n=16,seed=202610290835,rule='Uniform random sample without replacement from all completed synthetic packets; independent Python reconstruction of passage maps FROM ciphertext and pair conditions; recompute both frozen pilot candidates, even if main selected only one; no new Eye validation statistic.'),
      overlap=dict(previous='notes/ISOMORPH_SIGMA_DECK_MOVES_20261024.md and scripts/isomorph_sigma_deck_moves_20261024.py network/F3 well-definedness; B/C same pair shared labels disagree9of9; equality not required because histories differ.',other='notes/IDEAS.md October23 divergence row:57600 pair/model trials, sparse/shared-class one-edit output returns vs general random deck. data/research-map.json general-deck and catalogue calibration nodes retain these conditional bounds.',difference='No repeat of Eye arrow check or fixed one-edit mask. New rule automatically enumerates ciphertext-detected nearby segment pairs, calibrates packet missingness and power at eye length under frozen m8/m16/full priors and confirms source sensitivity before a single selected Eye rank.'),
      owned=['scripts/map_continuity_20261029*','results/map_continuity_20261029/','notes/MAP_CONTINUITY_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],processes='One controller plus at most one single-thread Node child; all UV/V8/numerical pools1; children awaited; no agents',code=dependencies(),preserved=[pin('AGENTS.md'),pin('results/card_redteam_20261029/REPRODUCE.md'),pin('results/mixing_dial_confirmation_20261029/SAMPLER.diff')])
    save('PROTOCOL.json',protocol);(OUT/'PROTOCOL.sha256').write_text(pin('results/map_continuity_20261029/PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 protocol frozen checkpoint')
def verify():
    p=read('PROTOCOL.json');assert pin('results/map_continuity_20261029/PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for b in p['code']+p['preserved']+p['source']['books']:assert pin(b['path'])=={k:b[k] for k in ['path','bytes','sha256']},b['path']
def env():return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
def node(mode,src,dst,cap):
    left=10800-clock(mode+' before child')-600
    timeout=min(cap,left);assert timeout>0
    with (GEN/'logs'/(dst.stem+'.log')).open('w') as f:
        subprocess.run(NODE+[str(ROOT/'scripts/map_continuity_20261029.cjs'),mode,str(src),str(dst),str(time.time()+timeout)],cwd=ROOT,env=env(),stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)
def balanced(base,n):
    a=[];b=[];t=base
    while len(a)<n//2 or len(b)<n//2:
        group=a if t%9<3 else b
        if len(group)<n//2:group.append(t)
        t+=1
    return [v for pair in zip(a,b) for v in pair]
def generate(label,base,n,arm,laws,cap):
    jobs=[dict(law=law,trial=t,key_trial=t,arm=arm) for t in balanced(base,n) for law in laws]
    source=GEN/(label+'_jobs.json');source.write_text(json.dumps(jobs))
    dest=GEN/(label+'_packets.jsonl');node('batch',source,dest,cap)
    return [json.loads(x) for x in dest.read_text().splitlines()]
def effective(p,stat):return p['values'][stat] if p['values'][stat] is not None else 0
def distribution(rows,stat):
    a=sorted(effective(p,stat) for p in rows)
    return dict(n=len(a),missing=sum(p['values'][stat] is None for p in rows),quantiles={str(q):a[math.ceil(q*len(a))-1] for q in [.05,.5,.95]},qualifying=sum(bool(p['values']['pairs']) for p in rows),qualifying_rate=sum(bool(p['values']['pairs']) for p in rows)/len(rows))
def power(rows,stat):
    groups={law:[p for p in rows if p['law']==law] for law in ['m8','m16','full']}
    out={law:distribution(g,stat) for law,g in groups.items()};threshold=out['full']['quantiles']['0.95']
    for law in ['m8','m16']:
        hits=sum(p['values'][stat] is not None and effective(p,stat)>threshold for p in groups[law]);out[law].update(hits=hits,power=hits/len(groups[law]))
    return dict(stat=stat,full_upper95=threshold,laws=out)
def A():
    verify();clock('Stage1 PilotA before');node('oracles',GEN/'unused',OUT/'ORACLES.json',60)
    rows=generate('A',43000000,64,'default',['m8','m16','full'],1800)
    metrics={s:power(rows,s) for s in ['S1','S2']};chosen=max(metrics,key=lambda s:metrics[s]['laws']['m8']['power'])
    qualified=metrics['S1']['laws']['m8']['qualifying'];passed=metrics[chosen]['laws']['m8']['power']>=.8 and qualified>=32
    save('PILOT_A.json',dict(pass_gate=passed,selected=chosen,candidates=metrics,packets=len(rows),roundtrip_characters=sum(p['roundtrip_characters'] for p in rows),doubles=0,reason='PASS' if passed else 'Too weak at eye length: best m8 power below80% or qualifying packets below half. Stop before PilotB/references/Eye.'))
    clock('Stage1 PilotA checkpoint '+str(passed))
def B():
    verify();assert read('PILOT_A.json')['pass_gate'];clock('Stage2 PilotB before');stat=read('PILOT_A.json')['selected'];metrics={}
    for arm,base in [('default',43100000),('no_copies',43200000)]:
        rows=generate('B_'+arm,base,64,arm,['m8','m16','full'],1200);metrics[arm]=power(rows,stat);clock('Stage2 '+arm+' checkpoint')
    tracker=generate('B_tracker',43300000,64,'default',['T_v2'],600)
    passed=all(v['laws']['m8']['power']>=.8 for v in metrics.values())
    save('PILOT_B.json',dict(pass_gate=passed,selected=stat,arms=metrics,T_v2=distribution(tracker,stat),reason='PASS' if passed else 'too weak at eye length'))
    clock('Stage2 PilotB checkpoint '+str(passed))
def references():
    verify();assert read('PILOT_B.json')['pass_gate'];clock('Stage3 before');stat=read('PILOT_A.json')['selected']
    rows=generate('references',43400000,400,'default',['m8','m16','full'],3600);tracker=generate('reference_tracker',43500000,128,'default',['T_v2'],600)
    save('REFERENCES.json',dict(selected=stat,laws={law:distribution([p for p in rows+tracker if p['law']==law],stat) for law in ['m8','m16','full','T_v2']},roundtrip_packets=len(rows+tracker),roundtrip_characters=sum(p['roundtrip_characters'] for p in rows+tracker),doubles=0));clock('Stage3 checkpoint')
def eye():
    verify();assert read('PILOT_B.json')['pass_gate'];assert (OUT/'REFERENCES.json').exists();clock('Stage4 before');stat=read('PILOT_A.json')['selected']
    src=GEN/'Eye_job.json';src.write_text(json.dumps(dict(pass_=True,**{'pass':True},stat=stat)))
    node('eye',src,OUT/'EYE.json',120);x=read('EYE.json')['value'];ranks={}
    for label in ['references','reference_tracker']:
        rows=[json.loads(v) for v in (GEN/(label+'_packets.jsonl')).read_text().splitlines()]
        for law in dict.fromkeys(p['law'] for p in rows):
            values=[effective(p,stat) for p in rows if p['law']==law];n=len(values);le=sum(v<=x for v in values) if x is not None else n;ge=sum(v>=x for v in values) if x is not None else n
            ranks[law]=dict(n=n,le=le,ge=ge,upper_p=(1+ge)/(1+n),two_sided_p=min(1,2*(1+min(le,ge))/(n+1)))
    save('EYE_RANKS.json',dict(value=x,ranks=ranks,full_rejected=ranks['full']['upper_p']<.05,secondary='m8/m16/T_v2 descriptive only'));clock('Stage4 checkpoint')
def independent(p):
    S=p['S'];H=p['H'];pairs=[];num=den=0
    maps=[]
    for h in H:
        a={};b={}
        for u,v in zip(S[h['i']][h['start']:h['end']],S[h['j']][h['other_start']:h['other_end']]):
            assert u not in a or a[u]==v;assert v not in b or b[v]==u;a[u]=v;b[v]=u
        assert sorted(a.items())==sorted(tuple(v) for v in h['arrows']);maps.append(a)
    for i,a in enumerate(H):
        for j,b in enumerate(H):
            if (a['i'],a['j'])!=(b['i'],b['j']):continue
            g=b['start']-a['end'];h=b['other_start']-a['other_end']
            if not(0<=g<=8 and 0<=h<=8 and abs((b['other_start']-b['start'])-(a['other_start']-a['start']))<=1):continue
            shared=maps[i].keys()&maps[j].keys()
            if not shared:continue
            same=sum(maps[i][x]==maps[j][x] for x in shared);num+=same;den+=len(shared);pairs.append((a['i'],a['j'],a['start'],b['start'],same,len(shared)))
    returns=0;eligible=0
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            n=min(len(S[i]),len(S[j]));diff=next((t for t in range(n) if S[i][t]!=S[j][t]),n)
            if diff==0 or diff==n:continue
            eligible+=1;returns+=sum(S[i][t]==S[j][t] for t in range(diff+1,min(n,diff+33)))
    return dict(S1=num/den if den else None,S2=returns if eligible else None,agree=num,shared=den,pairs=len(pairs))
def validate():
    verify();clock('Stage5 validation before');allrows=[];files=[]
    for p in sorted(GEN.glob('*_packets.jsonl')):
        rows=[json.loads(v) for v in p.read_text().splitlines()];allrows.extend(rows);files.append(pin(str(p.relative_to(ROOT))))
    sample=random.Random(202610290835).sample(allrows,16);checks=[]
    for p in sample:
        v=independent(p);w=p['values']
        for s in ['S1','S2','agree','shared']:assert v[s]==w[s]
        assert v['pairs']==len(w['pairs']);checks.append(dict(law=p['law'],trial=p['trial'],arm=p['arm'],**v))
    for p in allrows:assert p['roundtrip_characters']==1027 and p['doubles']==0
    groups={}
    for p in allrows:groups.setdefault((p['arm'],p['trial']),set()).add(p['source_hash'])
    assert all(len(x)==1 for x in groups.values())
    save('VALIDATION.json',dict(verdict='PASS',independent_statistic_packets=16,independent_field_checks=80,checks=checks,total_packets=len(allrows),roundtrip_characters=1027*len(allrows),zero_doubles=True,source_pairing=True,packet_files=files,Eye_read=False))
    clock('Stage5 validation checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
