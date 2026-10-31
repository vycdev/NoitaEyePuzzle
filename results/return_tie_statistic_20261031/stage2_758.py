import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
from place_fast752 import fast_filter as native_filter

def source_for(trial,family,w):
 if family=='STRICT_R0':return source756.strict_source(trial)
 wanted=relocate(V.S.getplan(w)['sites'],family,rng('placement',trial,w,family));selected,lost=native_filter(wanted)
 name=family+'_'+str(trial);plan=dict(w=w,placement=name,sites=selected,wanted=len(wanted),realized=len(selected),inside32=sum(t-fork(i,j)<=32 for i,j,t in selected),lost=lost,lost_fraction=len(lost)/len(wanted),status='FEASIBLE')
 V.S.PLANS.append(plan)
 try:b=V.S.generate(trial,w,name)
 finally:V.S.PLANS.pop()
 b['plan758']=dict(family=family,wanted=len(wanted),lost=len(lost));return b

def source_jobs():
 for t in V.balanced(758100000,256):
  yield dict(trial=t,family='STRICT_R0',w='R0',machines=['FRAME_PRODUCT_c32','K0','R_6_3'])
  for fam in('BIN','SHIFT'):
   yield dict(trial=t,family=fam,w=0,machines=['FRAME_PRODUCT_c32'])
   yield dict(trial=t,family=fam,w=1,machines=['K0','R_6_3'])

def main():
 assert load(P/'STAGE1_CHECKPOINT.json')['status']=='PASS';assert load(P/'PRE_FRESH_INDEPENDENT.json')['status']=='PASS';assert all(x['status']=='DONE'for x in load(P/'CONTROL_CHECKLIST.json')['items'].values())
 t0=time.monotonic();clock('stage2_before');d=G/'fresh';d.mkdir(exist_ok=False);n=0
 save('PRE_FRESH_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),allocation_sha=sha(P/'ALLOCATION.json'),protocol_sha=sha(P/'PROTOCOL.json'),checklist_sha=sha(P/'CONTROL_CHECKLIST.json'),code={q.name:sha(q)for q in P.glob('*.py')},controls_sha=sha(P/'CONTROL_STATE_SEAL.json'),first_fresh_block_not_generated=True))
 with(d/'sources.jsonl').open('w')as f:
  for q in source_jobs():
   b=source_for(q['trial'],q['family'],q['w']);assert b['language']==('en'if q['trial']%9<3 else'fi')
   z=dict(**q,stage='fresh758',null=False,cell_prefix=q['family']+'_w'+str(q['w'])+'__',source=b);f.write(json.dumps(z,separators=(',',':'))+'\n');n+=1
   if n%64==0:print(json.dumps(dict(sources=n,seconds=time.monotonic()-t0)),flush=True)
   assert time.monotonic()-t0<1900,'Stage2 source cap'
 clock('stage2_sources_checkpoint')
 with(d/'worker.log').open('w')as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker750.cjs'),str(d/'sources.jsonl'),str(d/'packets.jsonl'),str(min(RESEARCH_END,time.time()+max(1,2050-(time.monotonic()-t0))))],stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True,timeout=max(1,2050-(time.monotonic()-t0)))
 cells=collections.defaultdict(list);chars=0
 with(d/'rows.jsonl').open('w')as f:
  for p in stream(d/'packets.jsonl'):
   fam=p['id'].split('_w')[0];cell=f'fresh/{p["machine"]}/{fam}/w{p["w"]}';z=row(p,cell,fam,'fresh');f.write(json.dumps(z,separators=(',',':'))+'\n');cells[cell].append(z);chars+=verify(p)
 assert len(cells)==9 and all(len(v)==256 for v in cells.values());tab={k:summarize(v)for k,v in cells.items()}
 save('MATCHED_CELLS.json',dict(cells=tab,bands=load(P/'ALLOCATION.json')['bands'],realized={k:dict(n=len([r for r in v if load(P/'ALLOCATION.json')['bands'][r['machine']][0]<=r['events']<=load(P/'ALLOCATION.json')['bands'][r['machine']][1]]),low=sum(r['t']<=.35 and load(P/'ALLOCATION.json')['bands'][r['machine']][0]<=r['events']<=load(P/'ALLOCATION.json')['bands'][r['machine']][1]for r in v),high=sum(r['t']>=.60 and load(P/'ALLOCATION.json')['bands'][r['machine']][0]<=r['events']<=load(P/'ALLOCATION.json')['bands'][r['machine']][1]for r in v))for k,v in cells.items()},physical_characters=chars))
 weak=not any(r['t']<=.35 and r['events']>=40 for v in cells.values()for r in v)
 checkpoint('stage2',t0,status='PASS',sources=n,packets=sum(map(len,cells.values())),physical_characters=chars,early_stop='STAT_WEAK_NO_MATCHED_CONTROL'if weak else None)
if __name__=='__main__':main()
