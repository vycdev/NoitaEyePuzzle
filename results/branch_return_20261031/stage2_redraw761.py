print('STAGE2_ENTRY761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
t0=time.monotonic();clock('stage2_before');assert load(P/'CONTROL_READY_SEAL.json')['status']=='PASS';assert load(P/'STAGE1_CHECKPOINT.json')['status']=='PASS'
low=load(G/'low_keys.json');trials=V.balanced(761200000,1024);rows=[];audits=[];slow_counts=collections.Counter();phys=0;n=1024;deadline=min(datetime.datetime.fromisoformat('2026-10-31T06:04:33.059043+00:00').timestamp(),RESEARCH_END);assignments=[]
save('PRE_COHORT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_sha256=sha(P/'PROTOCOL.json'),ready_sha256=sha(P/'CONTROL_READY_SEAL.json'),common_sha256=sha(P/'common761.py'),machine_sha256=sha(P/'machine761.cjs'),stages_sha256={f:sha(P/f)for f in('stage0_761.py','controls761.py','stage1_761.py','stage2_761.py','stage2_redraw761.py')}))
d=G/'fresh';d.mkdir(exist_ok=True)
with Machine()as M,(d/'packets.jsonl').open('x')as pf,(d/'sources.jsonl').open('x')as sf,(d/'rows.jsonl').open('x')as rf:
 for idx,t in enumerate(trials):
  if idx>=n:break
  assert time.time()<deadline,'stage2 time cap'
  b=SOURCE.strict_source(t);strict_check(b['pt']);sf.write(json.dumps(b,separators=(',',':'))+'\n')
  lang=b['language'];j=int(objsha([761000000,'LOW',t]),16)%len(low[lang]);entry=low[lang][j];assignments.append(dict(trial=t,language=lang,saved_trial=entry['saved_trial'],key_hash=entry['key_hash'],pool_index=j))
  ps=M.call(dict(source=b,arms=ARMS,low=entry['key']))
  for p in ps:
   phys+=verify(p);r=packet_row(p,True);r['packet_hash']=objsha(p);r['key_hash']=objsha(p['key']);rows.append(r);pf.write(json.dumps(p,separators=(',',':'))+'\n');rf.write(json.dumps(r,separators=(',',':'))+'\n')
   key=(p['arm'],lang)
   if slow_counts[key]<8:
    assert basic(p['S'])==slow(p['S']);slow_counts[key]+=1
   if idx<8:audits.append(dict(trial=t,arm=p['arm'],packet_hash=objsha(p),source_hash=objsha(b)))
  if idx==15:
   elapsed=time.monotonic()-t0;unit=elapsed/16;attempts=[]
   for candidate in(1024,768,512):
    forecast=unit*candidate*1.6;fits=forecast<deadline-(time.time()-elapsed);attempts.append(dict(n=candidate,forecast_seconds=forecast,fits=fits))
    if fits:n=candidate;break
   else:n=512
   save('ALLOCATION.json',dict(status='FROZEN_TIME_ONLY',n=n,language_each=n//2,first16_elapsed=elapsed,attempts=attempts,unstarted_arms='NOT_RUN,never zero',keys='K0_LOW same-language saved751 pool indexed by SHA256([761000000,LOW,trial]) modulo512; with replacement. Others fresh same trial; all arms paired by source.'))
  if (idx+1)%32==0:print(json.dumps(dict(stage='fresh',sources=idx+1,target=n,seconds=time.monotonic()-t0)),flush=True)
validate_rows(rows,[(t,a)for t in trials[:n]for a in ARMS]);save('LOW_KEY_ASSIGNMENTS.json',dict(status='PASS',pool_sizes={k:len(v)for k,v in low.items()},distinct_keys=len(set(x['key_hash']for x in assignments)),assignment_hash=objsha(assignments),assignments=assignments))
save('FRESH_VALIDATION.json',dict(status='PASS',sources=n,packets=len(rows),physically_reencrypted_and_decoded_characters=phys,strict_R0_checks=n,slow_balanced_counts={str(k):v for k,v in slow_counts.items()},slow_packets=sum(slow_counts.values()),seed_replay_status='PENDING_DELIVERY',seed_targets=audits))
checkpoint('stage2',t0,status='PASS',sources=n,packets=len(rows),rows_sha256=sha(d/'rows.jsonl'),packets_sha256=sha(d/'packets.jsonl'))
