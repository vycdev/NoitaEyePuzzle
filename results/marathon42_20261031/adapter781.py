"""Full measurement-row to primitive-table adapter; shared by audit and production."""
from common781 import *
from reduce781 import tables,validate
from decision781 import finalize,write_ledger,renderer as cell_renderer,validate_table
import math,copy
def row_guard(rs,stage,admitted=None,expected=None):
 if expected is not None:assert dict(collections.Counter(r['id'] for r in rs))==expected,'row counts before reduction'
 validate(rs,stage)
 import cipher781 as CIPHER
 CIPHER.init();P=CIPHER.P759
 for r in rs:
  if admitted is not None:assert r['trial'] in admitted,'dropped trial retained in a cell'
  fresh=P.gates(r)
  for k in ['hits','joint','gates','CM','NOBIN','first_failed']:assert canon(r[k])==canon(fresh[k]),('gate_guard',k)
  nf={k:v for k,v in r['gates'].items() if k not in P.FLOORS};assert r['CMm']==(r['MF'] and all(nf.values()));assert r['CMm5F']==(r['CMm5'] and r['n5']>=12)
  assert r['LATE4']==(r['bins'][3]>=28 and r['bins'][2]<=24)
  assert r['LATE5']==(45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24),'LATE5 reads raw bins'
 return True
def primitive(z,rows,law,machine):
 id=law+'__'+machine;a=[r for r in rows if r['id']==id];corners=[r for r in a if r['CMm5']];baseline=z['comparisons'][id+':BASELINE__'+machine]['CMm5'];null=z['comparisons'][id+':'+id+'_NULL']['CMm5'];g=z['groups'][id+'/all'];shape={}
 central={}
 for k,t in [('R',363),('J',111),('M',12)]:
  v=sorted(r[k] for r in corners);n=len(v);bounds=[v[int((n-1)*.025)],v[math.ceil((n-1)*.975)]] if n else [None,None];central[k]=bounds;shape[k+'95']=bool(n and bounds[0]<=t<=bounds[1])
 E8=statistics.median(r['E8'] for r in a if r['E8'] is not None) if any(r['E8'] is not None for r in a) else None
 total=sum(r['J'] for r in corners);inside=sum(round((r['class_confinement'] or 0)*r['J']) for r in corners);conf=inside/total if total else None
 shape.update(E8=E8 is not None and abs(E8-.227)<=.10,Omega=g['Omega']['two_sided'] is not None and g['Omega']['two_sided']>.02,confinement=bool(total and 10*inside>=9*total))
 null_count=z['groups'][id+'_NULL/all']['events']['CMm5']['k']
 return dict(stage=z['stage'],rows=len(a),null_CMm5=null_count,baseline_p=baseline['p'],null_p=null['p'],shape=shape,central95=central,E8_median=E8,corner_confined_classes=inside,corner_total_classes=total,corner_confinement=conf,baseline_pair=baseline,null_pair=null)
def primitive_from_rows(rs,stage,law,machine,admitted=None,expected=None):
 row_guard(rs,stage,admitted,expected);z=tables(rs,stage);return primitive(z,rs,law,machine),z
