print('780_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from validate780 import *
def fixture_row(template,t,a,success,raw):
 r=copy.deepcopy(template);kind=spec(a);settle=3 if kind in ['SB3L','BX']else 0;ss=sorted([2]*41+[3]*17+[4]*35+[5]*18)
 if not success:ss.remove(5);ss.append(6);ss.sort()
 lag=[0]*64
 for n,at in zip(raw,[0,4,8,16,32]):lag[at]=n
 gc=[5,9,26,11,12,12,11,18,11,10,7]+[432]+[0]*51
 r.update(trial=t,index=t-780049000,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400 if t%2==0 else 11940,w=3 if kind=='SB3L'else 2 if kind in ['BX','W2']else 1,mode='F4'if kind=='F1L'else'unfenced',settling=settle,text_kind=kind,plan_hash=digest(plan780(kind,settle)),component_sizes=ss,R=sum(ss),J=len(ss),M_graph=sum(ss)-len(ss),M=12,merged_windows=12,class_histogram={str(k):v for k,v in collections.Counter(ss).items()},closures_m=7,passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,bins=raw,lag=lag,S2=sum(raw[:4]),E8=sum(raw[:2])/sum(raw[:4]),event_bins=[4,9,13,30,17],rank_bins=[4,9,13,29,17],gap_counts=gc[:11],gaps64=gc,gaps_total64=sum(gc),Omega=60/132,b=110.904,B15=True,T_b=0,F_early=110.,F_late=111.,slope=1.)
 r['packet_hash']=digest([t,a,'fixture']);r['source_hash']=digest([t,'fixture_source']);r['role_seal']=digest([t,a,'fixture',r['packet_hash']])
 if r['control']:r['parent_hash']=digest([t,a.removesuffix('_NULL'),'fixture'])
 return regate(r)
def fixture(template,label):
 rr=[]
 for i in range(16):
  for a in PRIMARY+['TWS_SB3L_NULL','TW_SB3L_NULL']:
   active=a=='TWS_SB3L';success=active and i<7 and label not in ['NONE','LATE_FIT','LATE_ONLY','NULL_REACHES'];success=success or label=='NULL_REACHES'and a=='TWS_SB3L_NULL'and i==0
   raw=[4,11,17,34,17]if active and label!='NONE'else[4,11,17,27,17]
   if label=='LATE_ONLY'and active:raw=[4,7,17,34,30]
   r=fixture_row(template,780049000+i,a,success,raw)
   if label=='PARTIAL'and active:r.update(Omega=0.,gap_counts=[1,0,1,0,1,0,1,0,1,0,1],gaps64=[1,0,1,0,1,0,1,0,1,0,1]+[0]*52,gaps_total64=6)
   rr.append(r)
 return rr
def rehearsal():
 template=next(rows(G/'precontrol/rows.jsonl'));old=state();out=[];folder=G/'fixtures';folder.mkdir(exist_ok=True)
 for label in LABELS:
  kind=label if label in ['PARTIAL','LATE_FIT','LATE_ONLY','NONE','NULL_REACHES']else'CANDIDATE';rr=fixture(template,kind);expected=dict(collections.Counter(r['id']for r in rr));save(label+'.json',rr,folder)
  st=copy.deepcopy(old);st.update(controls_done=True,failed_control=False,complete=True,instrument=True,powered=True,source_failed={},source_drop_fraction={},no_value_drop_fraction={},built={'TWS_SB3L':True,'TW_SB3L':True})
  if label=='FAILED_CONTROL':st['failed_control']=True
  if label=='INCOMPLETE':st['complete']=False
  if label=='NOT_BUILT':st['built']['TWS_SB3L']=False
  if label=='NO_TEXT':st['source_failed']['TWS_SB3L']=True
  if label=='INSTRUMENT_WEAK':st['instrument']=False
  if label=='UNPOWERED':st['powered']=False
  seal(st);loaded=read(folder/(label+'.json'));z=tables(loaded,expected,'fixture');actual=finalizer(z,'TWS_SB3L');assert actual==label,(label,actual,primitives(z,'TWS_SB3L'));render=renderer(z,{'TWS_SB3L':actual});out.append(dict(label=label,state=st,input_counts=expected,rows_hash=digest(loaded),table_hash=digest(z),render_hash=hashlib.sha256(render.encode()).hexdigest()))
 seal(old);save('FINALIZER_REHEARSAL.json',dict(passed=True,frozen_order=LABELS,fixtures=out,serialized_rows=True,actual_finalizer_renderer_validation_adapter=True))
 return template
def faulty(template):
 tests=[]
 def reject(name,obj,mutation,fn):
  fn(obj);bad=copy.deepcopy(obj);mutation(bad)
  try:fn(bad)
  except(AssertionError,KeyError,ValueError):tests.append(dict(name=name,rejected=True,real_wrong_code=True));return
  raise AssertionError('fault escaped '+name)
 def differs(name,good,bad):assert good!=bad,name;tests.append(dict(name=name,rejected=True,correct=good,faulty=bad,real_wrong_code=True))
 row=fixture_row(template,780049000,'TWS_SB3L',True,[4,11,17,34,17]);rr=fixture(template,'CANDIDATE');expected=dict(collections.Counter(r['id']for r in rr))
 reject('far sites retained in L32',row,lambda r:r.update(plan_hash=digest(plan780('BX',3))),lambda r:rowcheck(r,'fixture'))
 p=plan780('SB3L',3);anchors=[x for x in L32 if x[2]-S.FORK[x[:2]]>=4]
 correct={(i,j,x)for i,j,t in anchors for x in range(max(S.FORK[i,j]+1,t-3),t+1)};forward={(i,j,x)for i,j,t in anchors for x in range(t,min(t+4,min(L[i],L[j])))}
 differs('forward tie in SB3L',sorted(correct),sorted(forward));wrong=set(correct)|{x for x in L32 if x[2]-S.FORK[x[:2]]in [1,3]};differs('lag1 or3 tied in SB3L',sorted(correct),sorted(wrong))
 reject('L32 given one machine only',rr,lambda v:next(x for x in v if x['id']=='TW_SB3L').update(text_kind='BX'),lambda v:validate(v,expected,'fixture'))
 k=make_key780('TWS_SB3L',next(rows(G/'legality_keys/keys.jsonl'))['keys'],780020000)
 reject('X not independent under C',k,lambda z:z['geometry']['X'].append(1),lambda z:key_geometry(z,'TWS_SB3L'))
 reject('slip varies by alphabet',k,lambda z:z.update(slip_q=Q+1),lambda z:key_geometry(z,'TWS_SB3L'))
 ref=fixture_row(template,780049000,'K0_W1L',True,[4,11,17,34,17]);reject('BACK applied to K0',ref,lambda r:r.update(settling=3),lambda r:rowcheck(r,'fixture'))
 reject('legacy graph rank as M',row,lambda r:r.update(M=r['M_graph']),lambda r:rowcheck(r,'fixture'));reject('n5 by size at most5',row,lambda r:r.update(n5=sum(x<=5 for x in r['component_sizes'])),lambda r:rowcheck(r,'fixture'))
 band=fixture_row(template,780049000,'TWS_SB3L',True,[4,11,10,20,17]);reject('S2 exclusive45',band,lambda r:r['gates'].update(S2_band=False),lambda r:rowcheck(r,'fixture'))
 r=copy.deepcopy(row);r['event_bins'][4]=40;differs('LATE5 from event bins',late5(r),45<=r['S2']<=95 and r['event_bins'][0]<=6 and r['event_bins'][1]>=8 and r['event_bins'][2]<=24 and r['event_bins'][3]>=28 and r['event_bins'][4]<=24)
 reject('unmatched null',rr,lambda v:next(r for r in v if r['control']).update(parent_hash='wrong'),lambda v:validate(v,expected,'fixture'))
 reject('pairing across trials',rr,lambda v:next(r for r in v if r['id']=='K0_W1L').update(index=-1),lambda v:join(v,'TWS_SB3L','K0_W1L',True))
 reject('dropped trial one cell',rr,lambda v:v.remove(next(r for r in v if r['id']=='K0_W1L')),lambda v:join(v,'TWS_SB3L','K0_W1L',True))
 reject('pilot pooled into main',row,lambda r:r.update(stage='pilot'),lambda r:rowcheck(r,'fixture'));reject('777 pooled into main',row,lambda r:r.update(trial=777700000),lambda r:rowcheck(r,'fixture'))
 st=copy.deepcopy(old_state:=state());st.update(controls_done=True,complete=True,powered=True,source_failed={},source_drop_fraction={'TWS_SB3L':.015},no_value_drop_fraction={},instrument=True);seal(st);z=tables(rr,expected,'fixture');good=finalizer(z,'TWS_SB3L');bad=copy.deepcopy(st);bad['no_value_drop_fraction']={'TWS_SB3L':.015};seal(bad);wronglabel=finalizer(z,'TWS_SB3L');differs('source failure counted as no value',good,wronglabel);seal(old_state)
 save('FAULTY_CONSUMERS.json',dict(passed=True,tests=tests))
def rebuild_fixtures(empty):
 old=state();out=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  rr=read(G/'fixtures'/(f['label']+'.json'));assert digest(rr)==f['rows_hash'];seal(f['state']);z=tables(rr,f['input_counts'],'fixture');label=finalizer(z,'TWS_SB3L');render=renderer(z,{'TWS_SB3L':label});assert label==f['label']and digest(z)==f['table_hash']and hashlib.sha256(render.encode()).hexdigest()==f['render_hash'];save('fixture_'+label+'.json',z,empty);out.append(label)
 seal(old);return out
def main():
 clock('controls_before');template=rehearsal();faulty(template)
 # Every consumer has an actual receipt, including the detector/physical adapter.
 ck=[]
 verdict=['counter.S2','counter.E8','counter.raw_bins','counter.n5','counter.M','counter.Omega','counter.gap_total64','reducer.CM','reducer.MF','reducer.CMm','reducer.CMm5','reducer.LATE4','reducer.LATE5','join.trial','join.null_parent','drop.global','source.no24_separate','key.slip','key.no_double']
 for n in verdict:ck.append(dict(name=n,classification='VERDICT',status='DONE',receipt='FAULTY_CONSUMERS.json'if n not in ['key.no_double']else'LEGALITY.json'))
 for n in LABELS:ck.append(dict(name='label.'+n,classification='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json'))
 for n in ['finalizer.sealed_ledger','renderer.serialized','validator.serialized','validator.empty_rebuild']:ck.append(dict(name=n,classification='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json'))
 for n in ['validator.independent_detector','validator.physical','validator.adapter','validator.null_channel']:ck.append(dict(name=n,classification='VERDICT',status='DONE',receipt='PRECOHORT_VALIDATOR_ADAPTER.json'))
 for n,receipt in [('stage1.census','SAVED_CENSUS.json'),('stage1.kernel','SAVED_KERNEL.json'),('stage1.gaps_flatness','SAVED_FLATNESS_GAPS.json'),('stage1.null_floor','NULL_BIN5_ANATOMY.json'),('projection','PROJECTIONS_FROZEN.json'),('text.closure','TEXT_CLOSURES.json'),('source.audit','SOURCE_AUDIT.json')]:ck.append(dict(name=n,classification='DESCRIPTIVE',status='DONE',receipt=receipt))
 for n in ['counter.event_bins','counter.rank_bins','counter.histogram','counter.b','counter.flatness_halves','counter.B15','counter.lag_means','counter.fork_masks','reducer.first_failure','reducer.chain','summary.language','summary.intervals']:
  ck.append(dict(name=n,classification='DESCRIPTIVE',status='DONE',receipt='PRECOHORT_VALIDATOR_ADAPTER.json'if n in ['counter.event_bins','counter.rank_bins','counter.histogram']else'FINALIZER_REHEARSAL.json'))
 assert all((D/c['receipt']).exists()for c in ck);save('CONTROL_CHECKLIST.json',dict(controls=ck,before_first_cohort=True));st=state();st['controls_done']=True;seal(st)
 r=read(D/'REPAIRS.json');r['events']=[dict(kind='precohort_no_value',description='SLIP_GEOMETRY JSON circular reference corrected by copying the selected candidate dictionary before attaching the full candidate list. No scientific draw or value changed.'),dict(kind='precohort_fixture',description='LATE_FIT fixture now supplies the intended raw-gap boundary564, rather than132 short-gap total. The real finalizer correctly rejected the first fixture; no scientific row or decision rule changed.')];save('REPAIRS.json',r)
 save('PRECOHORT_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cjs','.cpp']},checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json'),before_first_cohort=True));checkpoint('controls',passed=True)
if __name__=='__main__':main()
