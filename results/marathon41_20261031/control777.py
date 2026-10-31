print('777_CONTROL_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from consume777 import *
def fixrow(template,t,a,success=True,late=True,stage='fixture'):
 r=copy.deepcopy(template);ss=sorted([2]*41+[3]*17+[4]*35+[5]*18)
 if not success:ss.remove(5);ss.append(6);ss.sort()
 bins=[4,11,17,34 if late else 27,17];lag=[0]*64
 for count,at in zip(bins,[0,4,8,16,32]):lag[at]=count
 r.update(trial=t,index=t-777049000,id=a,stage=stage,control=a.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400 if t%2==0 else 11940,w=2 if a not in ['K0_W1','K0_F1']else 1,mode='F4'if a=='K0_F1'else'unfenced',settling=0,back=0,component_sizes=ss,R=sum(ss),J=len(ss),M=sum(ss)-len(ss),class_histogram={str(k):v for k,v in collections.Counter(ss).items()},merged_windows=12,closures_m=7,passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,bins=bins,lag=lag,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]),event_bins=[4,9,13,30,17],rank_bins=[4,9,13,29,17],Omega=EYE_OMEGA)
 r['packet_hash']=digest([t,a,stage]);r['source_hash']=digest([t,'fixture_source']);r['role_seal']=digest([t,a,stage,r['packet_hash']]);r=augment(r)
 r['gap_counts']=[GAP[str(g)]for g in range(2,13)]
 return r
def fixture(template,kind):
 rr=[]
 for i in range(16):
  t=777049000+i
  for a in ['A',*REFS,'A_NULL']:
   success=(a=='A'and i<7 and kind not in ['NONE','LATE_ONLY','NULL_REACHES'])or(kind=='NULL_REACHES'and a=='A_NULL'and i==0)
   late=kind not in ['PARTIAL','NONE']if a=='A'else False
   r=fixrow(template,t,a,success,late)
   if a=='A_NULL':r['parent_hash']=digest([t,'A','fixture'])
   rr.append(r)
 return rr
def wrong_controls(template):
 tests=[]
 def different(name,good,bad):assert good!=bad,name;tests.append(dict(name=name,correct=good,faulty=bad,rejected=True,real_wrong_code=True))
 def rejected(name,rows0,mutate,fn):
  good=fn(rows0);wrong=copy.deepcopy(rows0);mutate(wrong)
  try:fn(wrong)
  except(AssertionError,KeyError,ValueError):tests.append(dict(name=name,rejected=True,real_wrong_code=True));return
  raise AssertionError('fault escaped '+name)
 row=fixrow(template,777049000,'A');row['event_bins'][3]=20;different('LATE4_event_instead_raw',row['LATE4'],row['event_bins'][3]>=28 and row['event_bins'][2]<=24)
 cap=fixrow(template,777049000,'A');cap['bins'][2]=25;different('LATE4_bin3_cap_dropped',cap['bins'][3]>=28 and cap['bins'][2]<=24,cap['bins'][3]>=28)
 rejected('M_legacy_graph_rank',[row],lambda v:v[0].update(M=v[0]['M_graph']),lambda v:validate(v,{'A':1},'fixture'))
 rejected('n5_class_size_at_most5',[row],lambda v:v[0].update(n5=sum(x<=5 for x in v[0]['component_sizes'])),lambda v:validate(v,{'A':1},'fixture'))
 rr=fixture(template,'CANDIDATE');rejected('CMm5_unmatched_blocks',rr,lambda v:v.pop(1),lambda v:join(v,'A','K0_W1',strict=True))
 rejected('own_null_unmatched',rr,lambda v:next(x for x in v if x['id']=='A_NULL').update(parent_hash='different_parent'),lambda v:validate(v,{'A':16,'K0_W1':16,'K0_F1':16,'R_6_3_W2':16,'A_NULL':16},'fixture'))
 band=fixrow(template,777049000,'A');band['bins']=[4,11,10,20,17];band['lag']=[0]*64
 for k,at in zip(band['bins'],[0,4,8,16,32]):band['lag'][at]=k
 band.update(S2=45,E8=15/45,M=band['M_graph']);band=augment(band);rejected('S2_band_exclusive45',[band],lambda v:v[0]['gates'].update(S2_band=45<v[0]['S2']<95),lambda v:validate(v,{'A':1},'fixture'))
 rejected('arm_swapped',[row],lambda v:v[0].update(id='K0_W1'),lambda v:validate(v,None,'fixture'))
 rejected('dropped_trial_kept_one_cell',rr,lambda v:v.remove(next(x for x in v if x['id']=='R_6_3_W2')),lambda v:join(v,'A','R_6_3_W2',strict=True))
 rejected('pilot_pooled_into_main',[row],lambda v:v[0].update(stage='pilot'),lambda v:validate(v,None,'fixture'))
 real=next(rows(G/'menu/rows.jsonl'));rejected('family_label_assigned_after_main',[real],lambda v:v[0].update(law_seal=digest(['late_family'])),lambda v:validate(v,None,'menu'))
 ref=fixrow(template,777049000,'K0_W1');rejected('reference_dial_changed',[ref],lambda v:v[0].update(w=2),lambda v:validate(v,None,'fixture'))
 rejected('BACK_applied_to_reference',[ref],lambda v:v[0].update(settling=3,back=3),lambda v:validate(v,None,'fixture'))
 return tests
