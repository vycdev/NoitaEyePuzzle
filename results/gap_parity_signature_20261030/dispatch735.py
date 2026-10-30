"""Bounded two-worker dispatch, identical frozen per-packet consumers; no new statistic."""
from common735 import *
from census735 import packetrow,tables
import sys,itertools
END=datetime.datetime.fromisoformat('2026-10-30T15:31:20+00:00').timestamp()

def prepare():
 audits=[]
 for l in (G/'census.log').read_text().splitlines():
  try:x=json.loads(l)
  except ValueError:continue
  if 'cohort'in x and x.get('status')=='DONE':audits.append(x)
 done={x['cohort'] for x in audits};save('SERIAL_COMPLETED.json',audits)
 (G/'census_rows.jsonl').rename(G/'census_serial_partial.jsonl')
 counts=collections.Counter()
 with (G/'census_completed_rows.jsonl').open('w') as out:
  for r in stream(G/'census_serial_partial.jsonl'):
   if r['cohort'] in done:out.write(json.dumps(r,separators=(',',':'))+'\n');counts[r['cohort']]+=1
 remaining=[d for d in load(P/'INPUTS.json') if d['cohort'] not in done];remaining.sort(key=lambda d:(d['cohort']=='680',d['cohort']))
 save('DISPATCH.json',{'original_stage3_start':'2026-10-30T14:53:20.752714Z','workers':2,'worker_stop_utc':'2026-10-30T15:31:20Z','merge_reserve_seconds':120,'completed_rows':dict(counts),'remaining_inputs':remaining,'assignment':'source packet line index mod2; scientific functions imported unchanged from sealed census735.py/common735.py','partial_serial_cohort':'Preserved in generated/census_serial_partial.jsonl, discarded from canonical rows and fully recounted; no outcome-based cohort changes','row_order':'Final tables group and sort by cohort/role/language/corner; finalizer arm order unchanged','administrative_control':'Disjoint index parity partitions the unchanged input stream exactly; no statistical consumer or input is altered.'})
 print('Prepared',done,flush=True)

def shard(wid):
 tasks=load(P/'DISPATCH.json')['remaining_inputs'];summ=load(P/f'SHARD{wid}_CHECKPOINT.json') if (P/f'SHARD{wid}_CHECKPOINT.json').exists() else [];completed={x['cohort'] for x in summ if x['complete']}
 with (G/f'census_shard{wid}.jsonl').open('a') as out:
  for d in tasks:
   if d['status']=='SKIPPED' or d['cohort'] in completed:continue
   if time.time()>=END:break
   start=time.monotonic();counts=collections.Counter();complete=True;rf=None;ra=None
   if d['rows']:
    if d['rows'].endswith('.json'):
     ar=load(d['rows']);ra={(z['trial'],z['id']):z for z in ar};assert len(ra)==len(ar)
    else:rf=open(d['rows'])
   with open(d['packets']) as pf:
    for i,l in enumerate(pf):
     rl=next(rf) if rf else None
     if i%2!=wid:continue
     if time.time()>=END:complete=False;break
     p=json.loads(l);role=p.get('id',p.get('arm'));trial=p.get('trial',p.get('seed'));r=ra[trial,role] if ra is not None else json.loads(rl) if rl else None
     if r is not None:assert (r.get('id',r.get('arm')),r.get('trial',r.get('seed')))==(role,trial)
     if d['roles'] and role.removesuffix('_NULL') not in d['roles'] and role not in d['roles']:continue
     if 'S' not in p:counts[role+'_UNREADABLE']+=1;continue
     if r is None and d['cohort']=='650_lane3':
      sys.path.insert(0,str(ROOT/'results/r63_held_out_card_20261030'));import study644;r=study644.score(p)
     x=packetrow(p,r,d['cohort'],d['extended']);out.write(json.dumps(x,separators=(',',':'))+'\n');counts[role]+=1
   if rf:rf.close()
   item={'cohort':d['cohort'],'complete':complete,'counts':dict(counts),'seconds':time.monotonic()-start};summ.append(item);save(f'SHARD{wid}_CHECKPOINT.json',summ);print(json.dumps(item),flush=True)
   if not complete:break
 save(f'SHARD{wid}_DONE.json',summ)

def merge():
 clock('stage3_merge_before');record=load(P/'DISPATCH.json');audit=load(P/'SERIAL_COMPLETED.json');a={d['cohort']:d for d in load(P/'SHARD0_DONE.json')};b={d['cohort']:d for d in load(P/'SHARD1_DONE.json')};done={d['cohort'] for d in audit};allowed_roles={}
 for d in record['remaining_inputs']:
  c=d['cohort']
  if d['status']=='SKIPPED':audit.append(d);continue
  yes=c in a and c in b and a[c]['complete'] and b[c]['complete'];counts=collections.Counter(a.get(c,{}).get('counts',{}))+collections.Counter(b.get(c,{}).get('counts',{}))
  if yes and counts:
   done.add(c);audit.append({'cohort':c,'status':'DONE','roles':dict(counts),'source_pins':[pin(d['packets'])]+([pin(d['rows'])] if d['rows'] else []),'shards':2})
  elif yes:
   audit.append({'cohort':c,'status':'SKIPPED','reason':'No requested UP_SUM2/DOWN_SUM2 IDs occur in the checked saved685 pilot; further exact-bulk discovery not completed under Stage3 limit. No zero-rate claim.'})
  elif c=='680':
   jobs_path=ROOT/'results/repeat_map_repair_frontier_20261030/generated/main/jobs.json';expected=collections.defaultdict(set)
   for q in load(jobs_path):expected[q['id']].add(q['trial'])
   found=collections.defaultdict(set)
   for source in (G/'census_shard0.jsonl',G/'census_shard1.jsonl'):
    for r in stream(source):
     if r['cohort']==c:found[r['role']].add(r['trial'])
   full={arm for arm,ids in expected.items() if found[arm]==ids};allowed_roles[c]=full
   audit.append({'cohort':c,'status':'PARTIAL_COMPLETE_ARMS','roles':{arm:len(expected[arm]) for arm in sorted(full)},'skipped_arms':{arm:{'expected':len(ids),'observed':len(found[arm]),'reason':'40-minute Stage3 limit; incomplete arm excluded entirely from canonical rows/tables'} for arm,ids in expected.items() if arm not in full},'source_pins':[pin(d['packets']),pin(d['rows']),pin(jobs_path)],'full_arm_trial_sets_exact':True})
  else:audit.append({'cohort':c,'status':'SKIPPED','reason':'40-minute Stage3 census limit; partial rows excluded from canonical census.','partial_rows_roles':dict(counts)})
 allrows=[];seen=set()
 with (G/'census_rows.jsonl').open('w') as out:
  for path in (G/'census_completed_rows.jsonl',G/'census_shard0.jsonl',G/'census_shard1.jsonl'):
   for r in stream(path):
    if r['cohort'] not in done and r['role'] not in allowed_roles.get(r['cohort'],set()):continue
    key=(r['cohort'],r['trial'],r['role']);assert key not in seen,key;seen.add(key);allrows.append(r);out.write(json.dumps(r,separators=(',',':'))+'\n')
 save('CENSUS.json',audit);save('CENSUS_TABLES.json',tables(allrows));file=P/'CENSUS_TABLES.json';file.write_text(json.dumps(load(file),sort_keys=True,separators=(',',':'))+'\n');clock('stage3_census_checkpoint')
if __name__=='__main__':
 if sys.argv[-1]=='prepare':prepare()
 elif sys.argv[-1]=='merge':merge()
 else:shard(int(sys.argv[-1]))
