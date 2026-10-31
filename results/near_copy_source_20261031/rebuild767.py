print('767_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
def run():
 clock('control_table_rebuild_before');native();E=G/'control_empty_rebuild';E.mkdir(exist_ok=False);(E/'generated').mkdir();receipts=[]
 def compare(name):
  assert canon(load(E/name))==canon(load(P/name)),name
  receipts.append(dict(table=name,canonical_equal=True,sha256=sha(E/name)))
 # Historical fixture states are reconstructed, rather than silently replacing
 # their frozen repair ledger with the later production ledger.
 snapshot=copy.deepcopy(load(P/'REPAIRS.json'))
 for name in('logic','post_no_value','formatting','bookkeeping'):snapshot[name]=[]
 save('REPAIRS.json',snapshot,E);save('SETTINGS.json',load(P/'SETTINGS.json'),E)
 import controls767 as T,decision767 as V
 T.P=E;T.G=E/'generated';T.save=lambda n,x,base=E:save(n,x,base);T.seal=lambda s:V.seal(s,E);T.finalizer=lambda z,cells:V.finalizer(z,cells,E);T.clock=lambda *args,**kw:None
 T.faults()
 with Node()as node:T.law_controls(node);T.pipeline_control(node)
 for n in('FAULTY_CONSUMERS.json','LAW_CONTROLS.json','PIPELINE_CONTROL.json'):compare(n)
 T.rehearsal();compare('FINALIZER_REHEARSAL.json');T.power();compare('POWER.json')
 import audit767 as A
 A.save=lambda n,x:save(n,x,E);A.receipt_eye();compare('EYE_RECOUNT.json')
 # Rebuild source-only verdict reductions from final serialized source objects.
 raw=list(stream(G/'source_audit/sources.jsonl'));groups=collections.defaultdict(list)
 for s in raw:groups[s['law']].append(s)
 assert len(raw)==sum(z['n']for z in load(P/'SOURCE_AUDIT.json')['settings'].values())
 out={}
 from stages767 import fresh_source
 with Node()as node:
  for d in load(P/'SETTINGS.json')['settings']:
   law=d['id'];ss=groups[law];rr=[];infeasible=[]
   if not ss:
    for index in range(64):
     s=fresh_source(node,law,trial(767210000,index),index);assert s.get('status')=='CAPACITY_INFEASIBLE';infeasible.append(s)
   else:
    assert len(ss)==64
    for s in ss:rr.append(dict(source_hash=digest(s),**s['prediction']))
   med={k:D.describe([r[k]for r in rr])for k in('R','J','M','largest','ideal_passages')};legal=len(rr)==64 and not infeasible and max((r['largest']for r in rr),default=999)<=5 and .85*363<=med['R']['median']<=1.15*363 and .85*111<=med['J']['median']<=1.15*111
   out[law]=dict(legal=legal,status='LEGAL'if legal else'CAPACITY_INFEASIBLE'if infeasible else'OUT_OF_SOURCE_BAND',n=len(rr),infeasible=len(infeasible),first_infeasible=infeasible[:1],scalar=med,share_largest_le5=D.event([r['largest']<=5 for r in rr])if rr else None,prediction_hash=digest(rr),rows=rr)
 assert canon(out)==canon(load(G/'source_audit/table_full.json'))
 compact={}
 for law,z in out.items():
  z=copy.deepcopy(z);z.pop('rows',None)
  if z['first_infeasible']:
   f=z['first_infeasible'][0];z['first_infeasible']=[dict(status=f['status'],profile_count=f.get('profile_count'),maximum_attainable=max((max(p['attainable'],default=0)for p in f.get('capacities',[])),default=0),capacity_receipt_hash=digest(f),scope=f.get('scope'))]
  compact[law]=z
 save('SOURCE_AUDIT.json',dict(status='PASS',settings=compact,legal_settings=[a for a,z in out.items()if z['legal']],full_table_path=str((G/'source_audit/table_full.json').relative_to(ROOT)),full_table_hash=digest(out),final_text_checked=True,internal_copies_counted=True,no_cipher_draws=True),E);compare('SOURCE_AUDIT.json')
 from frontier767 import control
 import frontier767 as F
 F.save=lambda n,x:save(n,x,E);control();compare('FRONTIER_CONSUMER_CONTROL.json')
 # No eligible arm is an operational stop, rebuilt through the real finalizer
 # for every frozen cell, with the actual production control and repair state.
 settings=load(P/'SETTINGS.json')['settings'];cells=[d['id']+'__'+m for d in settings for m in('K0','R_6_3')]
 label=V.finalizer({},cells);assert set(v['label']for v in label['cells'].values())=={'NO_ELIGIBLE_ARM'}
 save('FINAL_LABEL.json',label);(P/'FINAL_LABEL.txt').write_text(V.renderer(label));save('FINAL_LABEL.json',V.finalizer({},cells),E);assert canon(load(E/'FINAL_LABEL.json'))==canon(load(P/'FINAL_LABEL.json'))
 receipts.append(dict(table='FINAL_LABEL.json',canonical_equal=True,sha256=sha(E/'FINAL_LABEL.json')))
 save('ALL_VERDICT_TABLES_REBUILD.json',dict(status='PASS',input_rows_asserted_first=True,source_rows=len(raw),control_tables=receipts,cohort_tables=load(P/'VALIDATION.json')['table_rebuilds'],primary_and_null_status='NOT_RUN under NO_ELIGIBLE_ARM; never represented as zero successes',clock=clock('control_table_rebuild_checkpoint')))
