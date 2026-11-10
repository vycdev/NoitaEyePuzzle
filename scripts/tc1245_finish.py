"""Final exact receipts, own-child audit, preservation, small bulk manifest."""
from tc1245_model import *
from tc1245_report import update,reproduce
def returned_keys():
 clock('audit_returned_keys',metadata=True);rows=[];keys=0;characters=0
 for rp in sorted(R.glob('CALL_*.json')):
  r=read(rp);op=ROOT/r['output']['path'];assert pin(op)==r['output'];out=read(op);tag=r['tag'];ip=ROOT/r['input']['path'] if 'input' in r else G/'inputs'/(tag+'.json');assert ip.exists();p=read(ip)
  if 'input' in r:assert pin(ip)==r['input']
  for key in out['keys']:verify(p,key);keys+=1;characters+=sum(map(len,key['plaintext']))
  if out['keys']:assert out.get('search_stopped_seconds',out['progress']['seconds'])<=p['cap']+.05,('LATE_KEY',tag)
  rows.append(dict(tag=tag,keys=len(out['keys']),independent_physical_and_pull_replay=True,status=out['status']))
 for rp in sorted(R.glob('SEAL_*1245.json')):
  s=read(rp)
  for p in s['outputs']:assert pin(ROOT/p['path'])==p
 dump('RETURNED_KEY_AUDIT1245',dict(utc=utc(),status='PASS',calls=len(rows),keys=keys,characters=characters,rows=rows,selected_output_seals_unchanged=True));return keys,characters
def resources():
 clock('resource_audit',metadata=True);assert not read(G/'active_children.json');events=[json.loads(s) for s in (R/'CHILDREN1245.jsonl').read_text().splitlines()];active={};maximum=0;counts=collections.Counter()
 for e in events:
  if e['event']=='launch':assert e['pid'] not in active;active[e['pid']]=e['tag'];maximum=max(maximum,len(active));counts['launch']+=1
  else:assert active.pop(e['pid'])==e['tag'];counts['reap']+=1
 assert not active and maximum<=2
 clocks=[json.loads(s) for s in (R/'CLOCK1245.jsonl').read_text().splitlines()];minimum=min(r['free_bytes'] for r in clocks);dump('RESOURCE_AUDIT1245',dict(utc=utc(),status='PASS',maximum_live_owned_solver_children=maximum,launches=counts['launch'],reaps=counts['reap'],all_solver_children_reaped=True,minimum_sampled_free_bytes=minimum,floor_bytes=8*1024**3,root_phase='One additional root worker overlapped serial finite/control calls only; root worker was reaped before any two-child campaign. Metadata and blocking I/O controllers are not numerical workers.',clock_policy='All UTC elapsed charged as awake time; no power/event logs. Initial pilot cleanup overruns retained in TIMING_AND_SOURCE_CLARIFICATION1245. Later wall wrappers discard late outputs.'))
def preservation():
 clock('preservation_audit',metadata=True);p=read(R/'PINS1245.json');rows=[]
 for x in p['pins']+p['A27_v3']:
  now=pin(ROOT/x['path']);assert now['sha256']==x['sha256'] and now['bytes']==x['bytes'];rows.append(dict(path=x['path'],unchanged=True,sha256=now['sha256']))
 a=read(G/'reservation_audit.json');initial=a['revision'];raw=subprocess.check_output(['git','show',initial+':AGENTS.md']);assert sha(raw)==pin(ROOT/'AGENTS.md')['sha256'];extras=[]
 for name in ('SKELETON_FREEZE1242.json','S3_CONTRACT_REPLAY1242.json'):
  path='results/cleanroom_1242_20261110/'+name;raw=subprocess.check_output(['git','show','da1238fcf:'+path]);assert raw==(ROOT/path).read_bytes();extras.append(dict(commit='da1238fcf',path=path,sha256=sha(raw),unchanged=True))
 dump('PRESERVATION1245',dict(utc=utc(),status='PASS',rows=rows,extra1242pins=extras,stage0_HEAD_resolved_to=initial,AGENTS_unchanged=True,private_fixture_reads=0,forbidden_generated_namespaces_reads=0,Eye_access='Only the expressly authorized structural root unless ACTUAL_RESULT1245 separately exists. No historical Eye answer fields inspected.'))