def consumer_rehearsal():
 clock('full_row_rehearsal_before');law=read(D/'MENU.json')['selected'][0]['law'];machine='K0';id=law+'__'+machine
 prototype=next(rows(G/'pilot'/'part0'/'rows.jsonl'));import cipher781;cipher781.init();P=cipher781.P759
 def row(t,id,positive,control=False,parent=None,partial=False):
  r=copy.deepcopy(prototype);r.update(trial=t,index=t-781900000,id=id,stage='fixture',control=control,book=1400,language='en',source_hash='fixture',packet_hash=digest([t,id,positive,partial]),parent_hash=parent)
  ss=sorted([2]*41+[3]*17+[4]*35+[5]*18);lag=[0]*64;bins=[4,11,17,34,17] if positive else [0]*5
  if positive and partial:bins=[4,29,17,16,17]
  for at,value in zip([0,4,8,16,32],bins):lag[at]=value
  raw=[0]*63
  eye=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled']
  for gap,count in eye.items():raw[int(gap)-2]=count
  r.update(R=363,J=111,M=12,graph_M=252,merged_windows=12,X=6,component_sizes=ss,class_histogram={str(k):v for k,v in collections.Counter(ss).items()},largest=5,n5=18,closures_m=7,passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,lag_counts=lag,opportunities=[36]*64,bins=bins,raw_bins=bins,event_bins=[4,11,30,12,17],rank_bins=bins,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]) if positive else None,raw=raw,total=sum(raw[:11]),total64=sum(raw),O=60,V=72,Omega=60/132,b=0,B15=False,class_confinement=1.,bodies_in_no_class=[3,5])
  r.update(P.gates(r));r['merged_gates']=dict(merged_windows=True,merged_closures=True,noncommuting=True,triangle_agreements=True);r['MF']=True;nf={k:v for k,v in r['gates'].items() if k not in P.FLOORS};r['CMm']=all(nf.values());r['CM5']=r['CM'];r['CMm5']=r['CMm'];r['RUN5']=True;r['CM5F']=r['CM5'];r['CMm5F']=r['CMm5'];r['NOBIN5F']=r['NOBIN'];r['NOBINm']=all(v for k,v in nf.items() if k not in ['bin1','bin2']);r['FS5']=r['joint'] and nf['S2_band'];r['first_failed_merged']=next((k for k,v in {**r['merged_gates'],**nf}.items() if not v),'PASS');r['LATE4']=bins[3]>=28 and bins[2]<=24;r['LATE5']=positive and not partial;r['histogram_distance']=0;r['role_seal']=digest([t,id,'fixture',r['packet_hash']]);return r
 base_state=dict(state(),controls_done=True,failed_control=False,complete=True,no_value_rates={},source_failure_rates={},instrument_required=True,instrument=True,no_eligible=False,killed=False,powered=True)
 labels=['FAILED_CONTROL','INCOMPLETE','NO_TEXT','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','NONE'];receipts=[]
 for label in labels+['SOURCE_1_5_PERCENT']:
  ss=[];st=copy.deepcopy(base_state);positive=label not in ['NONE','SOURCE_1_5_PERCENT'];null_positive=label=='NULL_REACHES'
  for i in range(128):
   t=781900000+i;a=row(t,id,positive and i<20,partial=label=='PARTIAL');ss.extend([a,row(t,'BASELINE__K0',False),row(t,id+'_NULL',null_positive and i<20,True,a['packet_hash'])])
  if label=='FAILED_CONTROL':st['failed_control']=True
  elif label=='INCOMPLETE':st['no_value_rates']={'fixture':.015}
  elif label=='NO_TEXT':st['source_failure_rates']={'fixture':.021}
  elif label=='INSTRUMENT_WEAK':st['instrument']=False
  elif label=='NO_ELIGIBLE_ARM':st['no_eligible']=True
  elif label=='KILLED':st['killed']=True
  elif label=='UNPOWERED_COHORT':st['powered']=False
  elif label=='SOURCE_1_5_PERCENT':st['source_failure_rates']={'fixture':.015}
  folder=G/'full_row_fixtures'/label;folder.mkdir(parents=True,exist_ok=False);path=folder/'rows.jsonl';path.write_text(''.join(canon(r)+'\n' for r in ss));write_ledger(folder,st);fresh=list(rows(path));p,z=primitive_from_rows(fresh,'fixture',law,machine,set(r['trial'] for r in ss),{id:128,'BASELINE__K0':128,id+'_NULL':128});validate_table(p);actual=finalize(p,folder);expected='NONE' if label=='SOURCE_1_5_PERCENT' else label;assert actual==expected,(label,actual);(folder/'REPORT.txt').write_text(cell_renderer(p,actual));receipts.append(dict(label=label,actual=actual,rows=len(fresh),rows_hash=sha(path),primitive_hash=digest(p),table_hash=digest(z),ledger_hash=sha(folder/'CONTROL_LEDGER.json'),renderer_hash=sha(folder/'REPORT.txt')))
 # Real production-row consumers, not the earlier isolated identity fixture.
 source=list(rows(G/'full_row_fixtures'/'CANDIDATE'/'rows.jsonl'));admitted={r['trial'] for r in source};expected=dict(collections.Counter(r['id'] for r in source));faults=[]
 def test(name,mutation):
  ss=copy.deepcopy(source);mutation(ss);folder=G/'full_row_faults';folder.mkdir(exist_ok=True);p=folder/(name+'.jsonl');p.write_text(''.join(canon(r)+'\n' for r in ss))
  try:row_guard(list(rows(p)),'fixture',admitted,expected);raise RuntimeError(('bad consumer escaped',name))
  except AssertionError:faults.append(dict(name=name,rows_hash=sha(p),rejected=True))
 test('legacy_M',lambda rs:rs[0].update(M=252));test('n5_at_most5',lambda rs:rs[0].update(n5=sum(x<=5 for x in rs[0]['component_sizes'])));test('LATE5_event_bins',lambda rs:rs[0].update(LATE5=False));test('unmatched_null',lambda rs:rs[2].update(parent_hash='wrong'))
 test('pilot_pooling',lambda rs:rs[0].update(stage='pilot',role_seal=digest([rs[0]['trial'],rs[0]['id'],'pilot',rs[0]['packet_hash']])));test('one_arm_source_drop',lambda rs:rs[0].update(trial=781999999,role_seal=digest([781999999,rs[0]['id'],'fixture',rs[0]['packet_hash']])));test('cross_trial_null',lambda rs:rs[2].update(trial=781999998,role_seal=digest([781999998,rs[2]['id'],'fixture',rs[2]['packet_hash']])));test('drop_parent_keep_null',lambda rs:rs.pop(0))
 save('FULL_ROW_REHEARSAL.json',dict(status='DONE',cases=receipts,faults=faults,production_functions=['row_guard','tables','primitive','finalize'],source15permille_not_incomplete=True,clock=clock('full_row_rehearsal_after'),ordering='This coupling audit was completed after the first study-arm ciphertext. The earlier on-time rehearsal covered serialized primitive tables and state, with separate measurement/identity controls. It did not cover this complete joined row-to-verdict adapter; formal control-order credit is withheld.'))
 first=min((r for r in rows(D/'CLOCK.jsonl') if r['stage']=='stage5_before'),key=lambda r:r['awake_seconds'])
 save('CONTROL_ORDER_AUDIT.json',dict(first_study_arm_clock=first,complete_adapter_audit='FULL_ROW_REHEARSAL.json',late_verdict_control=True,formal_verdict_cap='FAILED_CONTROL',earlier_done='Primitive finalizer/state/renderer fixtures; faulty primitive and identity consumers; real reference source/key/measurement/null pipeline; instrument/kill controls.',missing_before_first_arm='One integrated rehearsal using complete serialized measurement rows, actual joins, comparison p values, shape adapter and authenticated finalizer in one path.',effect='All numeric results remain descriptive. No family score, cipher SIGNAL, recovery credit or Eye-run authorization. Source failures independently force NO_TEXT.'))
 return receipts
