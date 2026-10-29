"""Step90: frozen full-only S2 test. One controller plus one Node worker."""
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
import s2_robust_null_20261029 as B
ROOT=B.ROOT
OUT=ROOT/'results/s2_full_rejection_20261029'
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T10:30:33+00:00')
STEP88='fe5f07b0f67370e041948ec03d4763901c2df4662be4f185757253d84dc16e45'
# Reuse only stable helpers, redirecting their writes to this run's owned paths.
B.OUT=OUT;B.GEN=GEN;B.START=START
now,save,read,pin,clock=B.now,B.save,B.read,B.pin,B.clock
verify,loadfile,distribution,rank,independent=B.verify,B.loadfile,B.distribution,B.rank,B.independent

def freeze():
    OUT.mkdir(exist_ok=True);assert not (OUT/'PROTOCOL.json').exists()
    for n in ['tmp','cache','logs']:(GEN/n).mkdir(parents=True,exist_ok=True)
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='greater of UTC elapsed and monotonic elapsed plus setup; owner-declared never-sleep Mac'))
    clock('Stage0 before freeze')
    oldpath=ROOT/'results/s2_robust_null_20261029/PROTOCOL.json'
    old=json.loads(oldpath.read_text());assert pin(oldpath)['sha256']==STEP88
    pins=old['preservation']+old['code']+[pin(oldpath)]
    for x in pins:assert pin(x['path'])=={k:x[k] for k in ['path','bytes','sha256']},x['path']
    p=dict(task='step90 lane1 full-mixing rejection by post-divergence returns',start_utc=START.isoformat(),frozen_utc=now().isoformat(),cap_seconds=10800,delivery_reserve_seconds=600,
      step86_protocol=old['step86_protocol'],step88_protocol=pin(oldpath),
      framing=old['framing'],S2=old['S2'],source_ABCD_unchanged=old['source_ABCD_unchanged'],arm_E=old['arm_E'],law=old['law'],
      implementation='Import unedited step88 packet/source/measure, step86 score/substitutionSource and all exact physical codecs/key factories. No detector, fitting, source resampling, statistic selection or parameter tuning.',
      namespaces=dict(base=90000000,reference={a:90000000+i*10000 for i,a in enumerate('ABCDE')},descriptive={a:90100000+i*10000 for i,a in enumerate('ADE')},validation=202610290905),
      allocation='Unchanged step86 balanced(base,n), increasing ids interleaving EN trial%9<3 and FI trial%9>=3, all9books; key_trial=trial. Within arm, all laws share first128/400 trial ids and source packets. Full first64 are retained as references. Namespace90000000..90129999 is disjoint from earlier step83/85/86/87/88/89 runs. No replacement.',
      oracles='Rerun exact unedited step88 oracles mode into own output (includes step86 hand oracles,192 step83 replays,16 step86 seed replays). Reproduce first8 distinct step88 armE pilot trials across full,T_v2,m16 (24 values), verifying ciphertext/source/key/all values.',
      gate=dict(law='full',arms=list('ABCDE'),n_per_arm=64,language='32EN32FI',upper95='inverse empirical CDF rankceil(.95*64)=61',binding='Full upper95<=40 in EVERY arm. Any failure stops references and Eye. No binding T_v2 or new power pilot. These first64 count toward400.'),
      references=old['references'],
      timing='At most one Python controller and one single-thread Node worker; children awaited. Before and after every stage/arm check charged clock. Required fullABCDE first, then secondary T_v2E thenA, then descriptiveADE. If projected time threatens600s delivery reserve drop descriptive first then T_v2A, never full references; no reduced-n rank. Include replay and validation projections.',
      primary=old['primary'],secondary='NON-BINDING empirical secondary: same inclusive add-one rank<.05 in BOTH T_v2 armsA,E. Report ge counts, full tail shape and maxp. No chance bound; source-sensitive, no universal tracker rejection.',
      variants=old['variants'],reconciliation_order='After sole raw Eye read compute only all-pair25 count FIRST, write checkpoint, require56/900 before invoking S2 or any rank; mismatch is definition audit, not result.',
      robustness=old['robustness'],descriptive=old['descriptive'],missing=old['missing'],eye=old['eye'],
      validation='Independent Python complete S2/25/drop/per-pair recomputation on16 seeded random fresh packets and saved Eye bodies; no second raw read. Byte replay fullA and T_v2E files. Every packet roundtrip,zero doubles,source pairing,equal languages,all9books,unique keys. Ignored bulk size/SHA manifest.',
      owned=['scripts/s2_full_rejection_20261029.py','scripts/s2_full_rejection_20261029.cjs','results/s2_full_rejection_20261029/','notes/S2_FULL_REJECTION_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html'],
      preservation=pins,code=[pin('scripts/s2_full_rejection_20261029.py'),pin('scripts/s2_full_rejection_20261029.cjs')])
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('Stage0 frozen checkpoint')

