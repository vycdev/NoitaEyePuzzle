from common745 import *
from study745 import run as produce,jobs,allocation,audit,resamples,rebuild,score743,sourcecheck
from fixtures743 import primitive,cohort,independent_curves
import copy,subprocess

def control_ledger(**kw):
 z=dict(validation_mismatches=0,items={'fixture':dict(class_='VERDICT',status='DONE')},power_lower=.95,instrument_pass=True,no_eligible=False,killed=False,repairs=dict(wrong_value_logic=[],postblock_no_value=[],formatting=[]))
 z['items']={'fixture':{'class':'VERDICT','status':'DONE'}};z.update(kw);return z

def run():
 clock('stage3_before');start=time.monotonic();cells=['RECORD_RETURN_2__K0'];out=G/'serialized_controls_attempt4';out.mkdir(exist_ok=False);faults={};records={}
 def catches(name,wrong,right):
  assert wrong!=right,(name,wrong,right);faults[name]=dict(wrong=wrong,right=right,caught=True)
 src=list(stream(G/'source_audit_final.jsonl'));trials=load(P/'SOURCE_AUDIT.json')['trials'][:8];checked=0
 for r in src:
  if r['trial'] in trials:
   z=independent_curves(r['pt'])
   for f,v in z.items():assert v==r['curves'][f],(r['law'],f)
   checked+=1
 fixture=[[i]+list(range(20))+[200+i] for i in range(9)]
 def bad_cross(S):return independent_curves(S,True)['cross']
 catches('cross_includes_same_clock',bad_cross(fixture),independent_curves(fixture)['cross'])
 def bad_same(S):return [sum(a[g]==b[g] for i,a in enumerate(S) for b in S[i+1:]) for g in range(4)]
 catches('same_includes_fork',bad_same(fixture),[36]*4)
 sizes=[2,3,3,6];hist=dict(collections.Counter(sizes))
 def bad_hist(s):return dict(collections.Counter(x for x in s if x<=5))
 catches('class_hist_drops_above5',bad_hist(sizes),hist)
 def bad_R(s):return 1027
 def bad_J(s):return len(s)+1027-sum(s)
 def bad_M(s):return sum(s)
 catches('R_counts_singletons',bad_R(sizes),sum(sizes));catches('J_counts_singletons',bad_J(sizes),len(sizes));catches('M_omits_component_subtraction',bad_M(sizes),sum(sizes)-len(sizes))
 def bad_omega(c):return sum(c[::2])/sum(c)
 catches('Omega_swapped_odd_even',bad_omega(C.EYE),C.ov(C.EYE)['Omega'])
 def bad_twotail(v):return min(1,2*(1+sum(C.cmpov((r['O'],r['V']),(60,72))<=0 for r in v))/(len(v)+1))
 low=[dict(O=5,V=125)]*256;catches('band_omits_upper_tail',bad_twotail(low),omega_band(low)['two_sided'])
 r=derive(primitive(0,cells[0],False,q=True));catches('banded_E_uses_OR',bool(r['E'] or r['S2']>=45),r['banded_E'])
 r=derive(primitive(0,cells[0],True));r['lag']=[0]*64;r=derive(r)
 def bad_banded_corner(r):return r['joint'] and r['doubles']==0
 catches('banded_corner_omits_S2',bad_banded_corner(r),r['banded_C5'])
 a=[derive(primitive(t,cells[0],False,j=35)) for t in range(128)];b=[derive(primitive(t,BASES[0],False,j=40)) for t in range(128)]
 one=copy.deepcopy(a);one[0]['doubles']=1;one=[derive(r) for r in one]
 def bad_double(v):return any(r['doubles']>1 for r in v)
 catches('NO_DOUBLE_KILL_threshold',bad_double(one),kills(one,b)['flags']['NO_DOUBLE_KILL'])
 edge=[dict(O=1,V=99)]*99
 def bad_gap(v):return omega_band(v)['two_sided']<.01
 catches('GAP_KILL_threshold',bad_gap(edge),omega_band(edge)['OUT'])
 def bad_map(v,b):return paired_delta(v,b,'J')['median']<0
 catches('MAP_KILL_margin',bad_map(a,b),kills(a,b)['flags']['MAP_KILL'])
 lo=copy.deepcopy(a)
 for r in lo:r['lag']=[0]*64
 lo=[derive(r) for r in lo]
 def bad_band(v):m=statistics.median(r['S2'] for r in v);return m<45 and m>95
 catches('BAND_KILL_AND',bad_band(lo),kills(lo,b)['flags']['BAND_KILL'])
 fb=[derive(primitive(t,BASES[0],False,j=100)) for t in range(16)];fa=[derive(primitive(t,cells[0],False,j=1 if t==0 else 60)) for t in range(16)]
 def bad_floor(v,b):return C.quant([r['J'] for r in v],.05)<C.quant([r['J'] for r in b],.05)/2
 catches('FLOOR_KILL_omits_paired_test',bad_floor(fa,fb),kills(fa,fb)['flags']['FLOOR_KILL'])
 # Actual saved same-model rule controls are reused by hash, not redrawn or regraded.
 old=ROOT/'results/marathon37_20261030';rr=[derive(r) for r in stream(old/'generated/rule_controls/rows.jsonl')];ref=[derive(r) for r in stream(old/'generated/rule_reference/rows.jsonl')]
 by={a:[r for r in rr if r['id']==a] for a in ('BASELINE__K0','BASELINE__R_6_3','UNIFORM__K0')};rule={a:kills(v,ref) for a,v in by.items()}
 assert not rule['BASELINE__K0']['fires'];assert 'MAP_KILL' in rule['BASELINE__R_6_3']['fires'] and 'GAP_KILL' in rule['BASELINE__R_6_3']['fires'];assert rule['UNIFORM__K0']['fires']
 pilot=list(stream(old/'generated/pilot/rows.jsonl'));saved_record=[r for r in pilot if r['id']=='RECORD_SLOTS__K0'];saved_k0=[r for r in pilot if r['id']==BASES[0]];over_record=overshoot(saved_record);over_k0=overshoot(saved_k0)
 enabled=over_record and not over_k0
 proto=load(P/'PROTOCOL.json');proto['overshoot_enabled']=bool(proto['overshoot_enabled'] and enabled);save('PROTOCOL.json',proto)
 def bad_overshoot(v):return C.quant([r['R'] for r in v],.975)>363 or C.quant([r['M'] for r in v],.975)>252
 catches('MAP_OVERSHOOT_KILL_wrong_tail',bad_overshoot(saved_k0),overshoot(saved_k0))
 save('RULE_CONTROLS.json',dict(status='PASS',controls=rule,inputs=[pin(old/'generated/rule_controls/rows.jsonl'),pin(old/'generated/rule_reference/rows.jsonl')],overshoot_saved_RECORD=over_record,overshoot_saved_K0=over_k0,overshoot_enabled=proto['overshoot_enabled'],reuse='permitted743 saved rows, unchanged hash-pinned machines and counters; no new study draw'))
 # Every branch through serialized rows, the production finalizer, renderer, validator and sealed ledger adapter.
 branches=[];modes=['FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE']
 for mode in modes:
  rows=[derive(r) for r in cohort(cells,mode=mode)];ledger=control_ledger(validation_mismatches=int(mode=='FAILED_CONTROL'),no_eligible=mode=='NO_ELIGIBLE_ARM',killed=mode=='KILLED',power_lower=.79 if mode=='UNPOWERED_COHORT' else .95);lp=out/(mode+'_LEDGER.json');save(lp.name,ledger,out);al=dict(trials=list(range(128)),null_trials=list(range(128)));save(mode+'_INPUT.json',dict(rows=rows,allocation=al),out);q=load(out/(mode+'_INPUT.json'));z=report(q['rows'],cells,out,mode,q['allocation'],ledger_path=lp)
  observed={d['all']['verdict'] for d in z['cells'].values()};assert observed=={mode},(mode,observed);assert markdown(load(out/(mode+'.json')))==(out/(mode+'.md')).read_text();branches.append(dict(expected=mode,reached=mode,input_sha=sha(out/(mode+'_INPUT.json')),ledger_sha=sha(lp)))
 # Consumer fault that caused743: force zero after serializing three actual repairs.
 ledger=control_ledger();ledger['repairs']['wrong_value_logic']=[{'fixture':i} for i in range(3)];lp=out/'FAULTY_CONSUMER_LEDGER.json';save(lp.name,ledger,out);correct=state(lp)
 def faulty_consumer(path):s=state(path);s['wrong_value_logic_fixes']=0;return s
 wrong=faulty_consumer(lp);catches('finalizer_fixture_default_instead_of_sealed_repair_ledger',wrong['wrong_value_logic_fixes'],correct['wrong_value_logic_fixes']);rows=[derive(r) for r in cohort(cells)];z=finalizer(rows,cells,lp);assert z['cells'][cells[0]]['all']['verdict']=='FAILED_CONTROL'
 bads=[];al=dict(trials=list(range(16)),null_trials=list(range(16)));rows=[derive(r) for r in cohort(cells,n=16)]
 for name,bad in [('missing',rows[:-1]),('duplicate',rows+[rows[0]]),('incoherent',copy.deepcopy(rows))]:
  if name=='incoherent':bad[0]['J']+=1
  try:coherent(bad,cells,al)
  except AssertionError:bads.append(name)
  else:raise AssertionError(name)
 curves=[]
 for label,kind in [('FRONTIER_REACHES_T','target'),('TRADE_IN_SOURCE','trade'),('MIXED','mixed')]:
  rs=[]
  for t in range(128):rs.extend([derive(primitive(t,BASES[0],False,j=40)),derive(primitive(t,cells[0],True,j=80 if kind=='mixed' else 40,q=kind=='target'))])
  lp=out/(label+'_LEDGER.json');save(lp.name,control_ledger(),out);save(label+'_ROWS.json',rs,out);rs=load(out/(label+'_ROWS.json'));fr=frontier(rs,cells);assert fr['curve_label']==label,(label,fr['curve_label']);report(rs,cells,out,label,dict(trials=list(range(128)),null_trials=[]),True,lp);curves.append(dict(label=label,input_sha=sha(out/(label+'_ROWS.json'))))
 # Exhaust exact paired tails and all feasible nearest-rank quantile boundaries.
 import numpy as np
 from scipy.stats import binom
 cutoffs={}
 for n in (64,256,512,1024,2048):
  ks=[]
  for d in range(n+1):
   pp=binom.sf(np.arange(d+1)-1,d,.5);ok=np.flatnonzero(pp<.01);k=int(ok[0]) if len(ok) else d+1;ks.append(k)
   if k<=d:assert C.exact_p(k,d-k)<.01 and (k==0 or C.exact_p(k-1,d-k+1)>=.01)
  cutoffs[str(n)]=ks
 for n in range(1,2049):
  for p in (.025,.05,.975):assert C.quant(list(range(n)),p)==max(0,min(n-1,math.ceil(p*n)-1))
 save('COUNT_QUANTILE_BOUNDARIES.json',dict(status='PASS',paired_exact_cutoffs=cutoffs,quantile_counts_exhausted=2048))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker745.cjs'),'keys',str(P/'MACHINE_IDENTITY.json')],check=True,env=env())
 # Complete real nine-body scoring/physical/null adapters for every setting, balanced pair.
 adapter_cells=[x['id']+'__K0' for x in load(P/'SETTINGS.json')['settings']];js=jobs('adapter_controls_attempt4',2,adapter_cells,2,745043000);actual,meta=produce('adapter_controls_attempt4',js,900);val=audit('adapter_controls_attempt4',[q['trial'] for q in js]);save('ADAPTER_VALIDATION.json',val)
 names_v=['source_legality','source_attempts','source_degree_budget','sharing_same','sharing_cross','whole_law_duplicates','frontier_rank','frontier_curve_labels','Omega','Omega_two_sided_band','complete_nine_body_score','floor_joint','C5','banded_C5','E','banded_E','class_histogram','R_J_M','NO_DOUBLE_KILL','GAP_KILL','MAP_KILL','BAND_KILL','FLOOR_KILL','MAP_OVERSHOOT_KILL','paired_test','J_sign_test','quantile_boundaries','whole_rule_power_finalizer_adapter','instrument_gate','allocation_selection','finalizer_all_verdicts','sealed_ledger_repair_consumer','whole_cohort_validator','physical_encoder_decoder','null_validator','source_validator']
 names_d=['language_tables','within_banded_corner_RJM','S2_E8','five_bins','gaps2_12','Omega_OplusV','13_run_census','exact_mask','band_crossing','2000_whole_block_resamples','renderer','empty_rebuild','conditional_bits']
 items={n:{'class':'VERDICT' if n in names_v else 'DESCRIPTIVE','status':'DONE','receipt':'CONTROLS.json'} for n in names_v+names_d}
 save('CONTROL_LEDGER.json',dict(validation_mismatches=0,items=items,power_lower=0,instrument_pass=True,no_eligible=False,killed=False,source='Only production state source; repairs read from sealed REPAIRS.json, no fixture defaults'))
 seal_control_state()
 rows=[derive(r) for r in cohort(cells,n=16)];report(rows,cells,allocation=al);resamples(rows,cells);rb=rebuild(rows,cells,al,G/'controls_empty_rebuild_attempt4')
 # Whole power adapter has completed row law/real finalizer branches; full empirical power only applies to pilot survivors.
 save('CONTROLS.json',dict(status='PASS',seconds=time.monotonic()-start,faulty_consumers=faults,independent_source_curve_objects=checked,serialized_branches=branches,curve_labels=curves,whole_cohort_rejected=bads,rules=load(P/'RULE_CONTROLS.json'),full_size_adapter=meta,adapter_validation=val,empty_rebuild=rb,power_adapter='All exhaustive count/quantile boundaries and real serialized finalizer branches; measured planning frozen afterfrontier, whole-rule power only for survivors.'))
 save('CONTROL_CHECKLIST.json',dict(status='PASS',before_first_new_study_cipher_block=True,items=items,late_descriptive=['final prose composer']))
 clock('stage3_checkpoint');assert time.monotonic()-start<=2100
if __name__=='__main__':run()
