"""Finite scaling pilot: task-owned unit layers, strict timed/reaped children."""
from sc1289_common import *
from concurrent.futures import ThreadPoolExecutor
STAGE_LIMIT=4500

def target_call(tag,p,cap=900):
 elapsed=clock('layer_'+tag,True);assert 12600-elapsed>cap+300
 ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log')
 write(ip,dict(p,cap=cap));tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
 with log.open('w') as f:child=subprocess.Popen([PY,'-B','scripts/sc1289_layer.py',str(ip),str(op)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
 event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
 reason=None
 try:
  try:rc=child.wait(timeout=cap)
  except subprocess.TimeoutExpired:reason='STRICT_LAYER_CHILD_CAP';child.kill();rc=child.wait()
 finally:
  if child.poll() is None:child.kill();child.wait()
 seconds=time.monotonic()-tick
 event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,seconds=seconds,reason=reason))
 if reason:
  if op.exists():op.rename(Path(str(op)+'.late_uncredited'))
  write(op,dict(status='CAPPED',reason=reason,keys=[],seconds=seconds))
 assert rc==0 or reason,(tag,rc,log.read_text()[-5000:])
 out=read(op);progress_path=Path(str(op)+'.progress.json');progress=read(progress_path) if progress_path.exists() else out.get('progress',{});lp=Path(str(op)+'.layers.json');layers=read(lp) if lp.exists() else dict(layers=[],released=[])
 satpath=Path(str(op)+'.sat.jsonl');calls=[json.loads(z) for z in satpath.read_text().splitlines()] if satpath.exists() else []
 target=p['target_depth'];entries=[z for z in layers['layers'] if z['depth']==target]
 targetcalls=[z for z in calls if z['depth']==target]
 complete=any(z.get('complete') for z in entries)
 target_seconds=sum(z.get('seconds',z.get('finished_seconds',seconds)-z['started_seconds']) for z in entries)
 # If the outer cap interrupts encoding or a native call, the target lower
 # bound includes all elapsed time since its first entry, without inventing
 # missing conflicts. Native stats are exact for returned calls only.
 if entries and not complete:target_seconds=seconds-entries[0]['started_seconds']
 row=dict(case=p['curve_case'],tag=tag,depth=target,complete=complete,status=out['status'],layer_status='SAT_PREFIX' if complete else out['status'],certificate=bool(out.get('keys')),seconds=target_seconds,child_seconds=seconds,prefix_replay_seconds=entries[0]['started_seconds'] if entries else None,conflicts=sum(z['stats']['conflicts'] for z in targetcalls),clauses=max([z['clauses'] for z in targetcalls]+[progress.get('clauses',0)]),retractions=sum(z['depth']==target for z in layers['released']),native_calls=len(targetcalls),conflicts_lower_bound=bool(reason),cap=cap,input=pin(ip),output=pin(op),log=pin(log))
 event('LAYER_CURVE',row);checkpoint(tag,**{k:v for k,v in row.items() if k not in ('input','output','log')})
 print('LAYER',row['case'],target,complete,round(target_seconds,3),row['conflicts'],row['clauses'],flush=True)
 return row

def curve(name,p,soft,deadline):
 rows=[];p=dict(p,curve_case=name,saved_soft=str(soft));maxdepth=max(map(len,p['crib']));deadline=min(deadline,time.monotonic()+1000)
 for depth in range(12,maxdepth+1):
  remaining=deadline-time.monotonic()
  if remaining<70:break
  row=target_call(name+'_d'+str(depth),dict(p,target_depth=depth),min(900,int(remaining)-10));rows.append(row)
  if not row['complete'] or row['certificate']:break
 dump('CURVE_'+name,dict(rows=rows,seconds=sum(r['child_seconds'] for r in rows),certificate=any(r['certificate'] for r in rows)))
 return rows

def prepare(name,p,cap=600):
 out,row=launch('prepare_'+name,dict(p,cap=cap),'baseline')
 dump('PREPARE_'+name,dict(call=row,status=out['status'],certificate=bool(out.get('keys')),layers=out.get('layers'),reason=out.get('reason')))
 return G/'outputs'/('prepare_'+name+'.json')

def main():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_begin',True);start=time.monotonic();deadline=start+STAGE_LIMIT
 dump('STAGE1_START',dict(utc=utc(),monotonic=start,limit=STAGE_LIMIT))
 fi83=read(G/'inputs/FI83.json');fi62=read(G/'inputs/FI62.json');en62=read(G/'inputs/EN62.json');fi0=read(G/'inputs/FI0.json');k8=read(G/'inputs/qual8_FI.json')
 # Reference preparation includes the pinned exact reset-name completion.
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(prepare,n,p) for n,p in [('FI62',fi62),('EN62',en62),('K8unknown',k8),('FIunknown',fi0)]]
  soft62,soften,soft8,soft0=[f.result() for f in jobs]
 checkpoint('STAGE1_PREPARED')
 # Whole-message unread representatives are derived from supplied practice
 # text alone, then independently replayed with the locally regenerated key.
 h=modules();p,a=h.plant('FI',1266000030001,26,600,'T','pilot');unused=sorted(set(range(27))-{x for rr in p['crib'] for x in rr[:-1]})
 T=[r[:] for r in a['T']]
 for j in unused:T[j]=list(range(83))
 assert h.model.legal(T,83,27,2)
 assert h.model.physical(p['crib'],T,a['q'],83,27)==p['ciphertext']
 dump('UNREAD_EQUIVALENCE',dict(letters=unused,characters=sum(map(len,p['crib'])),legal=True,exact_reencryption=True,proof='Only actions before a later emission occur in its deck dependency. These letters never appear before a reset message final position; identity substitution leaves every emitted card unchanged, for every legal key and every naming.'))
 fixed=dict(fi83.get('fixed_actions',{}));fixed.update({str(j):list(range(83)) for j in unused})
 wrong=dict(fi83['fixed_names']);glyph=early(fi83)[0];other=next(g for g in early(fi83) if g!=glyph);wrong[str(glyph)]=wrong[str(other)]
 control=target_call('wrong_name_FI83',dict(fi83,fixed_names=wrong,curve_case='wrong_name_FI83',saved_soft=str(G/'outputs/prepare_FI83.json'),target_depth=12),120)
 assert not control['certificate'],'WRONG_NAME_CERTIFICATE'
 checkpoint('STAGE1_CONTROL')
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(curve,n,p,s,deadline) for n,p,s in [('FI83',fi83,G/'outputs/prepare_FI83.json'),('FI62',fi62,soft62),('EN62',en62,soften),('K8unknown',k8,soft8),('FIunknown',fi0,soft0),('FI83identity',dict(fi83,fixed_actions=fixed),G/'outputs/prepare_FI83.json')]]
  curves=[f.result() for f in jobs]
 checkpoint('STAGE1_PRIMARY_CURVES')
 dump('STAGE1',dict(seconds=time.monotonic()-start,curve_cases=['FI83','FI62','EN62','K8unknown','FIunknown','FI83identity'],wrong_name=control,workers=2,per_child_cap_seconds=900))
 checkpoint('STAGE1',seconds=time.monotonic()-start)
if __name__=='__main__':main()
