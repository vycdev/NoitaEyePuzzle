from instrument746 import *
import re,subprocess,shutil

def index_inputs():
 clock('stage1_index_before');allrows={};idx={};inputs=[];orders={};timing_ids={}
 for cohort,name in COHORTS.items():
  manifest={pathlib.Path(x['path']).name:x for x in load(ROOT/'results'/name/'GENERATED_MANIFEST.json')['files'] if '/generated/main/' in x['path']}
  archives={}
  for r in stream(BULK[cohort]/'rows.jsonl'):
   key=(r['id'],r['trial']);assert key not in archives;archives[key]=r
  allrows[cohort]=archives
  for fname in ('jobs.json','rows.jsonl'):
   pin=digest(BULK[cohort]/fname);assert pin['bytes']==manifest[fname]['bytes'] and pin['sha256']==manifest[fname]['sha256'];inputs.append({**pin,'committed_manifest':manifest[fname],'matches':True})
  h=hashlib.sha256();seen={}
  with (BULK[cohort]/'packets.jsonl').open('rb') as f:
   while True:
    at=f.tell();line=f.readline()
    if not line:break
    h.update(line);head=line[:512];arm=re.search(rb'"id"\s*:\s*"([^"]+)"',head).group(1).decode();trial=int(re.search(rb'"trial"\s*:\s*(\d+)',head).group(1));key=(arm,trial);assert key not in seen;seen[key]=at
  pin={'path':str(BULK[cohort]/'packets.jsonl'),'bytes':(BULK[cohort]/'packets.jsonl').stat().st_size,'sha256':h.hexdigest()};assert pin['bytes']==manifest['packets.jsonl']['bytes'] and pin['sha256']==manifest['packets.jsonl']['sha256'];inputs.append({**pin,'committed_manifest':manifest['packets.jsonl'],'matches':True});assert set(seen)==set(archives)
  idx[cohort]=seen;trials=sorted(set(t for a,t in seen),key=lambda t:hashlib.sha256(canonical([746000000,cohort,t]).encode()).hexdigest());orders[cohort]=trials
  full=set(t for a,t in seen)
  for arm in set(a for a,t in seen):full&={t for a,t in seen if a==arm}
  selected=[];counts=collections.Counter()
  for t in trials:
   if t not in full:continue
   language=archives['K0',t]['language']
   if counts[language]<32:selected.append(t);counts[language]+=1
   if len(selected)==64:break
  assert len(selected)==64;timing_ids[cohort]=selected
 save('INPUT_HASHES.json',{'files':inputs,'streamed_without_copy':True});save('trial_order.json',orders,G);save('index.json',{k:[[a,t,v] for (a,t),v in z.items()] for k,z in idx.items()},G)
 save('FROZEN_ORDER.json',{'namespace':746000000,'algorithm':'SHA256(canonical JSON [746000000,cohort,trial]) ascending; frozen arm order','file':digest(G/'trial_order.json'),'timing64_per_cohort':timing_ids,'full_sizes':{k:len(v) for k,v in orders.items()}})
 return allrows,idx,orders,timing_ids

def packet_at(f,at):f.seek(at);return json.loads(f.readline())
def differences(r,s,cohort):
 fields=['R','J','M','S2','E8','joint','group_corner','hits','lag_counts','opportunities','passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','occupancy_1_4','occupancy_5_8']
 if cohort=='661':fields+=['component_histogram','passage_histogram','E','point']
 out=[]
 for field in fields:
  if canonical(r[field])!=canonical(s[field]):out.append({'id':r['id'],'trial':r['trial'],'language':r['language'],'field':field,'independent':r[field],'archive':s[field]})
 if not math.isclose(r['b'],s['b'],abs_tol=1e-12,rel_tol=0):out.append({'id':r['id'],'trial':r['trial'],'field':'b','independent':r['b'],'archive':s['b']})
 return out