def rehearse():
 template=next(rows(G/'menu/rows.jsonl'));faults=wrong_controls(template);save('FAULTY_CONSUMERS.json',dict(passed=True,tests=faults))
 old=state();receipts=[];folder=G/'fixtures';folder.mkdir(exist_ok=True)
 for label in read(D/'PROTOCOL.json')['verdict_order']:
  kind=label if label in ['PARTIAL','LATE_ONLY','NONE','NULL_REACHES']else'CANDIDATE';rr=fixture(template,kind);expected=dict(collections.Counter(r['id']for r in rr));save(label+'.json',rr,folder)
  st=dict(old,controls_done=True,failed_control=False,complete=True,instrument=True,eligible=True,killed=False,powered=True)
  if label=='FAILED_CONTROL':st['failed_control']=True
  elif label=='INCOMPLETE':st['complete']=False
  elif label=='INSTRUMENT_WEAK':st['instrument']=False
  elif label=='NO_ELIGIBLE_ARM':st['eligible']=False
  elif label=='KILLED':st['killed']=True
  elif label=='UNPOWERED_COHORT':st['powered']=False
  seal(st);z=tables(read(folder/(label+'.json')),expected,'fixture');actual=finalizer(z,'A');assert actual==label,(label,actual,primitives(z,'A'));render=renderer(z,{'A':actual});receipts.append(dict(label=label,state=st,input_counts=expected,rows_hash=digest(rr),table_hash=digest(z),render_hash=hashlib.sha256(render.encode()).hexdigest()))
 seal(old);save('FINALIZER_REHEARSAL.json',dict(passed=True,order=read(D/'PROTOCOL.json')['verdict_order'],fixtures=receipts,serialized_rows=True,real_finalizer_renderer_validator=True,measured_ledger_restored=True))
