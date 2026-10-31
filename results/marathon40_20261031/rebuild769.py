print('769_ALL_VERDICT_REBUILD_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
import consume769 as V
import control769 as T
clock('validation_all_verdict_rebuild_start');real=state();empty=G/'all_verdict_empty';empty.mkdir(exist_ok=False);old=read(D/'FINALIZER_REHEARSAL.json');receipts=[]
for q in old['labels']:
 label=q['expected'];rs=list(read(G/'control_fixtures'/(label+'.json')));actual_counts=dict(collections.Counter(r['id']for r in rs));expected={a:128 for a in V.BUILT[:1]+V.REFS};expected[V.BUILT[0]+'_NULL']=64;assert actual_counts==expected
 p=empty/(label+'.json');p.write_text(canon(rs));rr=read(p);assert dict(collections.Counter(r['id']for r in rr))==expected;tab=V.tables(rr,'fixture');assert digest(tab)==q['table_hash'];s=T.base_state()
 if label=='FAILED_CONTROL':s['controls_done']=False
 if label=='INCOMPLETE':s['complete']=False
 if label=='INSTRUMENT_WEAK':s['instrument']=False
 if label=='NO_ELIGIBLE_ARM':s['eligible']=False
 if label=='KILLED':s['killed']=[V.BUILT[0]]
 if label=='UNPOWERED_COHORT':s['powered']=False
 seal(s);verdict=V.finalizer(rr,[V.BUILT[0]],'fixture');render=V.render(tab,verdict);assert verdict['cells'][V.BUILT[0]]['label']==label;assert hashlib.sha256(render.encode()).hexdigest()==q['render_sha256'];receipts.append(dict(label=label,input_counts_asserted=expected,canonical_table_sha256=digest(tab),render_sha256=q['render_sha256']))
seal(real);assert V.finalizer([],[])==read(D/'VERDICT.json');save('ALL_VERDICT_EMPTY_REBUILD.json',dict(status='PASS',labels=receipts,all_canonical_equal=True,production_state_restored=True));clock('validation_all_verdict_rebuild_complete',labels=len(receipts))