def timing(archives,idx,order,selected):
 clock('stage1_timing_before');results={}
 for cohort in COHORTS:
  t0=time.monotonic();diff=[];n=0
  with (BULK[cohort]/'packets.jsonl').open('rb') as f:
   for t in selected[cohort]:
    for arm in sorted({a for a,u in idx[cohort] if u==t}):
     p=packet_at(f,idx[cohort][arm,t]);z=score(p);diff.extend(differences(z,archives[cohort][arm,t],cohort));n+=1
  elapsed=time.monotonic()-t0;results[cohort]={'blocks':64,'packets':n,'seconds':elapsed,'seconds_per_packet':elapsed/n,'forecast_full_scan_seconds':elapsed/n*len(idx[cohort]),'discrepancies':diff}
  assert not diff,(cohort,diff[:2])
 # This is sizing only. Never treat a pessimistic forecast as a stop gate.
 forecast=sum(v['forecast_full_scan_seconds'] for v in results.values());save('TIMING.json',{'cohorts':results,'forecast_seconds':forecast,'stage2_limit_seconds':4200,'scope':'all' if forecast<3300 else 'priority prefixes constrained by4200, including audits','not_a_stop_gate':True})
 entries=state(D/'CONTROL_CHECKLIST.json')['entries'];entries.append({'name':'64_complete_blocks_timing','role':'VERDICT','status':'DONE','receipt':'TIMING.json'})
 from controls746 import write_ledger
 write_ledger(D/'CONTROL_CHECKLIST.json',entries,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_first_full_scan=True)
 save('PRE_SCAN_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[digest(D/n) for n in ['instrument746.cpp','instrument746.py','controls746.py','scan746.py','PROTOCOL_746.json','CONTROL_CHECKLIST.json','CONTROL_CHECKLIST.json.seal','FROZEN_ORDER.json']]});clock('stage1_checkpoint')


def main():
 archives,idx,orders,selected=index_inputs();timing(archives,idx,orders,selected)
 start=clock('stage2_before');deadline=start+4200;diffs=[];counts={};slow=[];regen={};phys=[];chars=0
 oldE={(r['id'],r['trial']) for r in archives['661'].values() if r['E']};assert len(oldE)==43
 # Slow IDs: all43E, then deterministic balanced arm/language fill to>=100.
 audit=set(('661',a,t) for a,t in oldE);quota=collections.Counter((a,archives[c][a,t]['language']) for c,a,t in audit)
 for cohort in COHORTS:
  for t in orders[cohort]:
   for a in (ORDER if cohort=='661' else ['K0','R_6_3','R_6_3_NULL','R_8_0','R_4_3','LF4_TC6','QT_TC6_3']):
    if (a,t) not in idx[cohort]:continue
    language=archives[cohort][a,t]['language']
    if quota[a,language]<6:audit.add((cohort,a,t));quota[a,language]+=1
   if all(quota[a,l]>=6 for a in set(a for a,t in idx[cohort]) for l in ('en','fi')):break
 assert 80<=len(audit)<=256
 # Seed regeneration is20 distinct blocks per archive,10/language, all existing roles.
 for c in COHORTS:
  cc=collections.Counter();rr=[]
  for t in orders[c]:
   lang=archives[c]['K0',t]['language']
   if cc[lang]<10:rr.append(t);cc[lang]+=1
   if len(rr)==20:break
  regen[c]=rr
 save('AUDIT_IDS.json',{'slow_packets':sorted(audit),'all43_archived_E':sorted(oldE),'regenerate_40_blocks':regen})
 complete=True
 for c in COHORTS:
  count=collections.Counter();out=G/('recount_'+c+'.jsonl');auditfile=G/('audit_'+c+'.jsonl');regenfile=G/('expected_regen_'+c+'.jsonl')
  arms=ORDER if c=='661' else ['K0','R_6_3','R_6_3_NULL','R_8_0','R_4_3','LF4_TC6','QT_TC6_3']
  with (BULK[c]/'packets.jsonl').open('rb') as f,out.open('w') as dest,auditfile.open('w') as aud,regenfile.open('w') as reg:
   # Arm-first priority makes any time-limited prefix unambiguous.
   for arm in arms:
    for trial in orders[c]:
     if (arm,trial) not in idx[c]:continue
     if time.monotonic()>deadline-700:complete=False;break
     p=packet_at(f,idx[c][arm,trial]);z=score(p);s=archives[c][arm,trial]
     for field in ('id','trial','language','book','control'):assert p[field]==s[field],(field,arm,trial)
     diffs.extend(differences(z,s,c));dest.write(canonical(z)+'\n');count[arm]+=1
     if (c,arm,trial) in audit:aud.write(canonical(p)+'\n')
     if trial in regen[c]:reg.write(canonical(p)+'\n')
     if c=='661' and (arm,trial) in oldE:chars+=physical(p);phys.append({'id':arm,'trial':trial,'language':p['language']})
     if sum(count.values())%4096==0:clock('scan_'+c+'_'+str(sum(count.values())))
    if not complete:break
  counts[c]=dict(count);save('SCAN_CHECKPOINT_'+c+'.json',{'counts':dict(count),'seconds':time.monotonic()-start,'discrepancies':len(diffs),'complete':sum(count.values())==len(idx[c])});clock('stage2_recount_'+c+'_checkpoint')
  if not complete:break
 save('DISCREPANCIES.json',{'count':len(diffs),'fields':diffs,'missing_archive_fields_644':['component_histogram','E (computed here from archived corner and point)'],'canonical_json_comparison':True})
 # Read only the compact selected audit packets saved by our own scan.
 for c in COHORTS:
  for p in stream(G/('audit_'+c+'.jsonl')):
   if time.monotonic()>deadline-180:complete=False;break
   H=slow_discover(p['S']);assert canonical(H)==canonical(p['H']),(c,p['id'],p['trial'],'slow discovery');z=union(passages(p['S'],H));assert z==bfs(passages(p['S'],H));slow.append({'cohort':c,'id':p['id'],'trial':p['trial'],'language':p['language'],'passages':len(H)})
 clock('stage2_slow_checkpoint');save('AUDIT_PHYSICAL_SLOW.json',{'physical':phys,'physical_characters':chars,'physical_all43':len(phys)==43,'slow':slow,'slow_required':len(audit),'slow_completed':len(slow)})
 # All source hashes are paired across arms within each archived trial.
 for c in COHORTS:
  by=collections.defaultdict(set)
  for r in stream(G/('recount_'+c+'.jsonl')):by[r['trial']].add(r['source_hash'])
  assert all(len(v)==1 for v in by.values())
 # Target check from committed receipts only, no raw read.
 receipt=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only'];point={'R':receipt['positions_constrained'],'J':receipt['nontrivial_classes'],'M':receipt['merged_positions']};assert point==T==load(ROOT/'results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json')['point']
 save('TARGET_RECEIPT_CHECK.json',{'point':point,'histogram':receipt['class_size_histogram'],'matches':True,'raw_reads':0})
 save('STAGE2_RECOUNT_CHECKPOINT.json',{'complete_scan':complete,'counts':counts,'seconds':time.monotonic()-start,'deadline_monotonic':deadline,'needs_seed_replay':True});clock('stage2_scan_and_audits_checkpoint')
if __name__=='__main__':main()
