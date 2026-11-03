from m69_986_common import *
import m69_986_source as S
import m69_986_reference as V
from m69_986_native import Native
from m69_986_nulls import null904
from m69_986_nullcert import certificate,independent_blocks

def ranges(q,seed,n,offset):
 lo,hi=q['seed_begin'],q['seed_end'];start=lo+(seed-lo-offset)%(hi-lo);end=start+n
 return [[start,min(hi,end)]]+([[lo,lo+end-hi]]if end>hi else[])

def hard():
 clock('stage2_before_hard');eng=Native();rows=[];q=read(R/'PROPOSALS986.json')['proposals']
 import shutil
 for b in [4980,2917]:shutil.copyfile(ROOT/f'results/alphabet2_969_20261103/generated/books/A27_{b}.txt',G/'books'/f'A27_{b}.txt')
 for j in range(12):
  checks=[]
  for i in range(4):
   seed=986100000+j*100+i;src=S.packet('A27',[4980,2917][i%2],986110000+j*100+i);s=random.Random(seed).randrange(q[j]['seed_begin'],q[j]['seed_end']);d,p=eng.tables(j,s);assert(d,p)==V.tables(j,s)
   ct=eng.codec(j,s,src['plaintext']);assert eng.codec(j,s,ct,True)==src['plaintext'];assert V.codec(j,s,src['plaintext'])==ct and V.codec(j,s,ct,True)==src['plaintext'];assert V.provenance(src)==1027
   f=V.facts(ct,src);checks.append(f)
  label='SCREEN_READY'if all(f['shifted_copies']==18 for f in checks)else'MAP_POOR'
  # Optimised same-path native price on synthetic packet; no actual inputs.
  z=eng.sweep(j,ct,q[j]['seed_begin']+1234567,q[j]['seed_begin']+1234567+2**18,20)
  ns=z['seconds']/z['seed_count']*1e9;rows.append(dict(id=q[j]['id'],label=label,checks=checks,nanoseconds_per_seed=ns,priced_seeds=z['seed_count'],full_domain_seconds=ns*1e-9*q[j]['seed_count'],pilot_forecast_seconds=ns*1e-9*3*2**24))
  write(R/'SCREEN.json',dict(rows=rows));clock('stage2_hard_checkpoint',proposal=j+1,label=label,ns_per_seed=ns)
 write(R/'PILOT_FREEZE.json',dict(before_pilot=True,window_size=2**24,seeds=dict(source_base=986170000,key_base=986180000,offset_base=986190000,null_base=986195000),code_hashes={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m69_986_*'))},screen_sha256=sha(R/'SCREEN.json')))

def pilot():
 clock('stage2_before_pilot');eng=Native();qs=read(R/'PROPOSALS986.json')['proposals'];results=[];certs=[];seal=[]
 for j in sorted(range(len(qs)),key=lambda j:read(R/'SCREEN.json')['rows'][j]['nanoseconds_per_seed']):
  q=qs[j]
  remaining=2400-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-11-03T20:41:58.402138+00:00')).total_seconds()
  forecast=read(R/'SCREEN.json')['rows'][j]['pilot_forecast_seconds']
  if 1.15*forecast+15>remaining:
   results.append(dict(id=q['id'],proposal=j,label='PILOT_DEFERRED_TIME_LIMIT',forecast_seconds=forecast,stage2_seconds_remaining=remaining,external_blocker='40-minute Stage2 hard time limit; no pilot plants generated for this deferred proposal'));write(R/'PILOT.json',dict(rows=results));continue
  if read(R/'SCREEN.json')['rows'][j]['label']!='SCREEN_READY':continue
  inputs=[]
  for i in range(2):
   src=S.packet('A27',[4980,2917][i],986170000+10*j+i);rng=random.Random(986180000+10*j+i);s=rng.randrange(q['seed_begin'],q['seed_end']);ct=eng.codec(j,s,src['plaintext']);f=V.facts(ct,src);assert f['shifted_copies']==18
   rr=ranges(q,s,2**24,random.Random(986190000+10*j+i).randrange(2**24));name=f'pilot2_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,ranges=rr,proposal=j));write(G/'answers'/f'{name}.json',dict(seed=s,source=src));inputs.append((name,ct,rr))
  name,ct,rr=inputs[0];null,cert=null904(ct,986195000+j,src['pairs']);assert null is not None
  cert2=certificate(ct,null,cert['permutation'],extra_pairs=src['pairs']);assert cert2['label']=='NULL_CERTIFIED',cert2
  certs.append(dict(proposal=j,production=cert,independent=cert2));inputs.append((f'pilot2_{j:02d}_null',null,rr));write(G/'inputs'/f'pilot2_{j:02d}_null.json',dict(ciphertext=null,ranges=rr,proposal=j))
  outputs=[]
  for name,ct,rr in inputs:
   path=G/'outputs'/f'{name}.json';z=eng.run(j,ct,rr,path,seconds=min(900,max(120,forecast*.6)));assert z['complete'],('PILOT_TIME_LIMIT',j);outputs.append(z);seal.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
  write(R/'PILOT_SEAL.json',dict(rows=seal,sealed_before_grading_this_proposal=True,procedural_separation_only=True))
  grades=[]
  for i in range(2):
   ans=read(G/'answers'/f'pilot2_{j:02d}_{i}.json');hits=outputs[i]['hits'];ok=hits==[ans['seed']];grades.append(dict(seed=ans['seed'],hits=hits,exact_unique=ok))
  label='PILOT_PASS'if all(g['exact_unique']for g in grades)and not outputs[2]['hits']else'LOOSE';results.append(dict(id=q['id'],proposal=j,label=label,grades=grades,null_hits=outputs[2]['hits'],seconds=sum(o['seconds']for o in outputs),covered_seeds=sum(sum(b-a for a,b in o['ranges'])for o in outputs)));write(R/'PILOT.json',dict(rows=results));write(R/'PILOT_NULL_CERTIFICATES.json',dict(rows=certs));clock('stage2_pilot2_checkpoint',proposal=j+1,label=label)
 clock('stage2_checkpoint',passed=sum(r['label']=='PILOT_PASS'for r in results))
if __name__=='__main__':stage('stage2_'+sys.argv[1],{'hard':hard,'pilot':pilot}[sys.argv[1]])
