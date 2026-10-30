"""Final owned-path, preservation, table and artifact receipts."""
from common704 import *

def run():
 clock('delivery_validation_before',True);checkseal('PRE_MAIN_SEAL.json');inputs=load(D/'INPUTS.json')
 for r in inputs['code']:
  assert pin(ROOT/r['source']['path'])==r['source'];assert pin(ROOT/r['mirror']['path'])==r['mirror']
 for r in inputs['books']:assert pin(ROOT/r['copy']['path'])==r['copy']
 base=G/'main';packets=rows(base/'packets.jsonl');rs=rows(base/'rows.jsonl');z=load(D/'MAIN_SUMMARY.json');facts=load(D/'REPORT_FACTS.json')['arms'];alloc=load(D/'ALLOCATIONS.json')
 assert len(packets)==len(rs)==960;assert len(alloc['main'])==256 and len(set(alloc['main']))==256;assert len(alloc['main_null'])==64
 assert sum(not p['control'] for p in packets)==768;assert all(p['status']=='SUCCESS' for p in packets)
 source={p['trial']:p['source_hash'] for p in packets if not p['control']};unique_sources=len(set(source.values()))
 # Independently regenerate and validate the whole-block stratum allocation.
 import numpy as np
 import scipy
 plan=np.load(base/'resample_plan.npy');trials=sorted(source);groups={}
 for index,t in enumerate(trials):
  group=[r for r in rs if r['trial']==t];r=group[0];key=(r['language'],str(r['book'].get('book',r['book'].get('id'))),tuple(sorted(x['id'] for x in group if x['control'])))
  assert all(x['language']==r['language'] and x['book']==r['book'] for x in group)
  groups.setdefault(key,[]).append(index)
 assert plan.shape==(2000,256)
 rng=np.random.default_rng(704090000);expected=np.empty_like(plan)
 for indices in sorted(groups.values(),key=min):
  choices=rng.integers(len(indices),size=len(indices)*2000).reshape(2000,len(indices));pool=np.array(indices)
  expected[:,indices]=pool[choices]
 assert np.array_equal(plan,expected),'independent resample-plan replay'
 for p in D.glob('*.json'):load(p)
 for prefix,path in (('MAIN_',base),('PILOT_',G/'pilot')):
  for name in ('SUMMARY.json','TABLES.md','MEASUREMENT.json','SLOW_AUDIT.json','SEED_REPLAY.json','REBUILD.json'):assert (D/(prefix+name)).read_bytes()==(path/name).read_bytes()
 report=(ROOT/'notes/EDGE_PRIME83_SCREEN_20261030.md').read_text();assert (base/'TABLES.md').read_text() in report
 for a in ARMS:
  rows_=[r for r in rs if r['id']==a];assert len(rows_)==256
  x=facts[a];assert x['joint']==sum(r['joint'] for r in rows_) and x['corner']==sum(r['corner'] for r in rows_) and x['Q']==sum(r['Q'] for r in rows_) and x['E']==sum(r['E'] for r in rows_)
  assert all(r['M']==r['R']-r['J'] and r['E']==(r['Q'] and r['corner']) for r in rows_)
 # Metadata-only ownership check; no other lane/shared path staged by this task.
 changed=subprocess.run(['git','status','--porcelain','--untracked-files=all'],capture_output=True,text=True,check=True).stdout.splitlines()
 allowed=('results/edge_prime83_screen_20261030/','notes/EDGE_PRIME83_SCREEN_20261030.md','notes/pending/step704_IDEAS_ROWS.md')
 assert all(any(line[3:].startswith(p) for p in allowed) for line in changed),changed
 save('DELIVERY_CHECKS.json',dict(status='PASS',input_preservation_files=len(inputs['code']),book_pins=len(inputs['books']),main_packets=len(packets),main_rows=len(rs),distinct_main_trials=len(source),distinct_main_plaintext_hashes=unique_sources,all_M_identity=True,all_nested_E=True,copy_bytes_equal=True,table_in_report_exact=True,independent_resample_plan=dict(shape=list(plan.shape),strata=len(groups),seed=704090000,byte_equal=True),runtime=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip()),changed_paths_owned=True,original_unknown_readable_text=False,shared_ledger_map_build='Not run: lane1 owns shared files.',git_packing_threads=1,helpers='Every task worker is serial and completed before this script.'))
 clock('delivery_validation_checkpoint',True)
 bulk=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():bulk.append(pin(p))
 save('GENERATED_MANIFEST.json',dict(status='PASS',files=bulk,total_bytes=sum(p['bytes'] for p in bulk),regeneration='REPRODUCE.md; no private/target input needed. Mirrors authenticated by INPUTS.json. Wall timings/logs are session-dependent; scientific packet/key/row outputs are deterministic.'))
if __name__=='__main__':run()
