"""Independent literal reencryption, deterministic replay and compact delivery."""
from m91w1117_sources import *
from m91w1117_core import literal_witness
defs(ROOT/'scripts/m91_1114_finish.py',{'exclusion'},globals())
def parse_call(row):
 lines=(ROOT/row['input']['path']).read_text().splitlines();p=row['n'];B=int(lines[p]);p+=1;ct=[]
 for _ in range(B):
  vals=list(map(int,lines[p].split()));p+=1;assert vals[0]==len(vals)-1;ct.append(vals[1:])
 return ct
def all_keys():
 calls=[json.loads(z) for z in (G/'calls.jsonl').read_text().splitlines()];checks=[];count=chars=0;display=0
 for row in calls:
  obj=read(ROOT/row['output']['path']);ct=parse_call(row);seen=set();cnt=0;digest=hashlib.sha256()
  with (ROOT/row['all_keys']['path']).open('rb') as f:
   for line in f:
    w=json.loads(line);assert sorted(w['naming'])==list(range(row['n'])) and 0<=w['key']<row['n']
    assert physical_literal(row['model'],w['key'],w['text'],w['naming'],row['n'],row['A'],row['switch'])==ct
    key=(w['key'],tuple(w['naming']));assert key not in seen;seen.add(key);cnt+=1;count+=1;chars+=sum(map(len,ct));digest.update(line)
  assert cnt==obj['accepted_keys'],(row['label'],cnt,obj['accepted_keys'])
  for w in [*obj['witnesses'],*([obj['selected']] if obj.get('selected') else [])]:
   assert physical_literal(row['model'],w['key'],w['text'],w['naming'],row['n'],row['A'],row['switch'])==ct;display+=1
  checks.append(dict(label=row['label'],status=obj['status'],keys=cnt,all_unique=True,all_literal_reencrypt=True,key_stream_sha256=digest.hexdigest()))
 # Every CP key is concrete and separately checked, too.
 cpcount=0
 for r in read(R/'CONTROLS1117.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);obj=read(G/f'outputs/reduced_cp_{r["model"]}.json')
  for w in obj['witnesses']:
   assert physical_literal(r['model'],w['key'],w['text'],w['naming'],x['n'],x['A'],x['switch'])==x['ciphertext'];cpcount+=1
 write(R/'REENCRYPTION1117.json',dict(status='PASS',native_calls=len(calls),full_key_records=count,characters=chars,reported_sample_and_selected_records=display,CP_key_records=cpcount,every_emitted_native_key_reencrypted=True,recount_from_complete_streams=True,checks=checks,scope='All full naming/reset keys, not only sampled witnesses. Repeated controls are separate key records; no aggregate key count is presented as distinct across different packets. Physical reencryption advances a literal ring coordinate one site per step, using fixed public chart tables and no production encoder/graph code.'))
def replay():
 rows=[];exclusions=[];books=read(R/'PILOT_SOURCES1117.json')['books']
 for row in read(R/'PILOT1117.json')['cases']:
  ans=read(ROOT/row['answer']['path']);b=next(b for b in books if b['book']==row['book']);q=random.Random(row['seed']).randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig)
  pt,prov,copies=source_join(row['model'],q,row['seed'],(ROOT/b['normalized']['path']).read_text());ct=physical_literal(row['model'],q,pt,sig)
  assert q==ans['q'] and sig==ans['naming'] and pt==ans['plaintext'] and json.loads(json.dumps(prov))==ans['provenance'] and ct==read(ROOT/row['plant']['path'])['ciphertext']
  try:child,cert=strict_null(ct,row['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=row['nullseed'],error=str(e),no_redraw=True)
  assert child==read(ROOT/row['null']['path'])['ciphertext'] and json.loads(json.dumps(cert))==read(ROOT/row['null_certificate']['path'])
  if child is not None:exclusions.append(dict(model=row['model'],case=row['i'],all83resets=exclusion(row['model'],pt,child)))
  rows.append(dict(model=row['model'],case=row['i'],seed=row['seed'],book=row['book'],source_key_null_replay=True,null_constructible=child is not None))
 controls=[]
 for row in read(R/'CONTROLS1117.json')['rows']:
  m=row['model'];x=read(ROOT/row['reduced']['artifact']['path']);rng=random.Random(x['seed']);pt=[[rng.randrange(2) for _ in range(k)] for k in [11,12,13]];q=rng.randrange(5);sig=list(range(5));rng.shuffle(sig)
  assert pt==x['plaintext'] and q==x['q'] and sig==x['naming'] and physical_literal(m,q,pt,sig,5,2,3)==x['ciphertext']
  x=read(ROOT/row['full']['artifact']['path']);rng=random.Random(x['seed']);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L]
  assert q==x['q'] and sig==x['naming'] and pt==x['plaintext'] and physical_literal(m,q,pt,sig)==x['ciphertext'];controls.append(dict(model=m,reduced_and_full_seed_replay=True))
 eye_nulls=[]
 if (R/'EYE_NULL_INPUTS1117.json').exists():
  parent=read(G/'inputs/EYE1117.json')['ciphertext']
  for row in read(R/'EYE_NULL_INPUTS1117.json')['nulls']:
   child,cert=strict_null(parent,row['seed']);assert child==read(ROOT/row['input']['path'])['ciphertext'] and json.loads(json.dumps(cert))==read(ROOT/row['certificate']['path']);eye_nulls.append(dict(i=row['i'],seed=row['seed'],replay=True))
 write(R/'NULL_PLAINTEXT_EXCLUSIONS1117.json',dict(status='PASS',nulls=len(exclusions),all_reset_exclusions=83*len(exclusions),rows=exclusions,rule='For each fixed parent plaintext, every reset independently forces one site to two glyphs or one glyph to two sites in the child. These checks occur after child sealing and do not redraw seeds.'))
 write(R/'SEED_REPLAY1117.json',dict(status='PASS',natural_plants=len(rows),strict_nulls=sum(r['null_constructible'] for r in rows),rows=rows,uniform_controls=controls,Eye_parent_nulls=eye_nulls,prior1114='Twelve frozen whole-ciphertext census replays in CONTROLS1117; original1114source/null seed receipts are preserved read-only.'))
def preservation():
 p=read(R/'PINS1117.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in p['files'])
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==p['owner_rule_sha256']
 assert sha(G/'selector27.bin')==TABLE_SHA and read(ROOT/'results/free_select_1076_20261105/SCORER1076.json')['rule_sha256']==V3_SHA
 train=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in train[1000+o:1000+o+k]] for o,k in zip(off,L)];a=features(pt);b=independent_features(pt);old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json')
 assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 frozen_commit=subprocess.check_output(['git','log','-1','--diff-filter=A','--format=%H','--',str((R/'FREEZE1117.json').relative_to(ROOT))],text=True).strip()
 frozen_scripts=['common.py','measure.py','isoinv.py','models.py','sources.py','solver.py','core.py','core.cpp','census.cpp','stage3.py']
 for binary_pin in read(R/'FREEZE1117.json')['binaries']:assert sha(ROOT/binary_pin['path'])==binary_pin['sha256']
 for suffix in frozen_scripts:
  rel='scripts/m91w1117_'+suffix;before=subprocess.check_output(['git','show',f'{frozen_commit}:{rel}']);assert hashlib.sha256(before).hexdigest()==sha(ROOT/rel),('FROZEN_SOLVER_DRIFT',rel)
 for source_pin in read(R/'CORE_SUPPLEMENT_PROTOCOL1117.json')['sources']:assert sha(ROOT/source_pin['path'])==source_pin['sha256']
 core_checks=[]
 if (R/'EYE_CENSUS1117.json').exists():
  for row in read(R/'EYE_CENSUS1117.json')['rows']:
   if row.get('core'):
    x=read(ROOT/row['core']['receipt']['path']);assert x['independent_literal']['status']=='UNSAT'
    for nec in x['necessity']:
     assert literal_witness(row['model'],[f for f in x['facts'] if f['id']!=nec['deleted_id']],nec['assignment'])
     assert not literal_witness(row['model'],x['facts'],nec['assignment'])
    core_checks.append(dict(model=row['model'],status=x['status'],facts=len(x['facts']),literal_unsat=x['independent_literal']['status'],literal_necessity_witnesses=len(x['necessity'])))
 write(R/'PRESERVATION1117.json',dict(status='PASS',reference_pins=len(p['files']),historical_sources_and_receipts_unchanged=True,owner_gate_unchanged=True,selector_and_v3_pins=True,v3_control=a,core_checks=core_checks,unchanged_solver_scripts=frozen_scripts,freeze_commit=frozen_commit,proof_supplement_sources_unchanged=True,shared_files_written_by_task=[],no_protected_content_access=True,single_numerical_worker=True,temporary_cache_bulk_paths='generated/m91w1117only',source_packet_imports=1 if (R/'EYE_INPUT_RECEIPT1117.json').exists() else 0))
def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and not any(v in p.relative_to(G).parts for v in ['cache','tmp']) and p.name!='.gitignore':files.append(pin(p))
 write(R/'GENERATED_MANIFEST1117.json',dict(files=files,count=len(files),bytes=sum(f['bytes'] for f in files),excluded=['cache','tmp'],dependencies='Python3.12,numpy,ortools; clang++C++17; no package installation. All numerical thread envvars1. Commands use /Users/vycdev/eyeloop/venv/bin/python3.',regeneration='scripts/m91w1117_regenerate.py --synthetic reconstructs all fresh pilot/control packets in a new ignored subdirectory, recompiles owned engines and reruns complete physical censuses. Eye input is excluded from automatic regeneration to preserve the single-import and decode gate rules.',public_sources='PILOT_SOURCES1117metadata gives URLs and source hashes; RESERVATIONS1117gives exact audit scope and seeds.'))
def main():
 clock('stage5_before');all_keys();clock('stage5_all_key_reencryption_complete');replay();clock('stage5_seed_replay_complete');preservation();manifest();clock('stage5_validation_complete');checkpoint('stage5 every-key literal reencryption seed replay recount and manifest')
if __name__=='__main__':main()
