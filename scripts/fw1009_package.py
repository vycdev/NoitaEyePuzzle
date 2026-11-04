"""Materialize offline sharded exact Finnish puzzle menus; never submit a job."""
from fw1009_common import *
from fw1009_menuutil import stream_unique,d1_entry
from fw1009_nulls import generate,certificate
import argparse
BUNDLE=G/'longjob_bundle'

def tagged(e,rank,arm,A,source,rep,kind='real'):
 return dict(e,id=f'{arm}:{rank}',rank=rank,source=source,representation=rep,A=A,kind=kind)
def dependencies():
 pp=[G/'engine27',G/'engine30',G/'null1009.dylib',G/'tables/M61_A4.actions',G/'tables/M61_A4_A27.actions']
 pp+=sorted((ROOT/'scripts').glob('fw1009_*.py'))
 return[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in pp]
def nulls_for(ct,m,A,j):
 out=[]
 for i in range(4):
  seed=1009900000+4*j+i;n,c=generate(ct,seed);assert c['label']=='NULL_CERTIFIED';rng=random.Random(1009200000+10000*j+i);real=rng.sample(m['real'],1000)
  d=[];seen={tuple(e['prefixes'])for e in real}
  for k,e in enumerate(real):
   e1=d1_entry(e,A,1009300000+10000*j+1000*i+k,seen);d.append(e1);seen.add(tuple(e1['prefixes']))
  d2=rng.sample(m['D2'],100)
  assert len({tuple(e['prefixes'])for e in real+d+d2})==2100
  out.append(dict(ct=n,certificate=c,menu=dict(real=real,D1=d,D2=d2),submenu_seed=1009200000+10000*j+i))
 return out