def kills():
 clock('stage4_kills_before');native();base='R_6_3_W2';arms=[base,'K0_W2','TWIN41_W2'];rr=[];seen=collections.Counter()
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id']
  if a not in arms or seen[a]>=256:continue
  seen[a]+=1;r=measure(q);rr.append(r)
  if all(seen[a]==256 for a in arms):break
 groups={a:[r for r in rr if r['id']==a]for a in arms};ref=groups[base];demoted={};out={}
 for a,v in groups.items():
  delta=statistics.median(x['J']-y['J']for x,y in zip(v,ref));am=sum(x['MF']for x in v);bm=sum(x['MF']for x in ref);pp=ptest([x['MF']for x in ref],[x['MF']for x in v]);rank=mid([r['Omega']for r in v if r['Omega']is not None],EYE_OMEGA);omega=2*min(rank,1-rank);s2=statistics.median(r['S2']for r in v)
  raw=dict(NO_DOUBLE_KILL=any(r['doubles']for r in v),BAND_KILL=not 45<=s2<=95,MAP_KILL=delta< -10,FLOOR_KILL=am<bm/2 and pp['p_R']<.01,GAP_KILL=omega<=.02)
  out[a]=dict(n=len(v),raw=raw,S2=s2,J_delta=delta,MF=[am,bm],floor_p=pp['p_R'],Omega_placement=omega,margin=dict(S2_low=s2-45,S2_high=95-s2,MAP=delta+10,MF_half=am-bm/2,Omega=omega-.02))
  for k,b in raw.items():
   if b:demoted.setdefault(k,[]).append(a)
 r0path=ROOT/'results/eye_return_ties_20261030/generated/screen/rows.jsonl'
 if not r0path.exists():r0path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_return_ties_20261030/generated/screen/rows.jsonl')
 r0=[r for r in rows(r0path)if r['machine']=='K0'and r['w']=='R0'and r['placement']=='SITES'];assert r0
 r0med=statistics.median(r['S2']for r in r0);assert not 45<=r0med<=95;assert not out['K0_W2']['raw']['BAND_KILL']and not out[base]['raw']['BAND_KILL']
 kk=keys([dict(trial=777040000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(64)],G/'kill_keys');rng=np.random.default_rng(777040000);uniform=[]
 for i in range(64):
  A=len(S.book_for(i)['alphabet']);pt=[rng.integers(A,size=n).tolist()for n in L]
  for b in range(1,9):
   f,a=max((S.FORK[a,b],a)for a in range(b));pt[b][:f]=pt[a][:f];avoid={pt[a][f]for a in range(b)if S.FORK[a,b]==f};pt[b][f]=next(x for x in rng.permutation(A).tolist()if x not in avoid)
  assert all(R.lcp(pt[a],pt[b])==f for a,b,f in S.TREE)
  ct=[W.codec(kk[777040000+i]['keys']['K0'],b)for b in pt];r=R.score(ct);uniform.append(r['J'])
 delta=statistics.median(x['J']-y for x,y in zip(groups['K0_W2'][:64],uniform));assert delta>10
 save('KILL_CONTROLS.json',dict(passed=True,before_first_stage5=True,saved_w2=out,R0=dict(n=len(r0),median_S2=r0med,BAND_KILL=True,margin_low=45-r0med),uniform_no_map=dict(n=64,J=desc(uniform),MAP_KILL=True,paired_J_loss=delta,margin=delta-10),demoted={k:dict(reason='fires on unchanged w2 reference, so report-only for every new law under frozen owner rule',references=a)for k,a in demoted.items()}))
 # Own-null channel, physical component and parent-hash validator rehearsed before pilot.
 q=next(q for q in rows(G/'menu/packets.jsonl')if q['index']==0);qn=B.null_packet(q);assert qn['parent_hash']==q['packet_hash'];rn=measure(qn);rn.update(settling=3,fair_plan_hash=q['fair_plan_hash'],law_seal=digest([q['id'],FAMILY[q['id']],3]));r=measure(q);r.update(settling=3,fair_plan_hash=q['fair_plan_hash'],law_seal=digest([q['id'],FAMILY[q['id']],3]));validate([r,rn],{q['id']:1,qn['id']:1},'menu');assert B.null_packet(q)==qn
 save('NULL_CHANNEL_CONTROL.json',dict(passed=True,parent_packet_hash=q['packet_hash'],null_packet_hash=digest(qn),physically_transported_and_replayed=True))
def main():
 clock('stage4_before');rehearse();kills()
 # Correct descriptive Omega interpretation before Stage5. No law/menu value or choice changes.
 v=read(D/'GAP_SPECTRUM.json');v['Omega_status']='AVAILABLE_FROM_ALLOWED_SHORT_GAPS';v['Eye_Omega']=EYE_OMEGA;v['initial_Omega_unavailability_statement']='CORRECTED: only17..32 anatomy unavailable; Omega uses2..12 and is fully supplied';save('GAP_SPECTRUM.json',v)
 s=read(D/'MENU_SELECTION.json');s['pilot_main_nulls_status']='PENDING_CONTROLS_COMPLETED';save('MENU_SELECTION.json',s)
 r=read(D/'REPAIRS.json');r['events'].extend([dict(kind='pre_stage5_no_value',description='Menu-inspection helper unmatched parenthesis fixed before producing output; no scientific value changed.'),dict(kind='pre_stage5_descriptive_correction',description='Omega uses odd gaps3,5,7,9,11 divided by gaps2..12, supplied by allowed EYE_GAPS:60/132. Initial unavailable-Omega statement corrected;17..32 Eye anatomy remains externally unavailable. Added exact short-gap/Omega counter before Stage5; no law, source, menu gate, primary value or selection changed.'),dict(kind='execution_locality',description='Initial clang invocations did not explicitly override compiler TMPDIR. No compiler temporary contents inspected; all later builds explicitly use task generated/tmp. Scientific runtime writes are task-local.')]);save('REPAIRS.json',r)
 ck=read(D/'CONTROL_CHECKLIST.json')
 for c in ck['controls']:
  n=c['name'];c.update(status='DONE',receipt='FINALIZER_REHEARSAL.json'if n.startswith(('label','finalizer','renderer','validator'))else'FAULTY_CONSUMERS.json'if n.startswith(('counter','reducer','join','drop'))else'KILL_CONTROLS.json'if n.startswith('kill')else{'stage1.census':'SAVED_CENSUS.json','stage1.anatomy':'EYE_SUBBIN_MIDRANKS.json','stage1.kernel':'TIE_KERNEL_TABLES.json','stage1.gaps':'GAP_SPECTRUM.json','stage1.first_failure':'SAVED_CENSUS.json'}[n])
 save('CONTROL_CHECKLIST.json',ck);st=state();st['controls_done']=True;st['pre_stage5_fixes']=r['events'];seal(st)
 save('PRE_STAGE5_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},ledger_hash=sha(D/'CONTROL_LEDGER.json'),checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),family_hash=FAMILY_SEAL,before_first_stage5=True))
 checkpoint('stage4',passed=True,all_checklist_done=True,kill_demotions=read(D/'KILL_CONTROLS.json')['demoted'])
if __name__=='__main__':main()
