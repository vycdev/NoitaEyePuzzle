import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,hashlib,pathlib,time,collections,sys,datetime
from graph683 import recount
from consumer683 import validate
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main')
def rows(p):
 with open(p) as f:
  for l in f:yield json.loads(l)
def hashobj(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-30T11:33:29+00:00');seconds=(now-start).total_seconds();v={'stage':stage,'utc':now.isoformat(),'elapsed_awake_seconds':seconds,'remaining_seconds':10800-seconds}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 print(v,flush=True);assert seconds<9600
 return seconds
def main(mode):
 clock(mode+'_before');t0=time.monotonic(); saved={(r['trial'],r['id']):r for r in rows(S/'rows.jsonl')};jobs=json.loads((S/'jobs.json').read_text()); assert len(saved)==len(jobs)==45056
 # First two trials per pinned book in frozen job order; no outcome selection.
 selected=[]; seen=collections.Counter()
 for q in jobs:
  if q['id']!='K0':continue
  r=saved[q['trial'],'K0'];key=(r['language'],r['book']['id'])
  if seen[key]<2:selected.append(q['trial']);seen[key]+=1
 assert len(selected)==18 and len(seen)==9
 (D/'PILOT_SELECTION.json').write_text(json.dumps({'trials':selected,'book_counts':{str(k):v for k,v in seen.items()},'rule':'first two K0 trials per book in saved job order; all available arms'},indent=2)+'\n') if mode=='pilot' else None
 count=0;out=[]; sample=[]; auditids=[]; scan_time=0; expected_pilot=sum(q['trial'] in selected for q in jobs); bookseen=set(); langcount=collections.Counter()
 # Choose 16 distinct, covering all books and balanced, and 8 balanced true regeneration IDs.
 for q in jobs:
  if q['id']!='K0':continue
  r=saved[q['trial'],'K0']; lang=r['language'];book=r['book']['id'];
  if len(auditids)<16 and langcount[lang]<8 and ((lang,book) not in bookseen or len(bookseen)==9):auditids.append(q['trial']);bookseen.add((lang,book));langcount[lang]+=1
 assert len(auditids)==16 and len(bookseen)==9 and langcount=={'en':8,'fi':8}
 regen=[];lc=collections.Counter()
 for t in auditids:
  lang=saved[t,'K0']['language']
  if lc[lang]<4:regen.append(t);lc[lang]+=1
 assert len(regen)==8
 for p in rows(S/'packets.jsonl'):
  if mode=='pilot' and p['trial'] not in selected:continue
  tick=time.monotonic();r=saved[p['trial'],p['id']];assert p['null']==False and not p['control'] and p['language']==r['language']==p['book']['language'] and p['book']==r['book'];assert hashobj(p['pt'])==p['source_hash'] and hashobj(p['key'])==p['key_hash']
  P,R,J,M=recount(p['H']);assert (P,R,J,M)==(r['passages'],r['R'],r['J'],r['M'])
  k=p['key'];o={'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'book_start':p['book']['start'],'source':p['source_hash'],'key':p['key_hash'],'deck':hashobj(k['deck']),'read':hashobj(k['read']),'shuffle':hashobj(k['S']),'core':hashobj([k['deck'],k['read'],k['S']]),'P':P,'R':R,'J':J,'M':M};out.append(o);count+=1;scan_time+=time.monotonic()-tick
  if mode=='census' and p['trial'] in auditids:sample.append(p)
  if count%4096==0:print(mode,count,round(time.monotonic()-t0,2),flush=True)
  if mode=='pilot' and count==expected_pilot:break
 validate(out, {'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096} if mode=='census' else None)
 with open(G/(mode+'_rows.jsonl'),'w') as f:
  for r in out:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
 if mode=='census':
  with open(G/'audit_packets.jsonl','w') as f:
   for p in sample:f.write(json.dumps(p,separators=(',',':'))+'\n')
  (G/'audit_jobs.json').write_text(json.dumps([q for q in jobs if q['trial'] in regen]))
  (D/'AUDIT_IDS.json').write_text(json.dumps({'slow_trials':auditids,'regeneration_trials':regen,'slow_book_count':len(bookseen),'slow_languages':dict(langcount),'slow_packets':len(sample)},indent=2)+'\n')
 result={'carriers':count,'seconds':time.monotonic()-t0,'seconds_per_carrier_including_io':(time.monotonic()-t0)/count,'isolated_carrier_seconds':scan_time,'isolated_seconds_per_carrier':scan_time/count,'graph_routes_agree':count,'producer_metrics_match':count,'hashes_verified':count};(D/(mode.upper()+'_SCAN.json')).write_text(json.dumps(result,indent=2)+'\n');clock(mode+'_checkpoint')
if __name__=='__main__':main(sys.argv[1])