def build():
 clock('stage3_package_before');assert not(R/'EYE_HIT1009.json').exists();BUNDLE.mkdir(exist_ok=True)
 ct=read(G/'EYE_INPUT.json')['ciphertext'];rows=read(OG/'windows_KAL_FI_R1_27.json');en=read(ROOT/'results/marathon72_1002_20261104/generated/windows_KAL_EN_R0_27.json');eit=enumerate(stream_unique(en),1)
 # Natural D2 retains the original1004 ordering and exclusion of first1000.
 for _ in range(1000):next(eit)
 original=read(OG/'reserved_KAL_FI_R1_A27.json')+read(OG/'menu_KAL_FI_R1_A27.json')['real'];shards=[];batch=[];rank=0;count=0;D2total=0;t=time.monotonic();all_real={digest(e['prefixes'])for e in original};decoy_digests=set()
 class Exclusions:
  def __contains__(self,x):return x in all_real or x in decoy_digests
 exclusions=Exclusions()
 def emit(batch,j):
  nonlocal count,D2total
  real=batch;D1=[]
  for e in real:
   d=d1_entry(e,27,1009000000+e['rank'],forbidden_digests=exclusions);D1.append(d);decoy_digests.add(digest(d['prefixes']))
  D2=[]
  while len(D2)<math.ceil(len(real)/10):
   rr,e=next(eit);sig=digest(e['prefixes'])
   if sig in all_real or sig in decoy_digests:continue
   D2.append(tagged(e,rr,'D2_LONG_R1',27,'KAL_EN','R0','D2'));decoy_digests.add(sig)
  m=dict(real=real,D1=D1,D2=D2);path=BUNDLE/f'shard_{j:03d}.json';oldspec=next((s for s in shards if s['id']==f'r1_{j:03d}'),None)
  data=dict(ct=ct,menu=m,nulls=nulls_for(ct,m,27,j),frozen_gate_sha256=sha(OLD/'GATE1004.json'),nulls_first=True)
  write(path,data);spec=dict(id=f'r1_{j:03d}',arm='KAL_FI_R1_A27',A=27,path=str(path.relative_to(ROOT)),sha256=sha(path),ranks=[real[0]['rank'],real[-1]['rank']],real=len(real),D1=len(D1),D2=len(D2),null_calls=8400,eye_calls=sum(map(len,m.values())),total_calls=8400+sum(map(len,m.values())))
  shards.append(spec);count+=len(real);D2total+=len(D2);write(R/'PACKAGE_BUILD1009.json',dict(shards=shards,real=count,D2=D2total,seconds=time.monotonic()-t,complete=False));print('PACKAGE_SHARD',spec['id'],spec['ranks'],spec['total_calls'],flush=True)
 for rank,e in enumerate(stream_unique(rows),1):
  if rank<=9233:
   assert e['prefixes']==original[rank-1]['prefixes']and e['lines']==original[rank-1]['lines'];continue
  all_real.add(digest(e['prefixes']));batch.append(tagged(e,rank,'KAL_FI_R1_A27',27,'KAL_FI','R1'))
  if len(batch)==20000:emit(batch,len(shards));batch=[]
 if batch:emit(batch,len(shards))
 assert rank==831600 and count==822367 and D2total==82237 and len(all_real)==831600 and len(decoy_digests)==count+D2total;assert all_real.isdisjoint(decoy_digests),'Decoys overlap a future real entry; regenerate before any long-job outputs'
 # Any explicitly frozen but unrun Kanteletar addendum is included unchanged.
 remaining=[]
 if(R/'KANTELETAR_ADDENDUM1009.json').exists():
  d=read(R/'KANTELETAR_ADDENDUM1009.json');res=d.get('result',{});done=read(G/'COMPLETE_KANTELETAR_REMAINDER.json')if(G/'COMPLETE_KANTELETAR_REMAINDER.json').exists()else[]
  if res.get('label')!='EYE_EMPTY':
   assert not any(x['cap']or x['hits']for x in done),'Finalcap cannot be silently restarted'
   m=read(ROOT/d['menu_path']);completed={(x['kind'],x['index'])for x in done};m={k:[e for i,e in enumerate(v)if(k,i)not in completed]for k,v in m.items()};path=BUNDLE/'kanteletar_remainder.json';write(path,dict(ct=ct,menu=m,nulls=[],inherited_certified_nulls=d['completed_nulls'],nulls_first=True));spec=dict(id='kanteletar_remainder',A=30,path=str(path.relative_to(ROOT)),sha256=sha(path),real=len(m['real']),D1=len(m['D1']),D2=len(m['D2']),null_calls=0,eye_calls=sum(map(len,m.values())),total_calls=sum(map(len,m.values())));shards.append(spec);remaining.append(spec)
 deps=dependencies();bundle=dict(version=1,synthetic_only=False,shards=shards,dependencies=deps,engines={'27':str((G/'engine27').relative_to(ROOT)),'30':str((G/'engine30').relative_to(ROOT))},tables={'27':str((G/'tables/M61_A4_A27.actions').relative_to(ROOT)),'30':str((G/'tables/M61_A4.actions').relative_to(ROOT))},stop_rule='Any legal actual/null/decoy key is independently reencrypted, stored verbatim, all active own children stopped; no more Eye calls. A null/decoy hit means looseconsumer. Any unresolved600secondcap blocks only its shard asUNKNOWN.',cap_rule_sha256=sha(OLD/'CAPS1004.json'),gate_sha256=sha(OLD/'GATE1004.json'),before_longjob_outputs=True)
 bp=G/'LONGJOB_BUNDLE1009.json';write(bp,bundle)
 calls=sum(s['total_calls']for s in shards);measure=[json.loads(x)for x in(G/'calls1009.jsonl').read_text().splitlines()if x];eye=[x for x in measure if x['name'].startswith('EYE')and x['cap_seconds']==60];price=sum(x['controller_join_upper_seconds']for x in eye)/len(eye)
 clocks=[json.loads(x)for x in(R/'CLOCK1009.jsonl').read_text().splitlines()];begin=next(x['awake_seconds']for x in clocks if x['stage']=='stage1_before');end=next(x['awake_seconds']for x in clocks if x['stage']=='stage1_checkpoint');e2e=(end-begin)/47454;price=max(price,e2e)
 estimate=calls*price/3600;command=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/fw1009_longrun.py','--resume','--bundle',str(bp.relative_to(ROOT)),'--workdir',str((G/'longjob_execution').relative_to(ROOT))]
 request=dict(name='finnish_r1_a27_1009',step=1009,command=command,max_hours=44,workers=2,submitted=False,submission_authorized=False,awaiting='Lane 3 collects joint_long_964, then receives separate submission direction',purpose='Complete the original 1004 Finnish Kalevala R1/A27 crib remainder with matched nulls and decoys; any legal key decodes all nine bodies.',bundle_sha256=sha(bp),menu_origin='Original 1004 line-start menu, not the new word-start tier C tuples',frozen_menu_metadata_sha256=sha(OLD/'MENU1004.json'),frozen_input_pins_sha256=sha(R/'INPUTS1009.json'),real=count,D1=count,D2=D2total,shards=len(shards),null_calls=sum(s['null_calls']for s in shards),eye_calls=sum(s['eye_calls']for s in shards),total_calls=calls,measured_seconds_per_call=price,stage1_end_to_end_seconds_per_call=e2e,estimated_single_worker_hours=estimate,estimated_two_worker_hours=estimate/2,price_limit='Maximum of observed mean process-join cost and stage1 end-to-end cost; rare 60/600-second calls are not bounded by this estimate. The 44-hour runner cap leaves unfinished shards UNKNOWN and resumable.',split_proposal=None if estimate/2<=44 else'Twoofflinebundlesofalternatingshards,eachunder44hestimatedwith2workers',seeds='1009xxxxxx;null1009900000+4*shard+i;D1 1009000000+rank',offline=True,all_decoys_disjoint_from_full_real_menu=True,checkpoint='Every completed physical and logical call; interrupted attempts are separate. Atomic PROGRESS at least every 30 seconds; completed shards sealed by SHA256.',remainders=remaining)
 write(R/'REQUEST_DRAFT_1009.json',request);write(R/'PACKAGE_BUILD1009.json',dict(shards=shards,real=count,D2=D2total,seconds=time.monotonic()-t,complete=True));clock('stage3_package_checkpoint',shards=len(shards),total_calls=calls,price_seconds=price,two_worker_hours=estimate/2)