def node(mode,src,dst,cap=2400,script='s2_full_rejection_20261029.cjs'):
    timeout=min(cap,10800-clock(mode+' before worker')-600);assert timeout>0
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(dst.name+'.log')).open('w') as f:
        subprocess.run(B.NODE+[str(ROOT/'scripts'/script),mode,str(src),str(dst),str(time.time()+timeout)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)

def oracles():
    verify();clock('Stage0 oracles before')
    node('oracles',GEN/'unused',GEN/'step88_oracles.json',180,'s2_robust_null_20261029.cjs')
    node('pilot_replay',GEN/'unused',GEN/'step88_E_replay.json',180)
    save('ORACLES.json',dict(verdict='PASS',step88_unchanged=json.loads((GEN/'step88_oracles.json').read_text()),step88_pilot_E_replay=json.loads((GEN/'step88_E_replay.json').read_text())))
    clock('Stage0 oracles completed checkpoint')

def generate(label,base,counts,arm,start=0):
    jobs=[]
    for i,t in enumerate(B.OLD.balanced(base,max(counts.values()))):
        for law,n in counts.items():
            if start<=i<n:jobs.append(dict(law=law,trial=t,key_trial=t,arm=arm,stage=label))
    src=GEN/(label+'_'+arm+'_jobs.json');src.write_text(json.dumps(jobs))
    dst=GEN/(label+'_'+arm+'_packets.jsonl');node('batch',src,dst)
    return loadfile(dst)

def gate():
    verify();clock('Stage1 full-only gate before');p=read('PROTOCOL.json');cells={}
    for a in 'ABCDE':
        clock('Stage1 full '+a+' before')
        rows=generate('reference_full_first64',p['namespaces']['reference'][a],dict(full=64),a)
        cells[a]=distribution(rows);q=cells[a]['quantiles']['0.95']
        save('GATE.json',dict(pass_gate=False,complete=False,cells=cells))
        clock('Stage1 full '+a+' checkpoint')
        if q is None or q>40:
            save('GATE.json',dict(pass_gate=False,complete=True,cells=cells,failed_arm=a,reason='STOP full upper95>40 or missing; no references/Eye'))
            clock('Stage1 failed STOP checkpoint');return
    save('GATE.json',dict(pass_gate=True,complete=True,cells=cells,reason='All five full upper95<=40; only full binding; first64 retained'))
    clock('Stage1 full-only gate completed checkpoint')

def refs():
    verify();assert read('GATE.json')['pass_gate'];clock('Stage2 references before');p=read('PROTOCOL.json');summary={};timings=[]
    for a in 'ABCDE':
        before=clock('Stage2 full '+a+' before')
        rows=generate('reference_full_rest336',p['namespaces']['reference'][a],dict(full=400),a,start=64)
        rows=loadfile(GEN/('reference_full_first64_'+a+'_packets.jsonl'))+rows
        end=clock('Stage2 full '+a+' checkpoint')
        summary[a+'_full']={'primary':distribution(rows),'drop_E1W1':distribution(rows,'drop_E1W1')}
        timings.append(dict(law='full',arm=a,seconds=end-before,n=336))
        save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=False))
    save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=True))
    for a in 'EA':
        before=clock('Stage2 T_v2 '+a+' before')
        per=max([x['seconds']/x['n'] for x in timings]+[.15])
        if a=='A' and before+(400+400)*per*3+600>=10800:
            save('SECONDARY_SKIPPED_A.json',dict(reason='projected cap after dropping all descriptives',seconds=before));continue
        rows=generate('reference_T_v2',p['namespaces']['reference'][a],dict(T_v2=400),a)
        end=clock('Stage2 T_v2 '+a+' checkpoint')
        summary[a+'_T_v2']={'primary':distribution(rows),'drop_E1W1':distribution(rows,'drop_E1W1')}
        timings.append(dict(law='T_v2',arm=a,seconds=end-before,n=400))
        save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=True))
    for a in 'ADE':
        before=clock('Stage2 descriptive '+a+' before')
        per=max([x['seconds']/x['n'] for x in timings]+[.15])
        if (OUT/'SECONDARY_SKIPPED_A.json').exists() or before+(384+800)*per*3+600>=10800:
            save('DESCRIPTIVE_SKIPPED_'+a+'.json',dict(reason='projected cap',seconds=before));continue
        rows=generate('descriptive',p['namespaces']['reference'][a],dict(m8=128,m16=128,m32=128),a)
        end=clock('Stage2 descriptive '+a+' checkpoint')
        for law in ['m8','m16','m32']:
            q=[r for r in rows if r['law']==law];summary[a+'_'+law]={'primary':distribution(q),'drop_E1W1':distribution(q,'drop_E1W1')}
        timings.append(dict(law='m8/m16/m32',arm=a,seconds=end-before,n=384))
        save('REFERENCES.json',dict(cells=summary,timings=timings,complete_required=True))
    clock('Stage2 references completed checkpoint')

