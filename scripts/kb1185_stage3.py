from kb1185_nulls import *
from kb1185_cpcontrols import run
from concurrent.futures import ThreadPoolExecutor,as_completed

def freeze():
 clock('stage3_freeze_before');assert read(R/'CP_CONTROLS1185.json')['status']=='PASS'
 assert read(R/'STAGE2_DISPOSITION1185.json')['Eye_decode']=='NOT_RUN_UNGATED'
 paths=['scripts/kb1185_cp.py','scripts/kb1185_cpcontrols.py','scripts/kb1185_stage3.py','scripts/kb1185_nulls.py','scripts/kb1185_model.py','scripts/kb1185_limit.py','scripts/rt1065_native.cpp','scripts/cm1164_inputs.py','scripts/sd1151_common.py','scripts/rt1065_screen.py']
 write(R/'FREEZE1185.json',dict(before_Eye_access=True,hosts=[recipe(n,3) for n in ('TOPDECK','BANK1')],model='1106 K3 ordered actions, hidden27letter map and shared83permutation naming, body resets, no cribs or supplied components.',engine='Exact sparse CP-SAT existence circuit, single thread, language model off. Every returned witness independently scalar replayed. Not a language decode.',cap_seconds=60,raised_cap_seconds=120,per_packet_search_budget_seconds=480,workers=2,memory_per_child=6*1024**3,framing='933/959: drop original marker only, retain conventional15header cells, lengths98,102,117,101,136,123,118,119,113, local reset0.',input_allowlist=['data/derived/messages.json'],raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256=PACKET_SHA,raw_reads=1,controls=dict(iid_seeds=list(range(1185600000,1185600006)),opening_conditioned_seeds=list(range(1185600100,1185600106)),parent_null_seeds=list(range(1185300000,1185300004)),iid='Independent uniform83glyph cells; lengths only matched. Adjacent doubles intentionally permitted. Known no-double difference limits interpretation.',opening='1164 random_packet(conditioned=True): exactly36opening forks and49cell E1/W1mask, no adjacent doubles; copies=[]; independent uniform legal root colors.',parent='1164 parent_null /1084strict4cellblockkernel: lock original detected spans/borders, first49E1/W1, allforkboundaries; preserve perbodyhistograms, actual49mask, no doubles, >=30changes and nonrenaming;10000attemptcap. No plaintext exclusion.'),first_death='horizon d retains first min(d,length) cells of every body. Monotone exact feasibility. First query d=1, then d=49 (the declared opening horizon), then bisection toward the nearest unresolved ceiling. After a capped60s call, rerun at120s before continuing. UNKNOWN reduces next probe ceiling only, never the UNSAT upper bound. Search stops before a new60+120pair cannot fit480s perpacket, or exact adjacent SAT/UNSAT bounds. Report original total cells at both bounds and unresolved intervals.',rank='Ascending first-death depth; tied intervals retain all possible ranks. Report Eye rank among12controls+Eye and separately among4parentnulls+Eye. No p-value or exchangeability claim.',labels='SURVIVAL_EXCESS iff Eye death lower bound exceeds every control upper bound; EARLY_DEATH_EXCESS iff Eye upper bound below every control lower bound; NO_EXCESS only if all death bounds exact and neither separation; otherwise UNKNOWN_CAPPED.',prior_information='All nine published bodies, opening forks,49mask,noadjacentdoubles,83range and historical model designs were exposed. No new held-out Eye prediction. This is a calibration of exact legality only.',Eye_decode='NOT_RUN_UNGATED; this freeze grants language-free existence access only.',code=[pin(p) for p in paths]))
 checkpoint('stage3 push FREEZE1185 before Eye legality access')
 # Verify the exact frozen bytes are on the pushed branch before input access.
 rel=str((R/'FREEZE1185.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'FREEZE1185.json').read_bytes()
 write(R/'FREEZE_PUSH_RECEIPT1185.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),pushed=True,freeze=pin(R/'FREEZE1185.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))

def prepare():
 clock('stage3_input_before');freezeinfo=read(R/'FREEZE1185.json');assert read(R/'FREEZE_PUSH_RECEIPT1185.json')['pushed'];assert not (R/'EYE_INPUT_RECEIPT1185.json').exists()
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==freezeinfo['raw_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names];assert list(map(len,ct))==L
 ip=G/'inputs/EYE_INPUT1185.json';write(ip,dict(ciphertext=ct));assert pin(ip)['sha256']==PACKET_SHA
 write(R/'EYE_INPUT_RECEIPT1185.json',dict(source='data/derived/messages.json',raw_reads=1,authenticated=True,packet=pin(ip),metadata=structural(ct),permission='PushedFREEZE1185 exact existence screen; no decoder/gate release.'))
 rows=[dict(kind='Eye',case=0,input=pin(ip))]
 for kind,base,conditioned in [('iid',1185600000,False),('opening',1185600100,True)]:
  for i in range(6):
   seed=base+i;child=random_packet(seed,conditioned);p=G/f'inputs/{kind}_{i}.json';write(p,dict(ciphertext=child));rows.append(dict(kind=kind,case=i,seed=seed,input=pin(p),metadata=structural(child)))
 for i in range(4):
  seed=1185300000+i;child=parent_null(ct,seed);p=G/f'inputs/parent_{i}.json';write(p,child)
  assert child['status']=='PASS',child
  rows.append(dict(kind='parent',case=i,seed=seed,input=pin(p),certificate=child['certificate'],metadata=structural(child['ciphertext'])))
 write(R/'LEGALITY_INPUT_SEAL1185.json',dict(rows=rows,before_calls=True));return rows

def search(host,row):
 m=recipe(host,3);ct=read(ROOT/row['input']['path'])['ciphertext'];begin=time.monotonic();lo=0;hi=137;unknown=[];calls=[];serial=0;full=False
 def query(d):
  nonlocal serial
  last=None
  for cap in (60,120):
   tag=f'legal_{host}_{row["kind"]}{row["case"]}_d{d}_c{cap}'
   oo,c=run(m,[r[:d] for r in ct],tag,cap);c.update(cap=cap,depth=d);calls.append(c);serial+=1;last=oo['status']
   if last!='UNKNOWN':break
  return last
 status=query(1)
 if status=='SAT':lo=1
 elif status=='UNSAT':hi=1
 else:unknown.append(1)
 if hi!=1:
  status=query(49)
  if status=='SAT':lo=49
  elif status=='UNSAT':hi=49
  else:unknown.append(49)
 while not full and hi-lo>1 and time.monotonic()-begin+188<480:
  ceiling=min([u for u in unknown if u>lo]+[hi]);mid=(lo+ceiling)//2
  if mid<=lo:break
  status=query(mid)
  if status=='SAT':lo=mid;full=(lo==136)
  elif status=='UNSAT':hi=mid
  else:unknown.append(mid)
 elapsed=time.monotonic()-begin
 out=dict(host=host,kind=row['kind'],case=row['case'],seconds=elapsed,last_SAT_depth=lo,first_proven_UNSAT_depth=hi if hi<137 else None,death_interval=[lo+1,hi],exact=(hi-lo==1),full_survival=full,UNKNOWN_depths=unknown,total_cells_at_last_SAT=sum(min(lo,n) for n in L),total_cells_at_first_UNSAT=sum(min(hi,n) for n in L) if hi<137 else None,calls=calls,language_model_off=True,decode=False)
 write(G/f'outputs/first_death_{host}_{row["kind"]}{row["case"]}.json',out);return out

def compare(rows,host,kinds):
 selected=[r for r in rows if r['host']==host and (r['kind'] in kinds or r['kind']=='Eye')];eye=next(r for r in selected if r['kind']=='Eye');controls=[r for r in selected if r['kind']!='Eye'];a,b=eye['death_interval'];intervals=[r['death_interval'] for r in controls]
 if all(a>d for c,d in intervals):label='SURVIVAL_EXCESS'
 elif all(b<c for c,d in intervals):label='EARLY_DEATH_EXCESS'
 elif all(r['exact'] for r in selected):label='NO_EXCESS'
 else:label='UNKNOWN_CAPPED'
 return dict(host=host,control_kinds=kinds,label=label,Eye_death_interval=[a,b],ascending_rank_interval=[1+sum(d<a for c,d in intervals),1+sum(c<=b for c,d in intervals)],denominator=len(selected),capped_packets=sum(bool(r['UNKNOWN_depths']) for r in selected),scope='Bounds, including exact-death ties; no likelihood or language-recovery claim.')
def main():
 freeze();rows=prepare();clock('stage3_calls_before',packets=len(rows),hosts=2);done=[]
 jobs=[(host,row) for host in ('TOPDECK','BANK1') for row in rows]
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(search,*j) for j in jobs]
  for f in as_completed(fs):
   done.append(f.result());write(R/'LEGALITY1185.json',dict(rows=done,complete=len(done)==len(jobs)));r=done[-1];print('LEGALITY_RESULT',json.dumps({k:r[k] for k in ('host','kind','case','death_interval','UNKNOWN_depths')}),flush=True)
 comparisons=[compare(done,h,k) for h in ('TOPDECK','BANK1') for k in (['iid','opening'],['parent'],['iid','opening','parent'])]
 write(R/'EYE_VERDICT1185.json',dict(Eye_decode='NOT_RUN_UNGATED',readable_Eye_text=False,comparisons=comparisons,gate='NOT_RUN_UNPOWERED',legality_witness_is_not_decode=True));clock('stage3_complete');checkpoint('stage3 exact Eye and matched-control first-death intervals')
if __name__=='__main__':main()
