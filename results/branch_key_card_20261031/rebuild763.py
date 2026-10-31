print('REBUILD763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import stages763 as T
from stages763 import *
from short_tables763 import summarize
from deliver763 import table_md
clock('all_tables_rebuild_start',delivery=True);native();empty=G/'all_tables_empty';empty.mkdir(exist_ok=True);receipts=[];oldsave=T.save;oldclock=T.clock
# Full saved-data recount from public/saved packets into empty storage.
T.save=lambda name,x,base=P:oldsave(name,x,empty);T.clock=lambda stage,**kw:dict(stage=stage,rebuild=True)
T.recount();T.save=oldsave;T.clock=oldclock
z=load(empty/'SAVED_RECOUNT.json');assert canon(z)==canon(load(P/'SAVED_RECOUNT.json'));receipts.append(dict(table='SAVED_RECOUNT.json',sha=digest(z)))
# Rebuild short summaries and densities from ALL sealed per-packet measurement rows.
seal=load(P/'SHORT_SEAL.json')
for f,h in seal['row_sha256'].items():assert sha(G/f)==h
rr=load(G/'short_rows.json');rec=load(G/'recall_rows.json');prose=load(G/'prose_recall_rows.json');model=density_fit(rr);passed=all(v>=1 for m in model.values()for v in m['power_bits'].values())
z=dict(status='PASS'if passed else'SHORT_WEAK',main=summarize(rec),prose_report_only=summarize(prose),iid=load(P/'IID_CONTROL.json'),power=model,conditional='pinned759 map source and public book order3 prior; prose-only transport descriptive')
for name,obj in [('SHORT_TABLES.json',z),('SHORT_DENSITIES.json',model)]:
 assert canon(obj)==canon(load(P/name)),name;save(name,obj,empty);receipts.append(dict(table=name,sha=digest(obj)))
assert seal['gate_passed']==passed and sha(P/'SHORT_DENSITIES.json')==seal['densities_sha256'];assert seal['threshold_bits']==3 and seal['detector']==dict(minimum=16,maximum=23,richness=2,literal_max_fraction=.25,same_offset=True,cross_blocks=True)
for f,h in seal['code'].items():assert sha(P/f)==h
save('SHORT_SEAL.json',seal,empty)
if(P/'REPORT_DIAL_TABLES.json').exists():
 rr=list(stream(G/'report_dials/rows.jsonl'));z=tables(rr);assert canon(z)==canon(load(P/'REPORT_DIAL_TABLES.json'));save('REPORT_DIAL_TABLES.json',z,empty);receipts.append(dict(table='REPORT_DIAL_TABLES.json',sha=digest(z)))
for stage in ('pilot','main','short_fallback'):
 path=P/(stage.upper()+'_TABLES.json')
 if path.exists():
  rr=list(stream(G/stage/'rows.jsonl'));z=tables(rr);assert canon(z)==canon(load(path));save(path.name,z,empty);(empty/(stage+'.md')).write_text(table_md(z));assert table_md(z)==table_md(load(path));receipts.append(dict(table=path.name,sha=digest(z),renderer_sha=hashlib.sha256(table_md(z).encode()).hexdigest()))
for f,h in load(P/'PRE_COHORT_SEAL.json')['code'].items():assert sha(P/f)==h,('precohort_code_changed',f)
for p in load(P/'INPUT_PINS.json'):assert sha(p['path'])==p['sha256'],('inherited_pin_changed',p['path'])
# Finalizer reads the current sealed ledger and stored evaluation, never fixture defaults.
z=load(P/'MAIN_TABLES.json')if(P/'MAIN_TABLES.json').exists()else load(P/'PILOT_TABLES.json')if(P/'PILOT_TABLES.json').exists()else {};ey=load(P/'EYE_SHORT.json')if(P/'EYE_SHORT.json').exists()else None;v=finalizer(z,ey);assert canon(v)==canon(load(P/'VERDICT.json'));assert renderer(v)==(P/'VERDICT.txt').read_text();(empty/'verdict.txt').write_text(renderer(v))
save('ALL_TABLES_REBUILD.json',dict(status='PASS',receipts=receipts,empty_directory=str(empty.relative_to(P)),Eye_values_reused=True,Eye_raw_reads=0,all_precohort_code_pins_unchanged=True,inherited_pins_unchanged=True,short_reducer_scope='All sealed measurement rows; full physical/null replay and independent native/slow panel recounters in VALIDATION.json.'))
clock('all_tables_rebuild_complete',delivery=True)
