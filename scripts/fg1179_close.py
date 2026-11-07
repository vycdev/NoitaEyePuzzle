"""Replay, resource audit, bounded artifact manifest and lane-owned report."""
from fg1179_harness import *

def main():
 clock('close_before')
 from fg1179_reference import encrypt,public_charts
 from fg1179_pindependent import replay
 returned=[];cells=0
 for op in sorted((G/'outputs').glob('*.json')):
  if op.name.endswith(('.review.json','.filter.json','.prep.json','.native.json','.resource.json')):continue
  z=read(op)
  if not isinstance(z,dict)or z.get('status')!='SAT' or 'key'not in z:continue
  ip=G/'inputs'/op.name
  if not ip.exists():continue
  x=read(ip);name=x.get('name')
  if name not in ['TOFFOLI19','POLEFIX17']:continue
  expected=x['ct'];actual=encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())if name=='TOFFOLI19'else replay(name,z['key'],z['sigma'],z['plaintext'])
  assert actual==expected;cells+=sum(map(len,expected));returned.append(dict(output=pin(op),name=name,cells=sum(map(len,expected)),pass_reencryption=True))
 write(R/'REPLAY1179.json',dict(returned_keys=len(returned),cells=cells,rows=returned,all_pass=True))
 monitors=[json.loads(s)for s in(R/'CHILDREN1179.jsonl').read_text().splitlines()]
 native=[read(p)for p in (G/'outputs').glob('*.resource.json')]
 assert all(x['reaped']for x in monitors+native)
 actual=[x for x in monitors if not x['tag'].startswith('preflight_')]
 assert all(x['memory_cap_bytes']==6*1024**3 for x in actual)
 write(R/'RESOURCE_AUDIT1179.json',dict(owned_direct_children=len(monitors),native_subchildren=len(native),all_reaped=True,peak_rss_bytes=max(x['peak_rss_bytes']for x in monitors+native),actual_memory_limit=6*1024**3,workers=1,library_threads=1,monitor='Own direct-child libproc only; wait4 ru_maxrss included. No process inventory, ps or top.',intentional_preflight_terminations=[x['tag']for x in monitors if x['tag'].startswith('preflight_')],actual_reasons=dict(collections.Counter(x['reason']for x in actual))))
 menu=read(R/'MENU1179.json');toff=read(R/'TOFFOLI19_1179.json')if(R/'TOFFOLI19_1179.json').exists()else{};pole=read(R/'POLEFIX17_1179.json')if(R/'POLEFIX17_1179.json').exists()else{};legacy=read(R/'LEGACY1179.json')if(R/'LEGACY1179.json').exists()else{}
 draft=dict(status='REQUEST_DRAFT_1179_READY',unsubmitted=True,name='formgate1179_pole_remaining',step=1179,workers=1,max_hours=44,command=[PY,'-B','scripts/fg1179_continue.py','--hours','44'],purpose='Continue only the frozen unrunPOLEFIX17C8 menu remainder with equal600internal/615outer caps, matched decoys and strict parent banks; resume cachedpacket, neveroriginalreimport.',requires='Owner/orchestrator dispatch after existing Kalevala job ends and job slot is free; about08:00ZNov9 per task context, not independently verified scheduling.',completed= pole.get('counts',{}),menu=pin(R/'MENU1179.json'),freeze=pin(R/'FREEZE1179.json'),cached_packet=pin(G/'inputs/eye_once.json'),parent_caches=[pin(G/f'outputs/parent_{s}.json')for s in [1179300002,1179300003]if(G/f'outputs/parent_{s}.json').exists()],resumption='Per-entry rows undergenerated/fg1179/rows; completedSAT/UNSAT/CAPPEDare neverrerun. UNRUNmaycontinue. Request is not submitted to the long-job runner.')
 write(R/'REQUEST_DRAFT_1179_READY.json',draft)
 manifest=G/'MANIFEST1179.jsonl';items=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p!=manifest:items.append(pin(p))
 manifest.write_text(''.join(canon(x)+'\n'for x in items))
 write(R/'GENERATED_MANIFEST1179.json',dict(files=len(items),total_bytes=sum(x['bytes']for x in items),manifest=pin(manifest),regenerate='python -B scripts/fg1179_stage0.py; python -B -c "import sys;sys.path.insert(0,\"scripts\");from fg1179_menu import main;main()"; python -B scripts/fg1179_stage2.py; python -B scripts/fg1179_freeze.py; python -B scripts/fg1179_eye.py; python -B scripts/fg1179_pole.py; python -B scripts/fg1179_close.py. Numerical build/menu/replay actions must use fg1179_harness.child as in archived log. Existing outputs are durable; use a new authorized output namespace for a fresh replication.',dependencies='Python3.12,numpy,ortools,clang++; inherited public pinned files and exposed gate plants; no privatefixture',seeds=pin(R/'RESERVATIONS1179.json')))
 now=dt.datetime.now(dt.timezone.utc);awake=(now-START).total_seconds();review=read(R/'SAT_REVIEWS1179.json')if(R/'SAT_REVIEWS1179.json').exists()else dict(rows=[])
 write(R/'SUMMARY1179.json',dict(utc=now.isoformat(),awake_seconds=awake,menus={k:menu[k]for k in ['new','decoy','legacy']},toff=toff,pole=pole,legacy=legacy,SAT_reviews=len(review['rows']),readability_accepts=sum(r['features']['accepted_v3']for r in review['rows']),original_imports=1,request_unsubmitted=True))
 from fg1179_report import write_report
 write_report(menu,toff,pole,legacy,review,returned,cells,monitors,native,now,awake)
 clock('close_complete',awake_minutes=awake/60);commit=checkpoint('close replay resource audit manifest report and lane-owned pending rows');print('FINAL_COMMIT',commit,flush=True)
if __name__=='__main__':main()
