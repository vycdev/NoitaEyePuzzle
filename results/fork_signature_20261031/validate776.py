print('776_VALIDATOR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
from reduce776 import *
from fastlow776 import FastServer
clock('validation_before');start=time.monotonic();pro=load(P/'PROTOCOL.json');bb=books();allocation=load(P/'MAIN_ALLOCATION.json');empty=G/'empty_rebuild';empty.mkdir(exist_ok=True);summary={};receipts=[];hitcounts={};replay=[]
for mi,m in enumerate(PRIMARY):
 clock('validate_primary_before',machine=m);folder=G/'main'/m;metadata=load(folder/'metadata.json');assert len(metadata)==4096;draws=allocation['primary_draws_per_key'][m];keys=list(rows(folder/'keys.jsonl'));assert len(keys)==4096;res={}
 for maski in range(2):
  mask='MASK'+str(maski+1);a=np.load(folder/(mask+'.npy'));assert a.shape==(4096,len(pro['menus'][maski]),len(pro['masks'][maski]['runs']));assert np.all(a[:, :,1:]<=a[:,:,:-1])and np.all(a<=draws)
  v=selected(a,pro['menus'][maski],draws,metadata,776500000+mi*2+maski);res[mask]=v;old=load(folder/'cell_result.json')[mask];assert canon(v)==canon(old)
  source=load(P/(m+'_'+mask+'_ALL_S.json'));assert len(source['rows'])==len(pro['menus'][maski]);rr=[];idx=list(range(1,4096,2))
  # Independent reducer traverses one setting and key at a time from saved integer counts.
  for si,S in enumerate(pro['menus'][maski]):
   hh=[int(a[i,si,-1])for i in idx];h=sum(hh);prefix=[sum(int(a[i,si,j])for i in idx)for j in range(a.shape[2])];lang=[]
   for l in ['en','fi']:
    ii=[i for i in idx if metadata[i]['language']==l];lang.append([l,sum(int(a[i,si,-1])for i in ii),len(ii)*draws,len(ii)])
   top=sum(sorted(hh,reverse=True)[:math.ceil(.01*len(hh))]);rr.append([S,sum(int(a[i,si,-1])for i in range(0,4096,2)),h,len(idx)*draws,len(idx),h/(len(idx)*draws),prefix,top/h if h else None,lang])
  rebuilt=dict(machine=m,mask=mask,columns=source['columns'],rows=rr);assert canon(rebuilt)==canon(source);compact(m+'_'+mask+'_ALL_S.json',rebuilt,empty)
 summary[m]=res;seen=collections.Counter();hh=0
 for q in rows(folder/'hits.jsonl'):
  assert q['object_hash']==digest({k:v for k,v in q.items()if k!='object_hash'});ki=q['index'];maski=q['mask']-1;n=Native(keys[ki]['key']);assert digest(n.k)==q['key_hash'];ca=n.reference759(q['left']);cb=n.reference759(q['right']);assert scan(ca,cb,pro['masks'][maski])[0];assert ca==inverse(n,q['left'])and cb==inverse(n,q['right']);seen[maski,q['S_index']]+=1;hh+=1
 for maski in range(2):
  a=np.load(folder/('MASK'+str(maski+1)+'.npy'));assert all(seen[maski,si]==int(a[:,si,-1].sum())for si in range(a.shape[1]))
 hitcounts[m]=hh
 # Regenerate eight balanced trials, including keys from the original factory/accepted original LOW objects.
 regen=G/'replay'/m;regen.mkdir(parents=True,exist_ok=True)
 if m!='K0_LOW':
  job=load(folder/'key_jobs.json');job['n']=8;save('jobs.json',job,regen);child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'keys',str(regen/'jobs.json'),str(regen/'keys.jsonl')],'replay_keys_'+m);rk=list(rows(regen/'keys.jsonl'))
 else:
  assert all(q['key']['predicted_total']<150 and q['key']['accepted_key_trial']==751000000000+q['trial']*10000+q['key']['draws']-1 for q in keys)
  job=dict(n=8,base=keys[0]['trial'],machine='K0_LOW');save('jobs.json',job,regen);child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'keys',str(regen/'jobs.json'),str(regen/'keys.jsonl')],'replay_keys_'+m);rk=list(rows(regen/'keys.jsonl'))
 objects=list(itertools.islice(rows(folder/'objects.jsonl'),8));assert len(objects)==len(rk)==8
 for i,q in enumerate(rk):
  assert digest(q)==digest(keys[i]);n=Native(q['key']);obj=objects[i];assert digest(q['key'])==obj['key_hash'];record=dict(machine=m,index=i,trial=q['trial'],key_hash=obj['key_hash'],objects=[])
  for maski in range(2):
   c,h,_=n.census(bb[q['book_index']],pro['masks'][maski],pro['menus'][maski],obj['seed'][maski],draws,0);assert digest(c.tolist())==obj['MASK'+str(maski+1)];record['objects'].append(digest(c.tolist()))
  replay.append(record)
 receipts.append(dict(machine=m,keys=4096,exact_hits_reencrypted_and_rescanned=hh,all_setting_tables_rebuilt=True))
summary['LR']=likelihood(summary);out=clean_summary(summary);assert canon(out)==canon(load(P/'PRIMARY_TABLES.json'));save('PRIMARY_TABLES.json',out,empty)
# The finalizer reads the sealed live ledger; this is the actual final renderer, rebuilt in empty storage.
s=state();s['repairs']=load(P/'REPAIRS.json');seal(s);label=finalizer(out);label2=finalizer(out,empty);assert label==label2 and canon(load(P/'FINAL_LABEL.json'))==canon(load(empty/'FINAL_LABEL.json'))and(P/'FINAL_RENDER.txt').read_text()==(empty/'FINAL_RENDER.txt').read_text()
save('VALIDATION.json',dict(status='PASS',seconds=time.monotonic()-start,primary=receipts,object_replays=replay,all_exact_primary_hits=hitcounts,repairs={k:len(v)for k,v in s['repairs'].items()},STARTUP_STALL_rows=list(rows(P/'STARTUP_STALLS.jsonl'))if(P/'STARTUP_STALLS.jsonl').exists()else[],label=label));save('ALL_VERDICT_TABLES_REBUILD.json',dict(status='PASS',empty_directory=str(empty.relative_to(ROOT)),row_counts_asserted_first=True,canonical_primary_summary=True,all_primary_per_S_tables=True,finalizer=True,renderer=True));save('VALIDATION_CHECKPOINT.json',dict(status='DONE',clock=clock('validation_checkpoint')))