def reference_rows():return [p for f in sorted(GEN.glob('*_packets.jsonl')) for p in loadfile(f)]

def eye():
    verify();assert read('GATE.json')['pass_gate'];assert read('REFERENCES.json')['complete_required']
    clock('Stage3 Eye before sole read');node('eye',OUT/'GATE.json',GEN/'Eye.json',120)
    e=json.loads((GEN/'Eye.json').read_text());save('EYE_S2.json',{k:v for k,v in e.items() if k!='S'})
    if not e['reconciliation_pass']:
        save('DEFINITION_DISCREPANCY.json',dict(expected='56/900',actual=e['reconciliation'],action='STOP before S2/rank; definition audit only'));clock('Stage3 definition audit STOP');return
    rows=reference_rows();ranks={};robust={};table=[];contained=[]
    for law,arms in [('full','ABCDE'),('T_v2','AE')]:
        ranks[law]={};robust[law]={}
        for a in arms:
            r=[p for p in rows if p['law']==law and p['arm']==a]
            if not r:continue
            assert len(r)==400
            ranks[law][a]=rank(r,e['values']['S2'],'S2')
            robust[law][a]=rank(r,e['values']['drop_E1W1'],'drop_E1W1')
    verdict={l:all(x['reject'] for x in a.values()) if len(a)==(5 if l=='full' else 2) else None for l,a in ranks.items()}
    rv={l:all(x['reject'] for x in a.values()) if len(a)==(5 if l=='full' else 2) else None for l,a in robust.items()}
    for a in 'ADE':
        for l in ['m8','m16','m32']:
            r=[p for p in rows if p['law']==l and p['arm']==a]
            if not r:continue
            lo,hi=[B.OLD.quantile([p['values']['S2'] for p in r],q) for q in [.025,.975]]
            contains=lo is not None and hi is not None and lo<=e['values']['S2']<=hi
            table.append(dict(arm=a,law=l,n=len(r),central95=[lo,hi],contains=contains))
            if contains:contained.append(a+'_'+l)
    save('RANKS.json',dict(Eye_S2=e['values']['S2'],cells=ranks,rejected=verdict,max_p={l:max(x['upper_p'] for x in a.values()) for l,a in ranks.items()},rule='intersection-union; inclusive upper add-one p<.05 in EVERY required arm; T_v2 non-binding and source-sensitive',descriptive_table=table,source_conditional_containing_cells=contained,not_an_m_bracket=True))
    save('ROBUSTNESS.json',dict(Eye_drop_E1W1=e['values']['drop_E1W1'],cells=robust,rejected=rv,verdict_changes={l:verdict[l]!=rv[l] for l in verdict},rule='same rule removing only entire E1/W1 pair0/1'))
    clock('Stage3 Eye and ranks completed checkpoint')

