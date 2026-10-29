"""Step88: source-robust upper-tail null; one controller and one Node worker."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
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
import post_divergence_returns_20261029 as OLD
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/s2_robust_null_20261029'
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T10:12:28+00:00')
STEP86='de76d5806f1126df91f00bb9f890e71b784a4bd03237771b7387a4e79269feaa'
NODE=OLD.NODE
def now():return dt.datetime.now(dt.timezone.utc)
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json')
    s=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=s,remaining_seconds=10800-s)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert s<10800,'three-hour awake cap'
    return s
def freeze():
    OUT.mkdir(exist_ok=True);assert not (OUT/'PROTOCOL.json').exists()
    for n in ['tmp','cache','logs']:(GEN/n).mkdir(parents=True,exist_ok=True)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='greater of UTC elapsed and venv-Python monotonic elapsed plus setup; never-sleep Mac'))
    clock('Stage0 before freeze')
    old=json.loads((OLD.OUT/'PROTOCOL.json').read_text());assert pin(OLD.OUT/'PROTOCOL.json')['sha256']==STEP86
    pins=old['code']+old['source']['books']+old['preserved']
    for p in pins:assert pin(p['path'])=={k:p[k] for k in ['path','bytes','sha256']},p['path']
    p=dict(task='step88 lane1 source-robust S2 null test',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      step86_protocol=dict(path=str((OLD.OUT/'PROTOCOL.json').relative_to(ROOT)),sha256=STEP86),
      framing=old['framing'],S2=old['statistics']['S2'],source_ABCD_unchanged=old['source'],
      arm_E='Exact imported Q.substitutionSource(trial,0): same uniform contiguous natural-text base and exact opening tree as step86, no substitutions and no inserted copies. At each opening split keep the common base continuation and change only the required distinct fork letters. Later mandatory forks remain. Assert all nonfork coordinates agree across bodies; no resampling.',
      law=old['laws'],implementation='Import step86 source/score/substitutionSource and exact same key factories/physical codecs. No edit to historical code. Detector is omitted: it neither defines S2 nor selects packets.',
      namespaces=dict(pilot_E=88000000,reference={a:88100000+i*10000 for i,a in enumerate('ABCDE')},descriptive={a:88200000+i*10000 for i,a in enumerate('ADE')},validation=202610290885),
      allocation='Exact imported balanced allocator: increasing trial ids, interleaved EN trial%9<3 and FI trial%9>=3, all9books; key_trial=trial; source paired across laws within stage/arm. Namespaces disjoint from83/85/86/87. No replacement.',
      oracles='Rerun unedited step86 hand oracles including192 step83 saved-packet replays; regenerate16 PilotB packets: first packet of each m8,m16,full,m32 in each ofABCD, exact ciphertext/source/key/S2.',
      pilot_E=dict(n_per_law=32,laws=['full','T_v2','m16'],language='16EN16FI',upper95='inverse empirical CDF rankceil(.95*32)=31',binding_gate='Both full and T_v2 upper95<=40 AND at least80% of32 m16 packets strictly above full upper95. Failure stops reference generation and all Eye access.'),
      references=dict(full={a:400 for a in 'ABCDE'},T_v2={a:400 for a in 'AE'},descriptive={a:{m:128 for m in ['m8','m16','m32']} for a in 'ADE'},language='halfEN/halfFI in every cell',checks='every packet supplied-key roundtrip, lengths/prefix tree and zero adjacent doubles'),
      timing='Check clock before and checkpoint after each stage/arm. Full references first inABCDE, then T_v2 inAE, then descriptive inADE. Project using actual elapsed per law. Drop descriptive cohorts first if reserve threatened; never replace required full references with descriptives. At most one Python controller and one single-thread Node worker, all children awaited.',
      primary='Intersection-union: full mixing rejected only if inclusive upper add-one rank (1+#reference>=Eye)/401<.05 in EVERY armABCDE. Report all5 p and max p; floor1/401. No multiplicity correction for intersection-union. Conditional on each frozen source/key prior, not a universal impossibility proof.',
      secondary='Same intersection-union rule for T_v2 overA,E, each400. Report both p and max p.',
      variants=dict(primary32='Imported S2;32 positions strictly after mismatch, eligible nonempty-prefix pairs.',historical25='Reconciliation ONLY: all36pairs, [d,d+25), including first mismatch. Must reproduce56/900 exactly. If not, seal discrepancy and STOP before ANY rank. No inferential25-window test.'),
      robustness='Drop only entire E1/W1 pair(i=0,j=1) from Eye and every reference S2 row, retaining other35pairs and all400packets per cell. Recompute same fullABCDE and T_v2AE intersection-union decisions; no threshold change.',
      descriptive='For each completed m8/m16/m32 x A/D/E cell report inverse-ECDF central95=[rankceil(.025*n),rankceil(.975*n)] and whether it contains primary Eye S2. Source-conditional descriptive cells, NEVER an m bracket. Also report null distributions.',
      missing=old['missing'],
      eye=dict(input='data/derived/messages.json',reads=1,access='Only after gate and required references; one sole raw read. Save bodies ignored for independent replay. S2/per-pair rows,25 reconciliation,drop-E1/W1 only; no fitting, languages, keys, text hunt or tuning.',prior_exposure='All9historically exposed;56/900 already known. New primary32 count not looked up here before freeze. No heldout discovery claim. New owner authorizes this measurement separately from the98%+equivalence recovery gate.'),
      validation='Independent Python S2/25/drop/per-pair recomputation on16 seeded uniformly sampled completed packets and saved Eye bodies. Byte-identical replay of at least2 reference array files (fullA and T_v2E); audit source pairing,equal languages/all9books,all1027chars roundtrip,zero doubles,unique keys. Save bulk size/SHA manifest.',
      owned=['scripts/s2_robust_null_20261029.py','scripts/s2_robust_null_20261029.cjs','results/s2_robust_null_20261029/','notes/S2_ROBUST_NULL_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],
      preservation=pins+[pin(OLD.OUT/'PROTOCOL.json')],code=[pin('scripts/s2_robust_null_20261029.py'),pin('scripts/s2_robust_null_20261029.cjs')])
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 frozen checkpoint')
def verify():
    p=read('PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for x in p['preservation']+p['code']:assert pin(x['path'])=={k:x[k] for k in ['path','bytes','sha256']},x['path']
def node(mode,src,dst,cap=2400):
    timeout=min(cap,10800-clock(mode+' before worker')-600);assert timeout>0
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(dst.name+'.log')).open('w') as f:
        subprocess.run(NODE+[str(ROOT/'scripts/s2_robust_null_20261029.cjs'),mode,str(src),str(dst),str(time.time()+timeout)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)
def loadfile(p):return [json.loads(x) for x in p.read_text().splitlines()]
def generate(label,base,counts,arm):
    jobs=[]
    for i,t in enumerate(OLD.balanced(base,max(counts.values()))):
        for law,n in counts.items():
            if i<n:jobs.append(dict(law=law,trial=t,key_trial=t,arm=arm,stage=label))
    src=GEN/(label+'_'+arm+'_jobs.json');src.write_text(json.dumps(jobs))
    dst=GEN/(label+'_'+arm+'_packets.jsonl');node('batch',src,dst)
    return loadfile(dst)
def distribution(rows,stat='S2'):
    v=[p['values'][stat] for p in rows]
    return dict(n=len(v),missing=v.count(None),quantiles={str(q):OLD.quantile(v,q) for q in [.025,.05,.5,.95,.975]},maximum=max((x for x in v if x is not None),default=None))
def oracles():
    verify();clock('Stage0 oracles before');node('oracles',GEN/'unused',OUT/'ORACLES.json',180)
    clock('Stage0 oracles completed checkpoint')
def pilot():
    verify();clock('Stage1 armE pilot before');rows=generate('pilot',88000000,dict(full=32,T_v2=32,m16=32),'E')
    cells={l:distribution([p for p in rows if p['law']==l]) for l in ['full','T_v2','m16']}
    f=cells['full']['quantiles']['0.95'];t=cells['T_v2']['quantiles']['0.95']
    hits=sum(p['values']['S2'] is not None and f is not None and p['values']['S2']>f for p in rows if p['law']=='m16')
    passed=f is not None and t is not None and f<=40 and t<=40 and hits/32>=.8
    save('PILOT_E.json',dict(pass_gate=passed,cells=cells,full_upper95=f,T_v2_upper95=t,m16_hits=hits,m16_n=32,m16_power=hits/32,packets=len(rows),reason='PASS' if passed else 'STOP: binding adversarial-source gate fails; no references or Eye.'))
    clock('Stage1 completed checkpoint '+str(passed))
def refs():
    verify();assert read('PILOT_E.json')['pass_gate'];clock('Stage2 references before');p=read('PROTOCOL.json');summary={};timings=[]
    for law,arms,n,label in [('full','ABCDE',400,'reference_full'),('T_v2','AE',400,'reference_T_v2')]:
        for a in arms:
            before=clock('Stage2 '+law+' '+a+' before')
            rows=generate(label,p['namespaces']['reference'][a],{law:n},a)
            end=clock('Stage2 '+law+' '+a+' checkpoint')
            summary[a+'_'+law]={'primary':distribution(rows),'drop_E1W1':distribution(rows,'drop_E1W1')}
            timings.append(dict(law=law,arm=a,seconds=end-before,n=n))
            save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=False))
    save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=True))
    for a in 'ADE':
        before=clock('Stage2 descriptive '+a+' before')
        # A conservative floor covers the first finite-m arm; never sacrifice required nulls.
        per_packet=max([x['seconds']/x['n'] for x in timings]+[.08])
        if before+384*per_packet*2+600>=10800:
            save('DESCRIPTIVE_SKIPPED_'+a+'.json',dict(reason='projected cap',seconds=before,per_packet_bound=per_packet));continue
        rows=generate('descriptive',p['namespaces']['descriptive'][a],dict(m8=128,m16=128,m32=128),a)
        end=clock('Stage2 descriptive '+a+' checkpoint')
        for law in ['m8','m16','m32']:
            q=[r for r in rows if r['law']==law];summary[a+'_'+law]={'primary':distribution(q),'drop_E1W1':distribution(q,'drop_E1W1')}
        timings.append(dict(law='m8/m16/m32',arm=a,seconds=end-before,n=384))
        save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=True))
    clock('Stage2 references completed checkpoint')
def rank(rows,x,stat):
    v=[p['values'][stat] for p in rows];ge=sum(t is None or x is None or t>=x for t in v)
    return dict(n=len(v),ge=ge,upper_p=(1+ge)/(len(v)+1),reject=x is not None and (1+ge)/(len(v)+1)<.05)
def reference_rows():
    return [p for f in sorted(GEN.glob('*_packets.jsonl')) if not f.name.startswith('pilot_') for p in loadfile(f)]
def eye():
    verify();assert read('PILOT_E.json')['pass_gate'];assert read('REFERENCES.json')['complete_required']
    clock('Stage3 Eye before sole read');node('eye',OUT/'PILOT_E.json',GEN/'Eye.json',120)
    eye=json.loads((GEN/'Eye.json').read_text());save('EYE_S2.json',{k:v for k,v in eye.items() if k!='S'})
    if not eye['reconciliation_pass']:
        save('DEFINITION_DISCREPANCY.json',dict(expected='56/900',actual=eye['values'],action='STOP before any rank; definition audit only'))
        clock('Stage3 definition discrepancy STOP');return
    refs=reference_rows();ranks={};robust={};contained=[];table=[]
    for law,arms in [('full','ABCDE'),('T_v2','AE')]:
        ranks[law]={};robust[law]={}
        for a in arms:
            rows=[p for p in refs if p['law']==law and p['arm']==a];assert len(rows)==400
            ranks[law][a]=rank(rows,eye['values']['S2'],'S2')
            robust[law][a]=rank(rows,eye['values']['drop_E1W1'],'drop_E1W1')
    verdicts={l:all(x['reject'] for x in a.values()) for l,a in ranks.items()}
    robust_verdicts={l:all(x['reject'] for x in a.values()) for l,a in robust.items()}
    for a in 'ADE':
        for l in ['m8','m16','m32']:
            rows=[p for p in refs if p['arm']==a and p['law']==l]
            if not rows:continue
            v=[p['values']['S2'] for p in rows];lo,hi=OLD.quantile(v,.025),OLD.quantile(v,.975)
            contains=lo is not None and hi is not None and lo<=eye['values']['S2']<=hi
            table.append(dict(arm=a,law=l,n=len(v),central95=[lo,hi],contains=contains))
            if contains:contained.append(a+'_'+l)
    save('RANKS.json',dict(Eye_S2=eye['values']['S2'],cells=ranks,rejected=verdicts,max_p={l:max(x['upper_p'] for x in a.values()) for l,a in ranks.items()},rule='intersection-union; upper inclusive add-one; p<.05 in every required arm',descriptive_table=table,source_conditional_containing_cells=contained,not_an_m_bracket=True))
    save('ROBUSTNESS.json',dict(Eye_drop_E1W1=eye['values']['drop_E1W1'],cells=robust,rejected=robust_verdicts,verdict_changes={l:verdicts[l]!=robust_verdicts[l] for l in verdicts},rule='same rule after removing entire pair0/1 only'))
    clock('Stage3 Eye and ranks completed checkpoint')
def independent(S):
    rows=[];historical=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            different=[t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b]
            if not different:continue
            d=different[0];n=min(len(S[i]),len(S[j]));end=min(n,d+25)
            historical.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=sum(S[i][t]==S[j][t] for t in range(d,end))))
            if d==0:continue
            end=min(n,d+33);distances=[t-d for t in range(d+1,end) if S[i][t]==S[j][t]]
            rows.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(distances),distances=distances))
    kept=[r for r in rows if (r['i'],r['j'])!=(0,1)]
    return dict(S2=sum(r['count'] for r in rows) if rows else None,drop_E1W1=sum(r['count'] for r in kept) if kept else None,
      historical25=sum(r['count'] for r in historical),opportunities25=sum(r['end']-r['start'] for r in historical),rows=rows,historical_rows=historical,
      opportunities32=sum(r['end']-r['start'] for r in rows),drop_opportunities32=sum(r['end']-r['start'] for r in kept))
def validate():
    verify();clock('Stage4 validation before');rows=[]
    for f in sorted(GEN.glob('*_packets.jsonl')):rows+=loadfile(f)
    checks=[]
    for p in random.Random(202610290885).sample(rows,16):
        assert independent(p['S'])==p['values']
        checks.append({k:p[k] for k in ['law','arm','trial','stage']})
    cohorts={};paired={}
    for p in rows:
        assert p['roundtrip_characters']==1027 and p['doubles']==0
        assert sum(map(len,p['S']))==1027 and all(a!=b for s in p['S'] for a,b in zip(s,s[1:]))
        paired.setdefault((p['stage'],p['arm'],p['trial']),set()).add(p['source_hash'])
        c=cohorts.setdefault((p['stage'],p['arm'],p['law']),dict(n=0,en=0,fi=0,books={},keys=set()))
        c['n']+=1;c[p['language']]+=1;b=str(p['book']['id']);c['books'][b]=c['books'].get(b,0)+1;c['keys'].add(p['key_hash'])
    assert all(len(v)==1 for v in paired.values())
    for c in cohorts.values():
        assert c['en']==c['fi'] and len(c['books'])==9 and len(c['keys'])==c['n']
        c['distinct_keys']=len(c.pop('keys'))
    eye_check=None
    if (GEN/'Eye.json').exists():
        e=json.loads((GEN/'Eye.json').read_text());assert independent(e['S'])==e['values']
        eye_check=dict(exact_all_fields=True,S2=e['values']['S2'],historical25=e['values']['historical25'],denominator25=e['values']['opportunities25'],drop_E1W1=e['values']['drop_E1W1'],extra_target_read=False)
    save('VALIDATION.json',dict(verdict='PASS',random_packets=checks,independent_all_fields_exact=True,packets=len(rows),roundtrip_characters=len(rows)*1027,adjacent_doubles=0,armE_packets_audited=sum(p['armE_audited'] for p in rows),source_pairing=True,Eye=eye_check,cohorts={'_'.join(k):v for k,v in cohorts.items()}))
    clock('Stage4 independent validation completed checkpoint')
def replay():
    verify();clock('Stage4 seed replay before');checks=[]
    for label,a in [('reference_full','A'),('reference_T_v2','E')]:
        src=GEN/(label+'_'+a+'_jobs.json');original=GEN/(label+'_'+a+'_packets.jsonl')
        if not src.exists():continue
        dst=GEN/(label+'_'+a+'_replay.jsonl');node('batch',src,dst)
        before,after=pin(original),pin(dst);assert (before['bytes'],before['sha256'])==(after['bytes'],after['sha256'])
        checks.append(dict(original=before,replayed=after,byte_identical=True))
    save('SEED_REPLAY.json',dict(verdict='PASS',files=checks))
    clock('Stage4 byte replay completed checkpoint')
def manifest():
    verify();clock('Stage4 manifest checkpoint')
    save('GENERATED_MANIFEST.json',dict(files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()],scope='only own generated directory; bulk remains ignored'))
def main():
    mode=sys.argv[1]
    if mode=='freeze':freeze()
    elif mode=='oracles':oracles()
    elif mode=='pilot':pilot()
    elif mode=='references':refs()
    elif mode=='eye':eye()
    elif mode=='validate':validate()
    elif mode=='replay':replay()
    elif mode=='manifest':manifest()
    elif mode=='checkpoint':clock(' '.join(sys.argv[2:]))
    else:raise ValueError(mode)
if __name__=='__main__':main()
