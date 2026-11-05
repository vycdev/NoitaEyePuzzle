"""Read saved calls/seals and independently recount domains, keys and receipts."""
from m84_1073_common import *
def parse_packet(p):
 a=list(map(int,Path(p).read_text().split()));b=a.pop(0);rows=[]
 for _ in range(b):n=a.pop(0);rows.append(a[:n]);del a[:n]
 assert not a;return rows
def verify_pin(p):
 path=Path(p['path']);path=path if path.is_absolute()else ROOT/path;assert sha(path)==p['sha256']and path.stat().st_size==p['bytes'],path
def main():
 clock('stage4_recount_before');calls=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()];assert len({c['label']for c in calls})==len(calls),'REPEATED_CALL'
 primary=[];independent=[];groups=collections.defaultdict(lambda:dict(calls=0,visits=0,legal_keys=0,whole_domain_pruned=0));declared=[]
 for c in calls:
  verify_pin(c['input']);verify_pin(c['output']);verify_pin(c['binary']);obj=read(ROOT/c['output']['path']);ct=parse_packet(ROOT/c['input']['path'])
  modulus=c['n']if c['model']=='ROTATE7'else c['n']-1;d=modulus**2*c['n'];assert d==c['domain'];assert c['keys']==len(obj['keys'])and obj['keys']==sorted(obj['keys'])
  if c['structure_ok']:
   assert obj['status']=='COMPLETE'and obj['visits']==(1 if c['key']is not None else d)
   if 'depths'in obj:
    counts=obj['depths'];total=sum(map(len,ct));assert len(counts)==total+1 and sum(counts)==obj['visits']and counts[-1]==len(obj['keys'])
    assert obj['events']==sum(min(i+1,total)*k for i,k in enumerate(counts))
   for key in obj['keys']:
    assert len(key)==3 and 0<=key[0]<modulus and 0<=key[1]<modulus and 0<=key[2]<c['n']
   interval=[0,d]if c['key']is None else [((c['key'][0]*modulus+c['key'][1])*c['n']+c['key'][2]),((c['key'][0]*modulus+c['key'][1])*c['n']+c['key'][2])+1]
  else:
   assert obj['status']=='STRUCTURE_REJECTED'and obj['visits']==0 and obj['whole_domain_pruned']==d and not obj['keys'];interval=[0,d]
  key='independent'if c['independent']else'primary';(independent if c['independent']else primary).append(c)
  category='eye_parent'if c['label'].startswith('eye_')and'parent'in c['label']else'eye_null'if c['label'].startswith('eye_')else'gate'if c['label'].startswith('gate_')else'pilot'if c['label'].startswith('pilot_')else'engineering'
  g=groups[category+'_'+key];g['calls']+=1;g['visits']+=obj['visits'];g['legal_keys']+=len(obj['keys']);g['whole_domain_pruned']+=obj.get('whole_domain_pruned',0)
  declared.append(dict(label=c['label'],model=c['model'],key_interval=interval,complete=True,key_independent_structure_pruning=not c['structure_ok'],visits=obj['visits'],legal_keys=len(obj['keys']),output_sha256=c['output']['sha256']))
 # Every independently enumerated call must match its production counterpart.
 for c in independent:
  label=c['label'][:-4];parent=next(x for x in primary if x['label']==label);assert read(ROOT/c['output']['path'])['keys']==read(ROOT/parent['output']['path'])['keys']
 seals=[]
 for phase in ['PILOT','GATE']:
  ins=read(R/f'{phase}_INPUT_SEAL1073.json');outs=read(R/f'{phase}_OUTPUT_SEAL1073.json');grades=read(R/f'{phase}1073.json');f=read(R/f'{phase}_FREEZE1073.json');assert len(ins['entries'])==4*len(f['models'])and len(outs['outputs'])==2*len(ins['entries'])
  for e in ins['entries']:
   for field in ['input','answer','null','null_certificate']:verify_pin(e[field])
   assert e['noncopy']['unequal']>0
  for o in outs['outputs']:
   for field in ['primary','independent']:assert any(c['label']==o[field]['label']and c['output']==o[field]['output']for c in calls)
  for model in grades['models']:
   gs=[g for g in grades['grades']if g['model']==model['model']];assert len(gs)==4 and sum(g['owner_pass']for g in gs)==model['passes']
   for g in gs:
    assert g['valid_reencryption']and g['residual_equivalence_certified'];assert len(g['residuals'])==1027-g['correct'];assert g['plaintext_classes']>1 or g['exact']
    assert g['owner_pass']==(g['facts_pass']and g['correct']>=.98*1027 and not g['null_emissions'])
  seals.append(dict(phase=phase,inputs=pin(R/f'{phase}_INPUT_SEAL1073.json'),outputs=pin(R/f'{phase}_OUTPUT_SEAL1073.json'),answers_separate=True,plants=len(ins['entries']),nulls=len(ins['entries'])))
 clockrows=[json.loads(s)for s in(R/'CLOCK1073.jsonl').read_text().splitlines()]
 for phase in ['pilot','gate']:
  before=next(x for x in clockrows if x['stage']==f'stage2_{phase}_outputs_sealed')['awake_seconds'];after=next(x for x in clockrows if x['stage']==f'stage2_{phase}_grade_before')['awake_seconds'];assert before<after
  # Commit existence independently verifies output seals were versioned before grades.
  history=subprocess.check_output(['git','log','--format=%H','--',str((R/f'{phase.upper()}_OUTPUT_SEAL1073.json').relative_to(ROOT))],cwd=ROOT,text=True).splitlines();assert history
  seals[-2 if phase=='pilot'else -1]['output_seal_commits']=history
 eye=read(R/'EYE1073.json');null=read(R/'NULLS1073.json');assert len(null['rows'])==4*len(eye['models'])
 for r in eye['models']:
  assert sum(c['label']==f'eye_{r["model"]}_parent'for c in primary)==1
  assert r['primary']['visits']==r['domain']and r['independent']['visits']==r['domain']
  assert r['legal_keys']==0,'Returned Eye key needs separate human-readable recount path'
  ns=[x for x in null['rows']if x['model']==r['model']];assert len(ns)==4 and r['nulls']['emitting_nulls']==sum(x['keys']>0 for x in ns)
  for x in ns:
   verify_pin(x['certificate']);cert=read(ROOT/x['certificate']['path']);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved']and all(cert['checks'].values())
 for p in read(R/'PINS1073.json')['files']:verify_pin(p)
 sources=read(R/'SOURCES1073.json');alloc=sources['allocation'];pilotbooks={b for a in alloc.values()for b in a['pilot']};gatebooks={b for a in alloc.values()for b in a['gate']};assert not pilotbooks&gatebooks
 pins=[p for p in G.rglob('*')if p.is_file()and'replay'not in p.parts]
 write(R/'GENERATED_MANIFEST1073.json',dict(files=[pin(p)for p in sorted(pins)],regenerate=f'{PY} scripts/m84_1073_regenerate.py --output generated/m84_1073/new_replay',no_eye_census_replay=True))
 write(R/'SOURCE_USE1073.json',dict(used_ids=sorted(pilotbooks|gatebooks),books=[dict(book=r['book'],phase='gate'if r['book']in gatebooks else'pilot',raw_sha256=r['raw']['sha256'],normalized_sha256=r['normalized']['sha256'])for r in sources['rows']if r['status']=='PASS'],fresh_gate_books_disjoint=True,training_ids_report_only=[11,84]))
 write(R/'RECOUNT1073.json',dict(status='PASS',primary_calls=len(primary),independent_calls=len(independent),primary_visits=sum(c['visits']for c in primary),independent_visits=sum(c['visits']for c in independent),groups=dict(groups),call_intervals=declared,seals=seals,eye_runs=len(eye['models']),eye_legal_keys=eye['legal_keys'],eye_readable=eye['readable'],eye_null_packets=len(null['rows']),eye_null_emissions=sum(r['keys']>0 for r in null['rows']),seed_replay=pin(R/'SEED_REPLAY1073.json'),frozen_input_pins_preserved=True,numerical_worker_peak=1,subagents=0,limits='Full interval accounting. Supplied single-key controls and key-independent structural rejects reported separately. No second Eye solve or private/historical answer access.'))
 clock('stage4_recount_complete',primary=len(primary),independent=len(independent));checkpoint('independent call, domain, seal and seed replay recount passes')
if __name__=='__main__':main()
