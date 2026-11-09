"""Compact receipts, owner handoff, guards and final task-only checkpoint."""
from m109_1222_common import *
def maybe(name,default=None):
 p=R/(name+'.json');return read(p)if p.exists()else default
def main():
 elapsed=clock('closeout_start');disk('closeout_start')
 from m109_1222_restore import restore
 restore()
 proof=read(R/'PROOFS1222.json');ad=read(R/'ADMISSION1222.json');root=read(R/'ROOT1222.json');target=read(R/'ISOTARGET_RESULT1222.json');closure=read(R/'CLOSURE1222.json');control=read(R/'CONTROLS1222.json');leg=maybe('TAIL_LEGALITY1222',dict(rows=[]));tail=maybe('TAIL_SECOND_ROUND1222',dict(rows=[]));models=read(R/'MARATHON1222.json')['designs']
 historical=[]
 for p in read(R/'PINS1222.json')['pins']:
  now=pin(ROOT/p['path']);historical.append(dict(path=p['path'],unchanged=now==p))
 assert all(x['unchanged']for x in historical)
 children=[json.loads(s)for s in(R/'CHILDREN1222.jsonl').read_text().splitlines()];active={};durations=[]
 for c in children:
  key=(c['label'],c['pid'])
  if c['action']=='launch':active[key]=c
  elif c['action']=='reaped':active.pop(key,None);durations.append(c['seconds'])
 assert not active,'OWN_CHILD_STILL_RUNNING'
 disks=[json.loads(s)for s in(R/'DISK1222.jsonl').read_text().splitlines()];disk_times=[dt.datetime.fromisoformat(x['utc'])for x in disks];gaps=[]
 for c in children:
  if c['action']!='launch':continue
  end=next((x for x in children if x['action']=='reaped'and x['pid']==c['pid']and x['label']==c['label']),None)
  if not end:continue
  a=dt.datetime.fromisoformat(c['utc']);b=dt.datetime.fromisoformat(end['utc']);cert=maybe('CHILD_TERMINATION_CERT1222',{})
  if c['label']==cert.get('label'):b=dt.datetime.fromisoformat(cert['actual_end_utc_upper_bound'])
  pre=max((t for t in disk_times if t<=a),default=a);ss=[pre]+[t for t in disk_times if a<t<b]+[b];gaps.extend((v-u).total_seconds()for u,v in zip(ss,ss[1:]))
 guard=dict(utc=utc(),numerical_workers=1,solver_search_workers=1,owned_children_launched=sum(c['action']=='launch'for c in children),owned_children_reaped=sum(c['action']=='reaped'for c in children),owned_children_active=0,minimum_free_bytes=min(d['free_bytes']for d in disks),maximum_disk_gap_during_tracked_child_seconds=max(gaps,default=0),child_disk_cadence_60s_pass=max(gaps,default=0)<=60,launch_floor_bytes=6*1024**3,stop_floor_bytes=3*1024**3,helper_longest_seconds=max(durations,default=0),clock_start=START.isoformat(),hard_deadline=DEADLINE.isoformat(),research_stop=(DEADLINE-dt.timedelta(minutes=20)).isoformat(),charged_elapsed_seconds=elapsed,power_or_other_process_access=False)
 dump('GUARD_AUDIT1222',guard);dump('PRESERVATION1222',dict(utc=utc(),historical_pins=historical,shared_ledger_files_edited=False,forbidden_paths_read=False,private_fixture_or_historical_answer_access=False,job_slot_or_other_clone_writes=False,external_posts_or_contacts=False,global_installs_or_system_changes=False,qualification='One owned Git checkpoint overlapped the prior owned checkpoint and encountered a normal index lock; both helpers exited, the successful rebase/push was preserved and no lock was removed or other process touched.'))
 # Reuse already sealed Eye/parent input pins; never reopen those packet bytes
 # for housekeeping. All other new bulk belongs to this task's generated dir.
 priorpins={}
 for sp in R.glob('SEAL_*.json'):
  z=read(sp)
  for k in('input','output'):
   if k in z:priorpins[z[k]['path']]=z[k]
 for p in maybe('PARENTS1222',{}).get('sealed',[]):priorpins[p['path']]=p
 manifest=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  rel=str(p.relative_to(ROOT))
  if any(z in p.name.lower()for z in('eye','parent'))and'/inputs/'in rel:
   if rel in priorpins:manifest.append(priorpins[rel]|dict(hash_source='Existingfrozencallseal;inputnotreopened'))
   else:manifest.append(dict(path=rel,bytes=p.stat().st_size,hash_source='ExcludedEye-derivedinputfromhousekeepingrehash'))
  else:manifest.append(pin(p))
 dump('GENERATED_MANIFEST1222',dict(utc=utc(),files=manifest,bulk_not_staged=True,regeneration='stage0;stage1freeze/proofs;stage2freeze/main;campaigncontrols;survivorretention;campaignpilots/gates;actualeye/legality;tail;close. Historical freezecodepins and explicit amendments determine exact replay.'))
 tails=[]
 for p in sorted(R.glob('TAIL_PROPOSAL1222_*.json'),key=lambda p:int(p.stem.rsplit('_',1)[1])):
  j=p.stem.rsplit('_',1)[1];f=read(p);a=maybe('TAIL_ADMISSION1222_'+j);r=maybe('TAIL_ROOT1222_'+j);pil=maybe('TAIL_PILOT1222_'+j);gate=maybe('TAIL_GATE1222_'+j);eye=maybe('TAIL_EYE1222_'+j);tails.append(dict(index=int(j),name=f['design']['name'],admitted=a and a['admitted'],root=None if r is None else r['Eye'],parents=None if r is None else r['parents'],pilot=pil,gate=gate,Eye=eye,progress=next((x for x in tail['rows']if x['name']==f['design']['name']),None)))
 readable=any(x.get('readable',False)for x in maybe('EYE1222',dict(rows=[]))['rows'])or any(x['Eye']and x['Eye'].get('readable')for x in tails)
 facts=dict(utc=utc(),main_designs=12,main_scoped_new=8,personas=read(R/'MARATHON1222.json')['personas'],proof_plants=2400,proof_pairs=43200,kept_target_clauses=len(target['kept']),dropped_target_clauses=len(target['dropped']),admitted=len(ad['admitted']),Eye_rejects=sum(x['Eye']=='REJECTS'for x in root['rows']),parent_rejects=sum(x['parent_counts'].get('REJECTS',0)for x in root['rows']),EYE_CONTRAST1222=root['EYE_CONTRAST1222'],main_retained=read(R/'RETENTION_FINAL1222.json')['retained'],main_pilots=maybe('PILOTS1222',dict(rows=[]))['rows'],main_gates=maybe('GATES1222',dict(rows=[]))['rows'],main_Eye_recovery=maybe('EYE1222',dict(rows=[]))['rows'],legality=leg,tail_designs=tails,readable=bool(readable),charged_elapsed_seconds=elapsed,guard=guard)
 dump('SUMMARY1222',facts)
 from m109_1222_report import write_report
 write_report(facts,models,tails,guard,closure,ad,root,control,leg)
 dump('SUMMARY1222',facts)
 dump('FINAL1222',dict(utc=utc(),charged_seconds=clock('closeout_complete'),readable=bool(readable),new_cipher_SIGNAL=False,owner_gate_credit=any(x['gate']and x['gate']['status']=='PASS'for x in tails),tail_proposals=len(tails)));checkpoint('closeout report pending rows guards manifest and preservation')
if __name__=='__main__':main()