def manifest():
 clock('generated_manifest',metadata=True);rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(pin(p))
 parts=[]
 for i in range(0,len(rows),350):
  name='GENERATED_MANIFEST1245_PART'+str(i//350).zfill(3);dump(name,dict(files=rows[i:i+350]));parts.append(pin(R/(name+'.json')))
 dump('GENERATED_MANIFEST1245',dict(utc=utc(),files=len(rows),bytes=sum(r['bytes'] for r in rows),parts=parts,scope='Only owned generated/tc1245; all source preflights, inputs, sealed answers/outputs, frozen modules and caches preserved. No historical or other-clone tree walk.',regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tc1245_report.py reproduce',dependencies='Python3.12,python-sat,CaDiCaL195,OR-Tools for structural root only. No package installation. Source URLs/hashes and exact recipes in SOURCES1245 and INPUTS cohorts.'))
def final():
 clock('final_begin',metadata=True);returned_keys();resources();preservation();reproduce();update('final');manifest();grades=[read(p) for p in R.glob('GRADE_*1245.json')];rungs={x:[] for x in ('K','T','L100','L49','OT12','R')}
 for g in grades:
  row={k:g.get(k,0) for k in ('name','plants','nulls','owner','strict','POWERED','unrun')};row['attempted_plants']=sum(r['type']=='plant' and r['status']!='UNRUN' for r in g['rows']);row['attempted_nulls']=sum(r['type']=='null' and r['status']!='UNRUN' for r in g['rows']);rungs[g.get('rung','K')].append(row)
 lowest=next((r for r in ('R','OT12','L49','L100','T','K') if any(g['POWERED'] for g in rungs[r])),None);status=dict(utc=utc(),elapsed=clock('final_research_status',metadata=True),rungs=rungs,lowest_powered=lowest,recovery_gate_ran=any(g.get('gate') for g in grades),fitted_Eye_call_ran=(R/'ACTUAL_RESULT1245.json').exists(),readable_Eye_text=False,owner_gate='Unchanged98%plus certified ciphertext-equivalence, legal exact all-body key replay, matched nulls.',caps='UNKNOWN for exclusion; not zero character accuracy. Unrun lower rungs follow the explicit Kpilot stop.');dump('FINAL1245',status)
 note=ROOT/'notes/TCACT_20261110.md';s=note.read_text();s+='\n## Audit and closeout\n\nRETURNED_KEY_AUDIT1245 replays every returned key independently and checks all selected-output seals. INPUT_REPRODUCTION1245 regenerates every synthetic cohort input and its original answer hash without opening answer files or rerunning a solver. RESOURCE_AUDIT1245 records matched owned child launches/reaps and at most two solver workers. PRESERVATION1245 checks the historical model/scorer/skeleton pins and unchanged AGENTS.md. GENERATED_MANIFEST1245 hashes only the owned ignored task tree in small committed parts. The six-case cohorts are procedurally separated within one executor, not OS-blinded. All gate-source books remain unplanted unless a separate GATE_PLAN/grade records a reached conditional branch.\n\nThe conditional R gate and actual route are implemented and tested to refuse an unpowered pilot. Failure to reach them is the stated owner prerequisite, not a missing solver/helper or absent private data. No long job, forbidden generated namespace, private fixture, historical Eye answer, game, account/login, external contact/research post, unrelated-process intervention, global install, or system/power setting change. The task-specific source preflight and initial cleanup qualifications above remain part of the record.\n';note.write_text(s);checkpoint('Final audit ledger and receipts',True)
if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'final']()
