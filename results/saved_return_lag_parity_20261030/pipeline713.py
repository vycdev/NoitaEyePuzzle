"""Pilot/census coordinator: no Eye inputs."""
import datetime, json, pathlib, subprocess, sys, time, os
import numpy as np
from study713 import D,G,SRC,clock,save,readlines,blocks,aggregate,select_pilot,markdown,row,ROLES
from controls713 import literal
import itertools
from draws713 import run as draws
from rebuild713 import rebuild,render,check_draws

def replay(ids):
 jobs=[j for j in json.loads((SRC/'generated/main/jobs.json').read_text()) if j['trial'] in ids and j['id'] in ('K0','R_6_3')]; jobs.sort(key=lambda q:(q['trial'],0 if q['id']=='R_6_3' else 1))
 target=G/'replay';target.mkdir(exist_ok=True);jp=target/'jobs.json'; pp=target/'packets.jsonl';jp.write_text(json.dumps(jobs));pp.unlink(missing_ok=True)
 with pp.open('w') as out: subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'replay713.cjs'),str(jp)],check=True,stdout=out,env={**os.environ,'EDIT_NAMESPACE':'644000000','NOITA_DATA_ROOT':str(SRC/'generated/public'),'TMPDIR':str(G),'XDG_CACHE_HOME':str(G)})
 got={(p['trial'],p['id']):p for p in readlines(pp)};want={(p['trial'],p['id']):p for p in readlines(SRC/'generated/main/packets.jsonl') if p['trial'] in ids and p['id'] in ('K0','R_6_3','R_6_3_NULL')}; assert got==want, [k for k in want if got.get(k)!=want[k]][:2]
 hist={(r['trial'],r['id']):r for r in readlines(SRC/'generated/main/rows.jsonl') if r['trial'] in ids and r['id'] in ROLES}
 for k,p in got.items():row(p,hist[k])
 return len(got)

def third_audit(ids):
 result=[]
 for p in readlines(SRC/'generated/main/packets.jsonl'):
  if p['trial'] not in ids or p['id'] not in ROLES:continue
  pairs=[]
  for i,j in itertools.combinations(range(9),2):
   a,b=p['S'][i],p['S'][j];common=list(zip(a,b));mismatch=[q for q,(x,y) in enumerate(common) if x!=y];f=mismatch[0] if mismatch else len(common)
   valid=f>0 and f<len(common);hit=[];opp=[];first=[];risk=[];seen=False
   for k in range(1,65):
    allowed=valid and f+k<len(common);same=allowed and common[f+k][0]==common[f+k][1];hit.append(int(same));opp.append(int(allowed));first.append(int(same and not seen));risk.append(int(allowed and not seen));seen=seen or same
   assert (f,hit,opp,first,risk)==literal(a,b),(p['trial'],p['id'],i,j)
   pairs.append({'pair':[i,j],'f':f,'hits':hit,'opportunities':opp,'first':first,'risk':risk})
  result.append({'trial':p['trial'],'id':p['id'],'pairs':pairs})
 assert len(result)==48;save(G/'third_audit.json',result);return len(result)

def pilot():
 left=clock('complete_pilot_before');t=time.monotonic();ids=select_pilot(); rows,phys=blocks(ids,True);read=time.monotonic()-t
 save(G/'pilot_rows.json',rows);rows=json.loads((G/'pilot_rows.json').read_text());t=time.monotonic();cells=aggregate(rows);b=draws(rows);summary=time.monotonic()-t
 t=time.monotonic();assert rebuild(rows)==cells; assert check_draws(rows,b); assert markdown(cells,{'primary':b['primary'],'interval':b['primary_interval'],'undefined':b['primary_undefined']})==render(cells,b['primary'],b['primary_interval'],b['primary_undefined']); render_time=time.monotonic()-t
 t=time.monotonic(); audit=third_audit(ids);audit_time=time.monotonic()-t
 t=time.monotonic(); n=replay(set([t for t in sorted(ids) if t%9<3][:4]+[t for t in sorted(ids) if t%9>=3][:4]));replay_time=time.monotonic()-t
 assert n==24
 fixed=read-phys['compute_seconds']; projected=fixed+256*phys['compute_seconds']+256*(summary+render_time)+replay_time+audit_time
 result={'ids':sorted(ids),'rows':len(rows),'physical':phys,'read_setup_including_compute_s':read,'summary_draws_s':summary,'independent_rebuild_s':render_time,'third_audit_s':audit_time,'third_audit_groups':audit,'seed_replay_s':replay_time,'seed_replay_objects':n,'projected_remaining_s':projected,'twice_projected_s':2*projected,'remaining_at_start_s':left,'release':bool((D/'FULL_REHEARSAL.json').exists() and (D/'CONTROLS_COMPLETE.json').exists() and 2*projected+1200<left),'release_reason':'Controls, rehearsal and doubled projection plus delivery reserve must all pass.'}
 save(D/'PILOT_INSTRUMENT.json',result);clock('complete_pilot_checkpoint');print(json.dumps(result),flush=True)
if __name__=='__main__':pilot()
