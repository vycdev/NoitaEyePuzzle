import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import tables757 as Tables
from reduce757 import finalizer as actual_finalizer

def main():
 # Rebuild each historical table using its actual captured production state. A pilot table
 # must not silently acquire the later main-complete/power state.
 paths={};root=G/'table_state_snapshots';root.mkdir(exist_ok=True)
 for stage,name in [('pilot','PILOT_TABLES.json'),('main','FINAL_TABLES.json')]:
  if not (P/name).exists() or not (G/stage/'rows.jsonl').exists():continue
  z=load(P/name);folder=root/stage;folder.mkdir(exist_ok=True);path=folder/'CONTROL_LEDGER.json';save(path.name,z['state'],folder);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(path),repairs_object_sha256=objsha(z['state']['repairs'])),folder);paths[stage]=path
 def bound(rows,cells,*args,**kwargs):
  stage=rows[0]['stage'];return actual_finalizer(rows,cells,ledger_path=paths[stage])
 Tables.finalizer=bound;Tables.main()
 comparisons={}
 for stage,name in [('pilot','PILOT_TABLES.json'),('main','FINAL_TABLES.json')]:
  if stage not in paths:continue
  rebuilt=load(G/(stage+'_tables')/'tables.json');original=load(P/name);assert canon(rebuilt)==canon(original),(stage,'production table differs');comparisons[stage]=dict(exact_original_canonical_JSON=True,state_source=name+'/state',state_sha256=sha(paths[stage]))
 save('PRODUCTION_TABLE_STATE_REBUILD.json',dict(status='PASS',tables=comparisons,actual_sealed_historical_states=True,no_fixture_defaults=True,all_measurements_unchanged=True))
if __name__=='__main__':main()