def validate():
    verify();clock('Stage4 independent validation before');rows=reference_rows();checks=[]
    for p in random.Random(read('PROTOCOL.json')['namespaces']['validation']).sample(rows,16):
        assert independent(p['S'])==p['values'];checks.append({k:p[k] for k in ['law','arm','trial','stage']})
    cohorts={};paired={}
    for p in rows:
        assert p['roundtrip_characters']==1027 and p['doubles']==0
        assert sum(map(len,p['S']))==1027 and all(a!=b for s in p['S'] for a,b in zip(s,s[1:]))
        paired.setdefault((p['arm'],p['trial']),set()).add(p['source_hash'])
        c=cohorts.setdefault((p['arm'],p['law']),dict(n=0,en=0,fi=0,books={},keys=set(),trials=set()))
        c['n']+=1;c[p['language']]+=1;b=str(p['book']['id']);c['books'][b]=c['books'].get(b,0)+1;c['keys'].add(p['key_hash']);c['trials'].add(p['trial'])
    assert all(len(v)==1 for v in paired.values())
    for c in cohorts.values():
        assert c['en']==c['fi'] and len(c['books'])==9 and len(c['keys'])==c['n']==len(c['trials'])
        c['distinct_keys']=len(c.pop('keys'));c['distinct_trials']=len(c.pop('trials'))
    eye_check=None
    if (GEN/'Eye.json').exists():
        e=json.loads((GEN/'Eye.json').read_text())
        if e['values'] is not None:
            assert independent(e['S'])==e['values']
            eye_check=dict(exact_all_fields=True,S2=e['values']['S2'],historical25=e['values']['historical25'],denominator25=e['values']['opportunities25'],drop_E1W1=e['values']['drop_E1W1'],extra_target_read=False)
    save('VALIDATION.json',dict(verdict='PASS',random_packets=checks,independent_all_fields_exact=True,packets=len(rows),roundtrip_characters=len(rows)*1027,adjacent_doubles=0,armE_packets_audited=sum(p['armE_audited'] for p in rows),source_pairing=True,Eye=eye_check,cohorts={'_'.join(k):v for k,v in cohorts.items()}))
    clock('Stage4 independent validation completed checkpoint')

def replay():
    verify();clock('Stage4 seed replay before');checks=[]
    for label,a in [('reference_full_first64','A'),('reference_full_rest336','A'),('reference_T_v2','E')]:
        src=GEN/(label+'_'+a+'_jobs.json');original=GEN/(label+'_'+a+'_packets.jsonl')
        if not src.exists():continue
        dst=GEN/(label+'_'+a+'_replay.jsonl');node('batch',src,dst)
        before,after=pin(original),pin(dst);assert (before['bytes'],before['sha256'])==(after['bytes'],after['sha256'])
        checks.append(dict(original=before,replayed=after,byte_identical=True))
    save('SEED_REPLAY.json',dict(verdict='PASS',files=checks));clock('Stage4 byte replay completed checkpoint')

def manifest():
    verify();clock('Stage4 manifest checkpoint')
    save('GENERATED_MANIFEST.json',dict(files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()],scope='only own ignored generated directory'))

def main():
    mode=sys.argv[1]
    if mode=='freeze':freeze()
    elif mode=='oracles':oracles()
    elif mode=='gate':gate()
    elif mode=='references':refs()
    elif mode=='eye':eye()
    elif mode=='validate':validate()
    elif mode=='replay':replay()
    elif mode=='manifest':manifest()
    elif mode=='checkpoint':clock(' '.join(sys.argv[2:]))
    else:raise ValueError(mode)
if __name__=='__main__':main()
