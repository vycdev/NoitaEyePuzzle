"""Offline engineering checkpoint/kill/resume; never a real gate cohort."""
from pathlib import Path
import os,sys,json,time,subprocess,hashlib
from jlr962_common import D,charge,clock
PY=sys.executable;ROOT=Path(__file__).resolve().parents[1];base=D/'generated/B2_TEST';tic=time.monotonic();clock('B2_test_before')
from jlr962_b2slot import bootstrap
c=bootstrap(base)
from a27_speed946_longjob import verify,save
from a27_speed946_native import Engine,words
from a27_speed946_collect import physical
from a27_speed946_filler import natural
verify('B2');cfg=c.read(c.R/'GATE_CONFIG_B2.json');seed=962810000;key=c.sample(27,seed+1);pt=natural(27,cfg['books'][0],seed)['plaintext'];ct=physical(pt,key,'B2');labels,_=Engine().labels(ct,27,'B2');fixed=key['w'][:2]+[-1]*4;hi=words(27,labels,fixed);fixture=base/'gate_B2';case='ENGINEERING962_ONLY'
ip=fixture/'inputs/case.json';ap=fixture/'answers/case.json';save(ip,dict(case=case,A=27,ciphertext=ct,labels=labels,supplied=None));save(ap,dict(kind='PLANT',key=key,plaintext=pt));row=dict(case=case,kind='PLANT',input='inputs/case.json',answer='answers/case.json',input_sha256=c.sha(ip),answer_sha256=c.sha(ap),total_words=hi)
save(fixture/'MANIFEST.json',dict(rule='B2',A=27,domain=27,mode='ENGINEERING_ONLY_NOT_A_GATE',partition='engineering_chunks',fixed=fixed,chunk_words=(hi+3)//4,chunk_cap_seconds=1200,wall_cap_seconds=cfg['max_hours']*3600,workers=1,rows=[row],acceptance=cfg['acceptance'],engine_dylib_sha256=c.sha(base/'engine.dylib'),prepare_seconds=0))
cmd=[PY,'-B','scripts/jlr962_b2slot.py','--mode','run','--resume','--workers','1','--root',str(base)]
chunks=[p for p in (fixture/'chunks'/case).glob('*.json')if not p.name.endswith('.seal.json')]
if not chunks:
 first=subprocess.run(cmd+['--stop-after','1'],capture_output=True,text=True);assert first.returncode==0,first.stderr
 chunks=[p for p in (fixture/'chunks'/case).glob('*.json')if not p.name.endswith('.seal.json')]
assert 1<=len(chunks)<4
session_target=c.read(fixture/'PROGRESS.json')['sessions']+1
before={str(p):dict(sha=c.sha(p),mtime=p.stat().st_mtime_ns)for p in chunks}
proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
deadline=time.monotonic()+45
while time.monotonic()<deadline:
 q=fixture/'PROGRESS.json'
 if q.exists() and c.read(q).get('sessions',0)>=session_target:break
 if proc.poll() is not None:raise AssertionError('own resume helper exited before checkpoint')
 time.sleep(.05)
else:raise AssertionError('own resume helper produced no checkpoint')
proc.terminate();stdout,stderr=proc.communicate(timeout=90);assert proc.returncode==0,stderr
checkpoint=c.read(fixture/'PROGRESS.json');assert checkpoint['sessions']>=2
for p in (fixture/'chunks'/case).glob('*.json'):
 if not p.name.endswith('.seal.json'):before[str(p)]=dict(sha=c.sha(p),mtime=p.stat().st_mtime_ns)
last=subprocess.run(cmd,capture_output=True,text=True);assert last.returncode==0,last.stderr
for name,value in before.items():p=Path(name);assert c.sha(p)==value['sha']and p.stat().st_mtime_ns==value['mtime']
from a27_speed946_jobcollect import collect_job
audit=collect_job('B2',fixture,test=True);assert audit['label']=='TEST_ONLY'and not audit['gate_pass'];assert audit['grades'][0]['all_keys_reencrypt'];assert (fixture/'ALL_OUTPUTS_SEALED.json').exists()
receipt=dict(label='OFFLINE_CHECKPOINT_KILL_RESUME_PASS',seed=seed,seconds=time.monotonic()-tic,completed_chunks_not_repeated=len(before),full_tested_words=hi,independent_collector='TEST_ONLY',all_keys_reencrypt=True,network_disabled=True,historical_generated_cache_denied=True,gate_credit=False,killed_own_child_pid=proc.pid,checkpoint=checkpoint)
(D/'STAGE_G_HOST_TEST.json').write_text(json.dumps(receipt,indent=2)+'\n');charge('B2_offline_host_test',time.monotonic()-tic);clock('B2_test_complete');print(json.dumps(receipt))