def toy_prepare():
 clock('longjob_toy_prepare_before');p=G/'toy_bundle';p.mkdir(exist_ok=True);arm='KAL_FI_R1_A27';truth=read(OG/'answers'/f'GATE_{arm}_0.json');pt=truth['text'];m=read(OG/f'GATE_menu_{arm}_0.json');shards=[]
 from fw1009_models import encode,catalog
 from fw1009_physical import encrypt
 seals=[]
 for j in range(2):
  seed=1009800000+j;rng=random.Random(seed);dom=next(s['domains']for s in catalog(27)if s['id']=='M61_A4');w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);ct=encode('M61_A4',w,q,pt,27);assert encrypt('M61_A4',w,q,pt,27)==ct;n,c=generate(ct,1009850000+j);assert c['label']=='NULL_CERTIFIED'
  path=p/f'toy_{j}.json';small={k:v[:25]for k,v in m.items()};write(path,dict(ct=ct,menu=m,nulls=[dict(ct=n,certificate=c,menu=small)],expected_text_sha256=digest(pt),expected_entry=m['real'][truth['hidden']]['id']));shards.append(dict(id=f'toy_{j}',A=27,path=str(path.relative_to(ROOT)),sha256=sha(path),total_calls=sum(map(len,m.values()))+75));seals.append(dict(shard=j,key_seed=seed,null_seed=1009850000+j,input_sha256=sha(path),planted_text_sha256=digest(pt),expected_positive_keys=1))
 bundle=dict(synthetic_only=True,shards=shards,dependencies=dependencies(),engines={'27':str((G/'engine27').relative_to(ROOT))},tables={'27':str((G/'tables/M61_A4_A27.actions').relative_to(ROOT))});write(G/'TOY_BUNDLE1009.json',bundle);write(R/'TOY_INPUT_SEAL1009.json',dict(synthetic_only=True,plants=seals,before_solver=True));clock('longjob_toy_prepare_checkpoint',shards=2,calls=4350)
if __name__=='__main__':{'build':build,'toy':toy_prepare}[sys.argv[1]]()
