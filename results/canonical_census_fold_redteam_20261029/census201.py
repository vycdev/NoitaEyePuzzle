import json,hashlib,subprocess,time,collections,sys,datetime,os
from pathlib import Path
from score201 import score,physical,lag_second,marginal_second
from verifier201 import verify_row,mismatch
from aggregate201 import aggregate
from export201 import export,sanitize
R=Path(__file__).parent;G=R/'generated';G.mkdir(exist_ok=True)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T16:55:19+00:00');elapsed=(now-start).total_seconds()
 print(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,**kw)),flush=True)
 with (R/'CLOCK_CONTINUED.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,**kw))+'\n')
 if elapsed>9600:raise RuntimeError('delivery reserve reached')
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def verify_pins(rehearsal=False):
 p=json.loads((R/'ALLOWLIST.json').read_text())
 for x in p:
  if not Path(x['path']).is_file() or digest(x['path'])!=x['sha256']:raise RuntimeError('pin mismatch '+x['path'])
 if rehearsal:return
 for line in (R/'FORMAL_SEAL.sha256').read_text().splitlines():
  sha,path=line.split('  ',1)
  if digest(path)!=sha:raise RuntimeError('code pin mismatch '+path)
def cid(source,stage,arm,control):return '|'.join([source,stage,arm,'none' if control is None else 'shuffle' if control else 'original'])
def ID(q):return(q['id'],q.get('control'),q['trial'])
scorefields=['flatness','b','bc','T_b','T_bc','EW_b','C6','doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint','S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','D66','marginals']
def main():
 rehearsal='--rehearsal' in sys.argv
 clock('before_rehearsal' if rehearsal else 'before_census');verify_pins(rehearsal);inv=json.loads(Path('results/canonical_saved_card_census_20261029/COHORT_INVENTORY.json').read_text());meta={x['cohort']:x for x in inv}
 sources=[('tc_late_onset','confirm'),('tc_be3_redteam','confirm'),('tc_leak_m_screen','screen'),('marathon13','screen'),('marathon13','confirm'),('tb3_fresh_shape_marginals','main')]
 pins=json.loads((R/'ALLOWLIST.json').read_text());paths=[x['path'] for x in pins if x['path'].endswith('packets.jsonl')]
 shape_path=next(x['path'] for x in pins if x['path'].endswith('saved_shape_scores.jsonl'));shape140={ID(json.loads(line)):json.loads(line) for line in open(shape_path)};shape_checks=0
 groups=collections.defaultdict(list);seen=set();physical_done=set();missing=collections.Counter();counts=collections.Counter();max_error=0.;reused=collections.defaultdict(list);rows=0;start=time.monotonic()
 chosen={(x['file'],x['id'],x['control'],x['trial']) for x in json.loads((R/'PREPARATION_PARTIAL.json').read_text())['pilot']} if rehearsal else None
 out=(G/('REHEARSAL_ROWS.jsonl' if rehearsal else 'ROWS.jsonl')).open('w')
 try:
  for source,phase in sources:
   path=next(p for p in paths if '/'+source+'_20261029/' in p and p.endswith('/'+phase+'_packets.jsonl'));sp=path.replace('packets.jsonl','scores.jsonl');saved={}
   for line in open(sp):
    s=json.loads(line);key=ID(s)
    if key in saved:raise ValueError(('duplicate score',key))
    saved[key]=s
   batch=[]
   def process(batch):
    nonlocal rows,max_error,shape_checks
    data=''.join(json.dumps(q,separators=(',',':'))+'\n' for q in batch)
    p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R/'detect201.cjs')],input=data,text=True,capture_output=True,check=True)
    detected=[json.loads(x) for x in p.stdout.splitlines()]
    if len(detected)!=len(batch):raise ValueError('detector incomplete')
    for q,d in zip(batch,detected):
     stage='fresh' if phase=='main' else phase;key=cid(source,stage,q['id'],q.get('control'))
     if key not in meta:raise ValueError(('unknown cohort',key))
     uid=key+'|'+str(q['trial']);s=saved[ID(q)]
     if uid in seen or q['trial'] not in meta[key]['trials'] or q['book']!=s['book'] or q['language']!=s['language']:raise ValueError(('identity',uid))
     seen.add(uid);v=score(q['S'],d['H']);selected={}
     for name in scorefields:
      old='shape' if name=='D66' and 'shape' in s else name
      if old in s:selected[name]=s[old];counts[name]+=1
      else:missing[name]+=1
     errors=verify_row(q,d['H'],v,selected)
     if source=='tc_late_onset':
      errors+=mismatch(v['D66'],shape140[ID(q)]['shape'],'step140/shape');shape_checks+=1
     if errors:
      try:decoded=physical(q)==q['pt']
      except Exception as ex:decoded=repr(ex)
      (R/'DISCREPANCY_WITNESS.json').write_text(json.dumps({'uid':uid,'errors':errors[:50],'physical':decoded},indent=2)+'\n');raise RuntimeError('post-seal mismatch '+uid)
     for name in selected:
      a=v[name];b=selected[name]
      if isinstance(a,float) and isinstance(b,(int,float)):max_error=max(max_error,abs(a-b))
     if key not in physical_done:
      co,op=lag_second(q['S']); spans=((0,4),(4,8),(8,16),(16,32)); bins=[sum(co[a:b]) for a,b in spans]; opportunities=[sum(op[a:b]) for a,b in spans]
      if physical(q)!=q['pt'] or (co,op)!=(v['lag_counts'],v['opportunities']) or mismatch(marginal_second(bins,opportunities),v['marginals'],'second_marginal'):raise RuntimeError('physical/second lag/marginal mismatch '+uid)
      physical_done.add(key)
     keydata={k:q['key'][k] for k in ['id','deck','read','actions','fast'] if k in q['key']};keyhash=hashlib.sha256(json.dumps(keydata,sort_keys=True,separators=(',',':')).encode()).hexdigest();plainhash=hashlib.sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()
     for typ,h in [('key',keyhash),('plaintext',plainhash),('baseline',q.get('baseline_source_hash'))]:
      if h is not None:reused[(typ,h)].append(uid)
     item={'uid':uid,'cohort':key,'trial':q['trial'],'language':q['language'],'book':q['book'],'key_hash':q.get('key_hash'),'source_hash':q.get('source_hash'),'semantic_key_sha256':keyhash,'plaintext_sha256':plainhash,'baseline_source_hash':q.get('baseline_source_hash'),'score':v}
     out.write(json.dumps(sanitize(item),separators=(',',':'),allow_nan=False)+'\n');groups[key].append(v);rows+=1
   for line in open(path):
    item=json.loads(line)
    if rehearsal and (path,item['id'],item.get('control'),item['trial']) not in chosen:continue
    batch.append(item)
    if len(batch)==32:process(batch);batch=[]
   if batch:process(batch)
   clock('source_complete',source=source,phase=phase,rows=rows)
 finally:out.close()
 if rows!=(38 if rehearsal else 3200) or len(groups)!=19 or len(physical_done)!=19:raise RuntimeError(('incomplete cohort coverage',rows,len(groups),len(physical_done)))
 for key,m in meta.items():
  if len(groups[key])!=(2 if rehearsal else m['n']):raise RuntimeError(('cohort size',key,len(groups[key]),m['n']))
 tables={key:aggregate(group,meta[key]['step']) for key,group in groups.items()}
 reuse={typ: {'groups':sum(len(v)>1 for (t,h),v in reused.items() if t==typ),'rows':sum(len(v) for (t,h),v in reused.items() if t==typ and len(v)>1)} for typ in ['key','plaintext','baseline']}
 result={'records':rows,'cohorts':len(groups),'seconds':time.monotonic()-start,'physical_cohorts':len(physical_done),'shape140_checked':shape_checks,'score_fields_compared':dict(counts),'score_fields_missing':dict(missing),'max_scalar_error':max_error,'reuse':reuse}
 export(G/('rehearsal_run' if rehearsal else 'full'),{'cohorts.json':tables,'summary.json':result},[],[])
 if rehearsal:
  clock('rehearsal_checkpoint',**result);return
 (R/'CENSUS_SEAL.sha256').write_text(''.join(digest(p)+'  '+str(p)+'\n' for p in [G/'ROWS.jsonl',G/'full/cohorts.json',G/'full/summary.json',G/'full/MANIFEST.json']))
 clock('census_sealed',**result)
if __name__=='__main__':main()
