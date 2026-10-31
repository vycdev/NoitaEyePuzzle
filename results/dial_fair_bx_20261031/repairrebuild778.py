from base778 import *
import reduce778 as V
def resume():
 clock('bookkeeping_rebuild_before');empty=G/'empty_rebuild';main=read(D/'MAIN_TABLES.json');pilot=read(D/'PILOT_TABLES.json');inst=read(D/'INSTRUMENT.json')
 assert canon(read(empty/'MAIN_TABLES.json'))==canon(main);assert canon(read(empty/'PILOT_TABLES.json'))==canon(pilot);assert canon(read(empty/'INSTRUMENT.json'))==canon(inst);assert(empty/'MAIN_TABLES.md').read_text()==(D/'MAIN_TABLES.md').read_text()
 labels=[]
 for name in V.LABELS:
  f=empty/name;rr=read(f/'rows.json');ee=dict(collections.Counter(r['id']for r in rr));assert sum(ee.values())==256
  z=V.tables(rr,'fixture',ee);assert V.finalizer(z['decision'],f)==name;labels.append(dict(label=name,rows=len(rr),row_hash=digest(rr),table_hash=digest(z),render_hash=digest(V.renderer(z,name))))
 expected=read(D/'FINALIZER_REHEARSAL.json')['fixtures'];assert canon(labels)==canon(expected)
 event=dict(kind='bookkeeping',issue='The last canonical fixture comparison omitted the rows=256 metadata key from its new receipt. Every label had passed, and main/pilot/instrument/renderer comparisons already matched. Added the missing metadata field and repeated all10 serialized fixture comparisons.',measurements_identical=True,main_table_hash=digest(main),pilot_table_hash=digest(pilot),instrument_hash=digest(inst),fixture_hashes=labels,numeric_repairs=0)
 save('BOOKKEEPING_REPAIR1.json',event);s=state();s.setdefault('bookkeeping',[]).append(event);seal(s)
 for n in ['CONTROL_LEDGER.json','CONTROL_LEDGER.sha256']:(empty/n).write_bytes((D/n).read_bytes())
 label=V.finalizer(main['decision'],empty);old=read(D/'FINAL_LABEL.json');assert label==old['label'];old['measured_control_state_hash']=sha(D/'CONTROL_LEDGER.json');save('FINAL_LABEL.json',old)
 save('EMPTY_REBUILD.json',dict(all_equal=True,input_counts_asserted_first=True,main_table_hash=digest(main),pilot_table_hash=digest(pilot),renderer=True,instrument=True,all_label_fixtures=True,labels=labels,bookkeeping_repair='BOOKKEEPING_REPAIR1.json',all_measurement_values_identical=True))
 checkpoint('validation_rebuild',all_equal=True,bookkeeping_only=True);return dict(all_equal=True,bookkeeping_only=True)
def saved():
 import importlib,saved778,owner778
 clock('saved_verdict_rebuild_before');names=['REBUILD.json','OWNER_COUNTS_RECOUNT.json','OWNER_COMPARISON.json','775_OBJECT_REPLAY.json'];before={n:read(D/n)for n in names}
 importlib.reload(saved778).finish();importlib.reload(owner778).run();hashes={}
 for n in names:
  new=read(D/n);assert canon(before[n])==canon(new),n;save(n,new,G/'empty_rebuild');hashes[n]=digest(new)
 save('SAVED_VERDICT_REBUILD.json',dict(all_equal=True,files=hashes,original_input_row_count=sum(1 for slot in range(2)for stage in ['main','report']for _ in rows(P775/'generated'/stage/f'part{slot}'/'rows.jsonl')),independent_recount_rows=read(D/'REBUILD.json')['checked'],eight_saved_trials_regenerated_again=True));checkpoint('saved_verdict_rebuild',all_equal=True);return dict(all_equal=True)
