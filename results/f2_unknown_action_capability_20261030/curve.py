from run364 import *
from collections import Counter

def pins():return [dict(path=x,sha256=sha(O/x)) for x in ('compact.py','common.py','worker.py','harness.py','replay.py','gate.py','run364.py','extra_controls.py','curve.py')]
def seal_protocol():
 save('PROTOCOL_364.json',dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),namespace=364000000,pilot_seed=364010000,main_seeds=[364100000,364100001,364100002],unknown_labels=[[0],[0,1],[0,1,2,3]],source='344 uniform random known tokens and legal m8 action law, lengths 98/102/117 common prefix 24; random initial deck',known='complete known plaintext and ciphertext, S, readers, all action tables except declared unknown labels; initial deck unknown',solver='F2 exact support/image CEGAR, CaDiCaL195 seed 344000000, 500 conflict slices',caps_seconds=300,worker_memory_bytes=8*1024**3,sampled_rss_guard_bytes=int(7.5*1024**3),one_worker=True,advance='pilot SAT and independent exact replay and controls/report pass; reserve time for all 9 caps and delivery',pins=pins()))
 save('PROTOCOL_SEAL.json',dict(sha256=sha(O/'PROTOCOL_364.json')))
def verify_pins():
 q=json.loads((O/'PROTOCOL_364.json').read_text());assert all(sha(O/x['path'])==x['sha256'] for x in q['pins'])
def observations(p):
 out=[]
 for a in range(p['A']):
  pairs=[]
  for b in p['known']:
   pairs += [(b['ct'][i-1],b['ct'][i]) for i,x in enumerate(b['pt']) if x==a and i>0]
  out.append(dict(label=a,occurrences=sum(b['pt'].count(a) for b in p['known']),distinct_observed_preceding_ciphertext_pairs=len(set(pairs))))
 return out

def reconstruct(records,dest):
 result=finalize(records,dest);table(result,dest.replace('.json','_TABLE.md'));return result

if __name__=='__main__':
 clock('before protocol freeze');seal_protocol();clock('checkpoint protocol frozen')
 verify_pins();clock('before pilot draw');p,k=plant(364010000);f=fixed(k,{0},True);save('generated/pilot_truth.json',k)
 row=run_case('pilot',p,f,'F2',300,'PILOT');save('PILOT_RECORDS_364.json',[row]);result=reconstruct([row],'PILOT_364.json')
 replay(k,p);assert all(encrypt(k,b['pt'])==b['ct'] for b in p['known']);again=reconstruct([row],'generated/pilot_rebuild.json');assert result==again
 passed=result['solved']==1;elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();forecast=9*302+1200+300
 advance=passed and elapsed+forecast<LIMIT
 save('PILOT_DECISION.json',dict(status='ADVANCE' if advance else 'PILOT_STOP',pilot_status=result['cases'][0]['search']['status'],generating_witness='independent replay and exact re-encryption PASS after output seal',forecast_remaining_seconds=forecast,remaining_seconds=LIMIT-elapsed,reason='requires legal pilot SAT and route success' if not advance else 'pilot and route passed; budget available'))
 clock('checkpoint pilot and decision')
 if not advance:exit()
 records=[]
 for seed in (364100000,364100001,364100002):
  verify_pins();clock('before main plant '+str(seed));p,k=plant(seed);save(f'generated/truth_{seed}.json',k);save(f'generated/observations_{seed}.json',observations(p))
  for level in (1,2,4):
   f=fixed(k,set(range(level)),True);row=run_case(f'main_{seed}_{level}',p,f,'F2',300,'MAIN');records.append(row);save('MAIN_RECORDS.json',records)
 # All outputs sealed before truth grading.
 clock('before complete main replay and reconstruction');result=reconstruct(records,'MAIN_CURVE.json');again=reconstruct(records,'generated/main_rebuild.json');assert result==again
 regeneration=[]
 for seed in (364100000,364100001,364100002):
  p,k=plant(seed);assert k==json.loads((G/f'truth_{seed}.json').read_text());replay(k,p);assert all(encrypt(k,b['pt'])==b['ct'] for b in p['known'])
  for level in (1,2,4):
   r=next(x for x in records if x['label']==f'main_{seed}_{level}');assert p==json.loads((O/r['input_path']).read_text());assert fixed(k,set(range(level)),True)==json.loads((O/r['fixed_path']).read_text())
  regeneration.append(dict(seed=seed,input_key_fixed='identical',generating_replay='PASS',observations=observations(p)))
 save('REGENERATION.json',regeneration);clock('checkpoint complete curve and reconstruction')
